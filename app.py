from pathlib import Path
import pandas as pd
import numpy as np
import requests
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from scipy.stats import binomtest, chi2_contingency
from engine import build, compare, SQL

st.set_page_config(page_title="Zippto · Night Owl",page_icon="🦉",layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Manrope:wght@600;700;800&display=swap');
.stApp, .stApp p, .stApp label, .stApp button {font-family:Inter, sans-serif}
.stApp h1,.stApp h2,.stApp h3,.value{font-family:Manrope,sans-serif;letter-spacing:-.025em}
.stApp h1{font-size:clamp(1.65rem,3vw,2.25rem);border-bottom:1px solid #583974;margin-bottom:14px}
.grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px;margin:8px 0 16px}
.tile,.spot{padding:16px 12px;border:1px solid #37363f;border-radius:14px;background:#191b20;color:#d4cddd;font-size:13px}
.spot{padding:24px;background:linear-gradient(120deg,#302138,#191b20);line-height:2}
.value{font-size:clamp(18px,1.7vw,29px);color:#faf8ff;font-weight:600;font-variant-numeric:tabular-nums}
.loss{color:#ff998f}.gain{color:#53dbad}
@media(max-width:1150px){.grid{grid-template-columns:repeat(3,1fr)}}
@media(max-width:600px){.grid{grid-template-columns:repeat(2,1fr)}}
</style>""",unsafe_allow_html=True)
nav=["Overview","Day vs night","Unit economics","Customers","Fee experiment","Forecast","Ask Owl","Data quality"]
with st.sidebar:
    logo=Path("Zippto Night Owl Dashboard Banner.png")
    if logo.exists():
        st.image(str(logo),width="stretch")
    else:
        st.image("assets/owl.svg",width="stretch")
        st.caption("NIGHT OWL  /  The city sleeps. The data speaks.")
    page=st.radio("Workspace",nav)
    st.link_button("Open CFO report ↗","https://github.com/Narendra-Jogi/Zippto-Night-Owl-Analytics/blob/main/Report.pdf")
    st.divider()
    st.caption("Narendra Jogi · India AI Open")

@st.cache_data(show_spinner="Checking orders, costs and 12 SQL results…",max_entries=1)
def load_data(data):
    return build(data)

try:
    p,u,audit,answers,fixed=load_data(None)
except requests.RequestException:
    st.error("The organizer’s dataset is unavailable. Please try again shortly.")
    st.stop()

def plot(fig,height=315):
    fig.update_layout(template="plotly_dark",paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif",color="#e9e5ee"),margin=dict(l=10,r=15,t=15,b=10),
        height=height,legend=dict(orientation="h",y=-.24),hoverlabel=dict(bgcolor="#292431"))
    fig.update_xaxes(gridcolor="#303039")
    fig.update_yaxes(gridcolor="#303039")
    st.plotly_chart(fig,width="stretch",config={"displaylogo":False})

def money(x):
    return ("−" if x<0 else "")+"₹"+(f"{abs(x)/1e7:.2f} Cr" if abs(x)>=1e7 else f"{abs(x)/1e5:.2f} lakh" if abs(x)>=1e5 else f"{abs(x):,.2f}")

def summarize(x):
    return pd.Series({"Orders":len(x),"GMV":x.gmv.sum(),"AOV":x.gmv.mean(),"CM / order":x.cm.mean(),
        "Repeat %":100*x.customer_id.value_counts().ge(2).mean(),"On time %":100*x.ontime.mean()})

st.caption("ZIPPTO   /   28 SEP – 22 NOV 2026   /   IST")
st.title("Delivery performance" if page=="Overview" else page)
colors=["#bc8bef","#64cdc2","#adb8e9","#efb873"]
n=p[p.band=="Night"]
if page in ["Overview","Customers","Ask Owl","Day vs night"]:
    a,b,c,d=st.columns(4)
    city=a.selectbox("City",["All",*sorted(p.city.unique())])
    band=b.selectbox("Hour band",["Both"] if page=="Day vs night" else ["Night","Day","Both"])
    week=c.selectbox("Launch week",["All",*range(1,9)])
    group=d.selectbox("Fee group",["Both","control","free_delivery"])
    f=p
    for k,v in [("city",city),("band",band),("week",week),("experiment_group",group)]:
        if v not in ("All","Both"):
            f=f[f[k]==v]
    if f.empty:
        st.info("No deliveries in this selection.")
        st.stop()
    metrics=summarize(f)
    tiles=[]
    for label,val in metrics.items():
        display=f"{val:,.0f}" if label=="Orders" else f"{val:.2f}%" if "%" in label else money(val)
        tone="loss" if val<0 else ""
        tiles.append(f'<div class="tile">{label}<div class="value {tone}">{display}</div></div>')
    st.markdown('<div class="grid">'+"".join(tiles)+'</div>',unsafe_allow_html=True)
    st.caption("Repeat counts buyers with two or more deliveries in this selection. Costs retain their store-date allocation.")
else:
    st.caption("Full study population · 42,000 assigned customers · midnight to 04:00 IST excluded at 04:00")

if page=="Overview":
    left,right=st.columns(2)
    with left:
        total=f.cm.sum()
        tone="loss" if total<0 else "gain"
        st.markdown(f"""<div class="spot">Total contribution
        <div class="value {tone}" style="font-size:2rem">{money(total)}</div>
        Before staffing &nbsp; {money(f.variable.sum())}<br>
        Overnight staffing &nbsp; {money(f.store.sum())}<br>
        Net GMV &nbsp; {money(f.net.sum())}</div>""",unsafe_allow_html=True)
    with right:
        st.subheader("Contribution per order · ₹")
        g=f.groupby("city",as_index=False).cm.mean().sort_values("cm")
        plot(px.bar(g,x="cm",y="city",orientation="h",text_auto=".2f",color_discrete_sequence=colors,labels={"cm":"₹ per delivery","city":""}),245)
    if (city,band,week,group)==("All","Night","All","Both"):
        st.info("Bengaluru needs 81.7% of current volume to break even at ₹25. Explore the fee and demand sliders under Unit economics.")
    st.subheader("Demand over time")
    unit="week" if week=="All" else "date"
    trend=f.groupby([unit,"band"]).size().reset_index(name="Orders")
    plot(px.line(trend,x=unit,y="Orders",color="band",markers=True,color_discrete_sequence=colors),260)
    st.subheader("Drill down to a store")
    market=st.selectbox("Inspect market",sorted(f.city.unique()))
    sub=f[f.city==market]
    st.dataframe(pd.DataFrame({k:summarize(x) for k,x in sub.groupby("store_id")}).T.round(2),width="stretch")
    store_id=st.selectbox("Inspect store",sorted(sub.store_id.unique()))
    rows=sub[sub.store_id==store_id].groupby(["week","hour"]).agg(orders=("gmv","size"),GMV=("gmv","sum"),CM_per_order=("cm","mean")).round(2)
    st.dataframe(rows,width="stretch")
    st.download_button("Download hourly breakdown",rows.to_csv().encode(), "store_hours.csv")

elif page=="Day vs night":
    st.subheader("Compare the same market and fee group")
    st.dataframe(pd.DataFrame({k:summarize(x) for k,x in f.groupby("band")}).T.round(2))
    heat=f.groupby([f.date.dt.dayofweek,"hour"]).size().unstack(fill_value=0).reindex(index=range(7),columns=range(24),fill_value=0)
    heat.index=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    plot(px.imshow(heat,aspect="auto",color_continuous_scale=["#171821","#704591","#d0a6ff"],labels={"x":"Hour IST","y":"","color":"Orders"}))
    g=f.groupby(["hour","band"],as_index=False).cm.mean()
    plot(px.bar(g,x="hour",y="cm",color="band",color_discrete_sequence=colors,labels={"cm":"₹ per order"}))

elif page=="Customers":
    counts=f.customer_id.value_counts()
    st.write(f"{counts.ge(2).sum():,} repeat buyers among {len(counts):,} buyers.")
    bins=pd.cut(counts,[0,1,2,4,9,np.inf],labels=["1","2","3–4","5–9","10+"])
    hist=bins.value_counts(sort=False).rename_axis("Orders").reset_index(name="Buyers")
    plot(px.bar(hist,x="Orders",y="Buyers",color_discrete_sequence=colors))
    st.subheader("Full cohort · daytime orders per customer")
    st.dataframe(u.groupby(u.n.gt(0).rename("Night buyer"))[["prior","day"]].mean().rename(columns={"prior":"Before","day":"After"}).round(4))
    st.caption("Both windows are eight weeks. Night buyers self-select. See Fee experiment for randomized daytime results.")

elif page=="Unit economics":
    st.subheader("From revenue to contribution · ₹ per order")
    market=st.selectbox("Market",["All",*sorted(p.city.unique())])
    h=p if market=="All" else p[p.city==market]
    st.dataframe(h.groupby(["city","band"])[["gmv","discount","delivery_fee","revenue","rider","pack","store","cm","stress"]].mean().round(2))
    st.caption("Revenue = 22% × (GMV − discount) + fee. Stress also deducts 22% of refunds.")
    n=h[h.band=="Night"]
    plot(go.Figure(go.Waterfall(x=["Night revenue","Rider","Packaging","Store","Contribution"],
        measure=["absolute","relative","relative","relative","total"],
        y=[n.revenue.mean(),-n.rider.mean(),-n.pack.mean(),-n.store.mean(),0],
        decreasing=dict(marker_color="#fa9f90"),totals=dict(marker_color="#bc8bef"))))
    st.subheader("How much demand can a paid shift lose?")
    st.caption("Fixed basket mix, route rates and capacity. Retained volume is an assumption.")
    fee=st.slider("Night fee in ₹",0,50,25)
    keep = st.slider("Volume retained (%)",50,110,90)/100
    b = n.assign(paid=n.variable-n.delivery_fee+fee).groupby(["city","store_id"]).agg(orders=("gmv","size"),paid_unit=("paid","mean"),actual=("cm","sum"))
    b["orders / shift"] = b.orders/56
    b["needed / shift"] = fixed/b.paid_unit
    b["required retention %"] = 100*b["needed / shift"]/b["orders / shift"]
    b["scenario CM"] = keep*b.orders*b.paid_unit-56*fixed
    st.metric("Eight-week scenario contribution",f"₹{b['scenario CM'].sum():,.0f}")
    plot(px.bar(b.groupby(level=0)[["actual","scenario CM"]].sum().reset_index(),x="city",y=["actual","scenario CM"],barmode="group",color_discrete_sequence=colors))
    st.dataframe(b.sort_values("required retention %").round(2))
    st.caption("Above 100% means the location needs additional orders even if every current purchase stays.")
elif page=="Fee experiment":
    st.subheader("Does free delivery build lasting demand?")
    counts = u.experiment_group.value_counts()
    st.write(counts.to_dict())
    st.write(f"50:50 exact test p = {binomtest(int(counts.control),len(u)).pvalue:.4f} · City balance p = {chi2_contingency(pd.crosstab(u.city,u.experiment_group))[1]:.4f}")
    stats = compare(u)
    st.metric("Night orders per assigned user · relative lift",f"{answers[-1].iloc[0,2]:+.2f}%")
    plot(px.line(stats.tail(8).reset_index(),x="Metric",y=["Paid","Free"],markers=True,color_discrete_sequence=colors,labels={"value":"Orders per assigned user"}))
    st.dataframe(stats.round(5))
    st.write("Free minus paid. Each assigned user enters once, including nonbuyers. Pointwise normal intervals use user-level variation and linearized ratio errors. Conversion gaps are percentage points. Late minus early compares weekly averages for weeks 5–8 versus 1–4 within each user.")
    st.write("Check the signup-age imbalance. Shared capacity can link outcomes across users. Variable CM isolates the waiver at fixed staffing. Closing stores requires a separate experiment.")
elif page=="Forecast":
    st.subheader("Four weeks under unchanged pricing")
    y = n.groupby("week").size()
    scores = {k:np.mean([abs(y.iloc[i]-y.iloc[i-k:i].mean()) for i in range(4,8)]) for k in (1,2,4)}
    best = min(scores,key=scores.get)
    pred = round(y.tail(best).mean())
    st.metric("Expected orders over four weeks",f"{pred*4:,}")
    st.write("Rolling one-week mean absolute error by lookback", {str(k):float(v) for k,v in scores.items()})
    fig=go.Figure()
    fig.add_scatter(x=list(range(1,9)),y=y.tolist(),name="Observed",line_color=colors[0])
    fig.add_scatter(x=list(range(8,13)),y=[y.iloc[-1]]+[pred]*4,name="Forecast",line=dict(dash="dot",color=colors[1]))
    plot(fig)
    st.dataframe(pd.DataFrame({"Week starting":pd.date_range("2026-11-23",periods=4,freq="7D"),"Orders":pred}))
    st.caption("Four one-step holdouts offer limited evidence for a month-long projection. Rerun after any fee change.")
    st.subheader("Do night buyers order more by day?")
    st.dataframe(u.groupby(u.n.gt(0).rename("Night buyer"))[["prior","day"]].mean())
    st.caption("Equal eight-week windows. Night buyers select themselves. See Fee experiment for randomized daytime evidence.")
elif page=="Ask Owl":
    st.write("Rule-based answers for the current selection. Try ‘Which city has the lowest margin?’ or ‘Repeat by week’.")
    question = st.text_input("Ask about orders, GMV, AOV, margin, repeat or on time")
    if question and not f.empty:
        q = question.lower()
        metric = next((v for k,v in [("margin","CM / order"),("profit","CM / order"),("repeat","Repeat %"),("on time","On time %"),("on-time","On time %"),("aov","AOV"),("gmv","GMV"),("orders","Orders")] if k in q),None)
        key = next((v for k,v in [("week","week"),("store","store_id"),("city","city"),("cities","city"),("group","experiment_group"),("hour","hour")] if k in q),"band")
        if metric:
            s = pd.Series({k:summarize(g)[metric] for k,g in f.groupby(key)},name=metric).sort_values(ascending=any(t in q for t in ["lowest","worst","least"]))
            st.write(f"{s.index[0]} ranks first in this ordering at {s.iloc[0]:,.2f} ({metric}).")
            st.dataframe(s.round(2))
        else:
            st.info("Choose a supported metric and a city, store, week, group or hour breakdown.")
elif page=="Data quality":
    st.success("All 12 SQL results matched the independent CSV calculations.")
    steps=["Raw","Unique events","Real events","After cancellations","Delivered"]
    trace=pd.DataFrame({"Stage":steps,"Rows":[audit[k] for k in steps]})
    trace["Removed"]=trace.Rows.diff().fillna(0).mul(-1).astype(int)
    st.dataframe(trace,hide_index=True)
    st.caption("Refund rows are linked to the original sale before exclusion. Time and city corrections overlap.")
    st.json(audit)
    for i,(sql,answer) in enumerate(zip(SQL,answers),1):
        st.markdown(f"**Q{i}**")
        st.dataframe(answer,hide_index=True)
        st.code(sql,language="sql")
    st.download_button("Save SQL",";\n\n".join(SQL)+";","answers.sql")