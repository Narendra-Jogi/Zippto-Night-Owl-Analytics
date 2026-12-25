"""CI only: use a fresh disposable MySQL database, never a production database."""
import csv
import io
import os
import zipfile
from pathlib import Path
from itertools import islice
from decimal import Decimal
import pandas as pd
import pymysql
import requests
from engine import build, verify, SQL, URL

def run_file(name):
    code = Path(name).read_text(encoding="utf-8")
    code = "\n".join(line for line in code.splitlines() if not line.strip().startswith("--"))
    for stmt in code.split(";"):
        if stmt.strip():
            cur.execute(stmt)
            if cur.description:
                print(cur.fetchall())

res = requests.get(URL,timeout=90)
res.raise_for_status()
post, users, audit, reference, fixed = build(res.content)
conn = pymysql.connect(host="127.0.0.1",user="root",password=os.environ["MYSQL_TEST_PASSWORD"],charset="utf8mb4")
with conn, conn.cursor() as cur, zipfile.ZipFile(io.BytesIO(res.content)) as z:
    cur.execute("SELECT VERSION()")
    version = cur.fetchone()[0]
    print("MySQL",version,flush=True)
    assert version.startswith("8.") and "MariaDB" not in version
    run_file("mysql/schema.sql")
    for name,total in [("orders",340249),("stores",28),("experiment_assignment",42000),("cost_rider_by_hour",24)]:
        filename, = [f for f in z.namelist() if f.split("/")[-1]==name+".csv" and "__MACOSX" not in f]
        with z.open(filename) as stream:
            rows=csv.reader(io.TextIOWrapper(stream,encoding="utf-8-sig"))
            columns=next(rows)
            cur.execute(f"SHOW COLUMNS FROM `{name}`")
            assert [r[0] for r in cur.fetchall()]==columns
            query=f"INSERT INTO `{name}` VALUES ("+",".join(["%s"]*len(columns))+")"
            while batch:=list(islice(rows,2500)):
                cur.executemany(query,batch)
            cur.execute(f"SELECT COUNT(*) FROM `{name}`")
            assert cur.fetchone()[0]==total
            print(name,total,flush=True)
    conn.commit()
    run_file("mysql/prepare.sql")
    actual=[]
    for num,query in enumerate(SQL,1):
        cur.execute(query)
        rows=[[float(x) if isinstance(x,Decimal) else x for x in row] for row in cur.fetchall()]
        result=pd.DataFrame(rows,columns=[c[0] for c in cur.description])
        print(f"Q{num}",rows,flush=True)
        pd.testing.assert_frame_equal(result,reference[num-1],check_dtype=False,check_exact=False,rtol=0,atol=0.000001)
        actual.append(result)
    verify(actual,post,users,audit)
    print("PASS: 12 MySQL results match both independent CSV totals and dashboard results.")

    from insights import retention, segments, ranking
    import numpy as np
    cohort = retention(users)
    groups = segments(users)
    stores = ranking(post[post.band=="Night"])
    assert len(cohort)==36 and cohort.loc[cohort["Weeks later"]==0,"Cohort size"].sum()==8968
    assert groups.Users.sum()==42000 and groups.Orders.sum()==29343
    assert groups.Users.iloc[2:].sum()==7687
    assert len(stores)==16 and (stores.Contribution>0).sum()==1
    assert abs(stores.Contribution.sum()+631513.4296)<.01
    assert np.allclose(stores.Staffing,56*2300)
    expected = [cohort.values, groups.reset_index()[["index","Users","Orders","GMV"]].values,
                stores[["Rank","City","Store","Orders","Contribution","CM per order"]].values]
    code = Path("mysql/insights.sql").read_text(encoding="utf-8")
    sql = [s.strip() for s in code.split(";") if s.strip()]
    assert len(sql)==3
    for title,q,want in zip(["Retention","Segments","Stores"],sql,expected):
        cur.execute(q)
        data=cur.fetchall()
        assert len(data)==len(want)
        for row,prior in zip(data,want):
            assert len(row)==len(prior)
            for got,target in zip(row,prior):
                if isinstance(target,str):
                    assert got==target
                else:
                    assert abs(float(got)-float(target))<0.00001,(title,got,target)
        print(title,"matches MySQL",flush=True)
    for age in (1,4):
        observed=cohort[cohort["Weeks later"]==age]
        print("Follow-up",age,observed["Active buyers"].sum(),observed["Cohort size"].sum())
    print(groups.round(2).to_string(index=False))
    print(stores.round(2).to_string(index=False))
