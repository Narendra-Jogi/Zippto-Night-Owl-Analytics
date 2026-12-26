"""Zippto | Night shift review. Run with streamlit run app.py"""
from pathlib import Path
from io import BytesIO
import zipfile, json
import pandas as pd
import numpy as np
import requests
import duckdb

from scipy.stats import norm, binomtest, chi2_contingency

URL = "https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip"
START = pd.Timestamp("2026-09-28")
ID = "customer_id"

def numerical_checks(d):
    checks={
        "Missing or nonpositive GMV":d.gmv.gt(0),
        "Missing discount or outside ₹0 to GMV":d.discount.between(0,d.gmv),
        "Missing refund or outside ₹0 to GMV":d.refund.between(0,d.gmv),
        "Missing or negative delivery fee":d.delivery_fee.ge(0),
        "Missing or nonpositive promise":d.promised_minutes.gt(0),
        "Missing or nonpositive delivery time":d.delivered_minutes.gt(0)
    }
    return {label:int((~valid.fillna(False)).sum()) for label,valid in checks.items()}

def build(upload=None):
    if upload is None:
        path = Path("zippto_night_owl_v1.1.zip")
        if path.exists():
            upload = path.read_bytes()
        else:
            response = requests.get(URL, timeout=60)
            response.raise_for_status()
            upload = response.content
    archive = zipfile.ZipFile(BytesIO(upload))
    def source(name):
        matches = [p for p in archive.namelist() if p.split("/")[-1] == name and "__MACOSX" not in p]
        assert len(matches) == 1, name
        return BytesIO(archive.read(matches[0]))
    def csv(name):
        return pd.read_csv(source(name+".csv"))
    cost = json.load(source("cost_sheet.json"))
    fixed = cost["night_store_cost_per_store_per_night_inr"]
    pack = cost["packaging_cost_per_order"]
    rate = cost["gross_margin_on_goods"]
    stores = csv("stores").set_index("store_id")
    riders = csv("riders").set_index("rider_id")
    users = csv("experiment_assignment").merge(csv("customers"), on=ID, validate="1:1", how="outer")
    assert users.notna().all().all() and pd.to_datetime(users.assigned_at).eq(START).all()
    users["age"] = (START-pd.to_datetime(users.signup_date)).dt.days
    raw = csv("orders")
    hourly=csv("cost_rider_by_hour").set_index("hour").rider_cost_per_order
    archive.close()
    del upload
    x = raw.copy()
    utc = x.created_at.str.endswith("Z")
    x["local"] = pd.to_datetime(x.created_at.str.rstrip("Z"), format="mixed") + pd.to_timedelta(utc.astype(int)*330,unit="m")
    city = x.store_id.map(stores.city)
    audit = {"Raw":len(x),"UTC converted":int(utc.sum()),"City labels corrected":int(city.ne(x.city).sum()),
             "Raw home / store differences":int(city.ne(x.customer_id.map(users.set_index(ID).city)).sum())}
    x["city"] = city
    keys = x.columns.difference(["source_system","created_at"])
    assert not x.drop_duplicates(subset=list(keys)).order_id.duplicated().any(), "Conflicting normalized IDs"
    x = x.drop_duplicates("order_id")
    audit["Unique events"] = len(x)
    x = x.loc[~x.is_test]
    audit["Real events"] = len(x)
    x = x.loc[x.status!="CANCELLED"]
    audit["After cancellations"] = len(x)
    refund = x.loc[x.status=="REFUNDED"]
    d = x.loc[x.status=="DELIVERED"].copy()
    assert len(d)+len(refund)==len(x) and refund.gmv.lt(0).all()
    refunds = (-refund.gmv).groupby(refund.order_id.str.replace("-R$","",regex=True)).sum()
    assert refunds.index.isin(d.order_id).all()
    d["refund"] = d.order_id.map(refunds).fillna(0)
    d["net"] = d.gmv-d.refund
    assert d.city.eq(d.rider_id.map(riders.city)).all() and d.delivered_minutes.notna().all()
    assert d.customer_id.isin(users.customer_id).all()
    audit["Numerical checks"]=numerical_checks(d)
    if any(audit["Numerical checks"].values()):
        raise ValueError("Invalid delivered-order values",audit["Numerical checks"])
    audit["Delivered"] = len(d)
    pre = d[d.local<START].groupby(ID).size()
    post = d[d.local>=START].merge(users[[ID,"experiment_group"]],on=ID,validate="m:1")
    post["date"] = post.local.dt.normalize()
    post["week"] = (post.date-START).dt.days//7+1
    post["hour"] = post.local.dt.hour
    post["band"] = np.where(post.hour<4,"Night","Day")
    post["ontime"] = post.delivered_minutes.le(post.promised_minutes).astype(int)
    post["rider"] = post.hour.map(hourly)
    post["pack"] = pack
    post["revenue"] = rate*(post.gmv-post.discount)+post.delivery_fee
    post["variable"] = post.revenue-post.rider-pack
    assert post.variable.notna().all()
    night = post.band=="Night"
    enabled = stores.index[stores.night_enabled]
    assert post.loc[night,"store_id"].isin(enabled).all()
    grid = pd.MultiIndex.from_product([enabled,pd.date_range(START,periods=56)],names=["store_id","date"])
    counts = post[night].groupby(["store_id","date"]).size().reindex(grid,fill_value=0)
    audit["Idle shifts"] = int(counts.eq(0).sum())
    # Pool unabsorbed costs across active orders of the same store over the period.
    totals = counts.groupby(level=0).sum()
    assert totals.gt(0).all(), "Entirely idle store requires separate P&L"
    idle = counts.eq(0).groupby(level=0).sum()*fixed/totals
    post["store"] = 0.0
    post.loc[night,"store"] = fixed/post[night].groupby(["store_id","date"]).order_id.transform("size")+post.loc[night,"store_id"].map(idle)
    assert np.isclose(post.store.sum(),len(grid)*fixed)
    post["cm"] = post.variable-post.store
    post["stress"] = post.cm-rate*post.refund
    nights = post[night]
    assert nights.delivery_fee.eq(nights.experiment_group.map({"control":25,"free_delivery":0})).all()
    users["prior"] = users.customer_id.map(pre).fillna(0)
    users["day"] = users.customer_id.map(post[~night].groupby(ID).size()).fillna(0)
    users = users.join(nights.groupby(ID).agg(n=("order_id","size"),basket=("gmv","sum"),v=("variable","sum"),m=("cm","sum")),on=ID).fillna(0)
    users["converted"] = 100*(users.n>0).astype(int)
    users["one"] = 1
    for w in range(1,9):
        users[f"w{w}"] = users.customer_id.map(nights[nights.week==w].groupby(ID).size()).fillna(0)
    users["fade"] = (users[[f"w{i}" for i in range(5,9)]].sum(axis=1)-users[[f"w{i}" for i in range(1,5)]].sum(axis=1))/4
    del x, refund, pre
    # The live app stays serverless. Register equivalent frames for the
    # same 12 SELECT statements that run against MySQL in Workbench and CI.
    charges = post.groupby("city",as_index=False).store.sum().rename(columns={"store":"fixed_cost"})
    inputs = {"orders":raw, "z_delivered":d,
              "z_post":post.rename(columns={"net":"net_gmv","ontime":"on_time","variable":"variable_cm"}),
              "z_users":users, "z_fixed":charges}
    with duckdb.connect(config={"threads":2}) as db:
        for name,frame in inputs.items():
            db.register(name,frame)
        answers = [db.execute(q).df() for q in SQL]
    verify(answers, post, users, audit)
    return post,users,audit,answers,fixed

def read_queries():
    text = Path(__file__).with_name("answers.sql").read_text(encoding="utf-8")
    body = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("--"))
    return [q.strip() for q in body.split(";") if q.strip()]

SQL = read_queries()

def compare(users):
    rows = []
    for label,num,den in [
        ("Prior orders","prior","one"),("Signup age, days","age","one"),
        ("Night conversion, %","converted","one"),("Orders / assigned","n","one"),
        ("AOV","basket","n"),("CM / order","m","n"),("CM / assigned","m","one"),
        ("Variable CM / assigned","v","one"),("Day orders / assigned","day","one"),
        ("Late minus early / week","fade","one"),
        *[(f"Week {i}",f"w{i}","one") for i in range(1,9)]]:
        values, var = [], 0
        for arm in ["control","free_delivery"]:
            a = users[users.experiment_group==arm]
            ratio = a[num].sum()/a[den].sum()
            influence = (a[num]-ratio*a[den])/a[den].mean()
            values.append(ratio)
            var += influence.var()/len(a)
        delta = values[1]-values[0]
        se = np.sqrt(var)
        rows.append([label,*values,delta,delta-1.96*se,delta+1.96*se,2*norm.sf(abs(delta/se))])
    return pd.DataFrame(rows,columns=["Metric","Paid","Free","Difference","Low 95%","High 95%","p"]).set_index("Metric")


def verify(answers, post, users, audit):
    """Regression checks for v1.1, independently aggregated from the CSV records."""
    expected = [
        [[316981]],
        [["Bengaluru",32123771.74,1],["Mumbai",29164027.49,2],
         ["Gurugram",17017372.66,3],["Hyderabad",16815852.52,4]],
        [[2934300/173726]],
        [["Day",83063651.18/144383],["Night",13940154.26/29343]],
        [["Day",9613600/144383],["Night",2356600/29343]],
        [["Day",14030313.7592/144383],["Night",-631513.4296/29343]],
        [["Hyderabad",-52.143]],
        [[768700/8968]],
        [["Day",150378275/83063651.18],["Night",37899828/13940154.26]],
        [[3702]],[[102224]],
        [[15754/21098,13589/20902,100*((15754/21098)/(13589/20902)-1)]]
    ]
    assert len(answers)==len(expected)==12
    for i,(df,rows) in enumerate(zip(answers,expected),1):
        assert df.shape==(len(rows),len(rows[0])), f"Q{i} shape"
        for actual,want in zip(df.itertuples(index=False,name=None),rows):
            for got,target in zip(actual,want):
                ok = got==target if isinstance(target,str) else np.isclose(got,target,rtol=0,atol=0.001 if i==7 else 0.00001)
                if not ok:
                    raise ValueError(f"Q{i} mismatch: {got} vs {target}")
    assert len(post)==173726 and len(users)==42000
    assert audit["Raw"]==340249 and audit["Unique events"]==336547
    assert audit["Real events"]==335647 and audit["After cancellations"]==326986
    assert audit["Idle shifts"]==0 and np.isclose(post.store.sum(),2060800,rtol=0,atol=.01)
    night = post[post.band=="Night"]
    assert night.groupby("week").size().tolist()==[3946,3766,3791,3560,3538,3637,3567,3538]
    assert np.isclose((night.cm+25-night.delivery_fee).sum(),-237663.4296,rtol=0,atol=.01)

if __name__ == "__main__":
    post,users,audit,answers,fixed = build()
    print("12 SQL checks passed",audit)
    print(compare(users).round(5).to_string())
    for i,df in enumerate(answers,1):
        print(i,df.to_string(index=False))