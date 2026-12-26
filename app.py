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
additional=["Cohort retention","Customer segments","Store rankings"]
nav=["Overview","Day vs night","Unit economics","Customers","Fee experiment","Forecast","Ask Owl","Data quality"]+additional+["CFO Decision Lab"]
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
elif page=="CFO Decision Lab":
    from decision_lab import show
    show(n,plot,colors)
elif page in additional:
    from insights import retention, segments, ranking
    def export(data,name):
        st.download_button("Download "+name.replace("_"," ")+" CSV",
                           data.round(4).to_csv(index=False).encode("utf-8-sig"),name+".csv")
    if page!="Store rankings":
        left,right=st.columns(2)
        home=left.selectbox("Home city",["All",*sorted(u.city.unique())])
        arm=right.selectbox("Assignment",["Both","control","free_delivery"])
        people=u
        if home!="All":
            people=people[people.city==home]
        if arm!="Both":
            people=people[people.experiment_group==arm]
        st.caption("All eight weeks · 00:00–03:59 IST · Customers grouped by home city. Fee-group comparisons here are descriptive.")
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
    st.subheader("Does the result survive adjustment?")
    effects = pd.read_csv(Path(__file__).with_name("fee_effects.csv")).set_index("Metric")
    if not np.allclose(effects.Raw,stats.loc[effects.index,"Difference"],atol=1e-7,rtol=0):
        st.warning("The experiment data changed. Rebuild fee_effects.csv before using the sensitivity check.")
    else:
        st.write("Customers in the free group had signed up about three days more recently. We compared the groups at the same mix of signup age, home city and order history.")
        st.info("After adjustment, free delivery added about 97 night orders per 1,000 assigned customers over eight weeks. Contribution before staffing fell by ₹12.48 per customer (95% interval from ₹10.84 to ₹14.03 lost).")
        units = {"Variable CM / assigned":"Contribution before staffing per assigned user (₹)",
                 "Orders / assigned":"Night orders per assigned user",
                 "Night conversion, %":"Night conversion (percentage points)",
                 "AOV":"Average order value (₹)",
                 "CM / order":"Contribution per order after staffing (₹)",
                 "Day orders / assigned":"Day orders per assigned user",
                 "Late minus early / week":"Change in weekly orders per user, last four weeks vs first four"}
        options = {v:k for k,v in units.items()}
        chosen = options[st.selectbox("Compare effects",list(options))]
        row = effects.loc[chosen]
        fig = go.Figure()
        for label,value,lo,hi,color in [
            ("Original",row.Raw,row["Raw low"],row["Raw high"],colors[0]),
            ("Adjusted",row.Adjusted,row.Low,row.High,colors[1])]:
            fig.add_trace(go.Scatter(x=[value],y=[label],mode="markers",showlegend=False,
                marker=dict(color=color,size=13),name=label,
                error_x=dict(type="data",symmetric=False,array=[hi-value],arrayminus=[value-lo],color=color,thickness=3),
                hovertemplate="%{x:+.4f}<extra>%{fullData.name}</extra>"))
        fig.add_vline(x=0,line_dash="dot",line_color="#c6bfd0")
        fig.update_xaxes(title="Free minus paid · 95% bootstrap intervals",rangemode="tozero")
        fig.update_yaxes(autorange="reversed")
        plot(fig,205)
        st.write(f"Adjusted difference **{row.Adjusted:+.4f}** · 95% interval **{row.Low:+.4f} to {row.High:+.4f}**.")
        st.caption("The interval crosses zero. The direction remains uncertain." if row.Low<=0<=row.High else
                   "Both endpoints are below zero. The free group had the lower outcome." if row.High<0 else
                   "Both endpoints are above zero. The free group had the higher outcome.")
        with st.expander("All seven effects and how to read them"):
            st.dataframe(effects.round(4),width="stretch")
            st.write("Each of 2,000 draws resamples whole customers within their assigned group, keeping nonbuyers and all eight weeks together. We refit separate linear models and average predictions over the pooled baseline mix. For AOV and contribution per order we divide predicted totals by predicted orders.")
            st.write("Low and high are the 2.5th and 97.5th percentiles for each outcome separately. The original experiment table uses normal intervals. Treat the adjusted results as sensitivity checks. Buyer mix and shared rider capacity still matter.")
        st.download_button("Download experiment comparison CSV",effects.to_csv().encode(),"fee_effects.csv","text/csv")
    st.subheader("Weekly demand and original estimates")
    plot(px.line(stats.tail(8).reset_index(),x="Metric",y=["Paid","Free"],markers=True,color_discrete_sequence=colors,labels={"value":"Orders per assigned user"}))
    st.dataframe(stats.round(5))
    st.write("Free minus paid. Each assigned user enters once, including nonbuyers. Pointwise normal intervals use user-level variation and linearized ratio errors. Conversion gaps are percentage points. Late minus early compares weekly averages for weeks 5–8 versus 1–4 within each user.")
    st.write("Shared capacity can link outcomes across users. Variable CM isolates the waiver at fixed staffing. Closing stores requires a separate experiment.")
elif page=="Forecast":
    from forecast import ALL, project
    st.subheader("Four weeks under unchanged pricing")
    st.caption("23 November – 20 December 2026 · Night deliveries, 00:00–04:00 IST · Same stores and fee mix")
    winner,hist,future,plan,scores,tests = project(n)
    scope = st.selectbox("Forecast market",[ALL,*sorted(n.city.unique())])
    month = plan[plan.Weeks==4].set_index("City")
    weekly = plan[plan.Weeks==1].set_index("City")
    total,weekrow = month.loc[scope],weekly.loc[scope]
    perf = scores[scores.City==scope].drop(columns="City").sort_values("MAE")
    mae = perf.loc[perf.Model==winner,"MAE"].iloc[0]
    a,b,c = st.columns(3)
    a.metric("Expected orders over four weeks",f"{total.Orders:,}")
    b.metric("80% prediction interval",f"{total['Low 80%']:,} – {total['High 80%']:,}")
    c.metric("Weekly backtest MAE",f"{mae:,.1f} orders")
    st.write(f"**{winner}** had the lowest average absolute error across the network. The same model applies to each city so their orders add up. The forecast repeats the latest Monday–Sunday pattern for four weeks." if winner=="Last week" else f"Network selection · {winner}")
    st.caption("Only eight weeks of history and one complete four-week test. The bands assume stable weekly demand. Changes in fees, coverage or holiday demand could move orders outside them.")
    dates = future.index[::7]
    series = future[scope].to_numpy().reshape(4,7).sum(axis=1)
    fig = go.Figure()
    fig.add_scatter(x=dates,y=[weekrow["Low 80%"]]*4,mode="lines",line_width=0,showlegend=False,hoverinfo="skip")
    fig.add_scatter(x=dates,y=[weekrow["High 80%"]]*4,mode="lines",line_width=0,fill="tonexty",
                    fillcolor="rgba(181,134,249,.19)",name="Weekly 80% range",hoverinfo="skip")
    fig.add_scatter(x=hist.index,y=hist[scope],mode="lines+markers",name="Observed",line_color=colors[0])
    fig.add_scatter(x=[hist.index[-1],*dates],y=[hist[scope].iloc[-1],*series],mode="lines+markers",
                    name="Forecast",line=dict(color=colors[1],dash="dot"))
    fig.update_xaxes(tickformat="%d %b",dtick=604800000)
    fig.update_yaxes(title="Orders per week")
    plot(fig,360)
    st.caption("Each shaded range applies to a single week. The four-week range above accounts for shared uncertainty in the estimated demand level.")
    tab1,tab2,tab3 = st.tabs(["Weekly plan","Nightly demand","Model accuracy"])
    with tab1:
        table = pd.DataFrame({"Week starting":dates.strftime("%d %b %Y"),"Orders":series,
                              "Low 80%":weekrow["Low 80%"],"High 80%":weekrow["High 80%"]})
        st.dataframe(table,hide_index=True,width="stretch")
        st.markdown("**Four-week totals across markets**")
        st.dataframe(month.drop(columns="Weeks"),width="stretch")
        st.caption("City ranges do not add up. The network range uses actual variation in total orders across all cities.")
    with tab2:
        pat = future[scope].iloc[:7]
        st.write(f"Plan for the highest volume on **{pat.idxmax():%A}** at **{pat.max():,} orders** per night in {scope}. The weekday pattern is a planning assumption.")
        fig = go.Figure(go.Bar(x=pat.index.strftime("%a"),y=pat,text=pat,textposition="auto",
                                marker_color=[colors[1] if v==pat.max() else colors[0] for v in pat]))
        fig.update_yaxes(title="Projected deliveries")
        plot(fig,285)
        st.dataframe(future.rename_axis("Date").reset_index(),hide_index=True,width="stretch")
    with tab3:
        st.write("Each test trains through week 4, 5, 6 or 7 and predicts the remaining weeks through week 8. These ten overlapping predictions include four one-week tests and only one four-week-ahead test.")
        st.dataframe(perf.round(2),hide_index=True,width="stretch")
        st.caption("MAE averages absolute weekly errors. RMSE gives large errors more weight. WAPE divides total absolute error by total observed orders. Lower is better. Network MAE selects the model. A city may have another local winner.")
        local = tests[tests.City==scope]
        full = local[(local.Model==winner)&(local["Through week"]==4)]
        st.write(f"Using only weeks 1–4, the selected method projected {full.Predicted.sum():,.0f} orders for weeks 5–8 in {scope}. Actual deliveries totaled {full.Observed.sum():,}. This period also contributed to model selection.")
        st.markdown("**Selected model by forecast horizon**")
        by_h = local[local.Model==winner].groupby("Horizon")["Absolute error"].agg(["size","mean"])
        st.dataframe(by_h.rename(columns={"size":"Tests","mean":"MAE"}).round(2),width="stretch")
        st.caption("Each model uses matching weekdays from last week, two weeks, four weeks, all available weeks or exponential smoothing with weight 0.5. The original one-week network comparison remains below.")
        base = tests[(tests.City==ALL)&(tests.Horizon==1)].groupby("Model")["Absolute error"].mean()
        st.write("Original one-week MAE · " + " · ".join(f"{k} {base[k]:.1f}" for k in ["Last week","2-week mean","4-week mean"]))
        st.write("Approximate Student t prediction intervals assume independent weeks with stable mean and variance. They exclude model selection uncertainty. Backtest scores describe the data used for selection.")
        st.download_button("Download backtest CSV",tests.to_csv(index=False).encode(),"night_backtest.csv","text/csv")
    st.download_button("Download 28-night forecast CSV",future.to_csv().encode(),"night_forecast.csv","text/csv")
    st.subheader("Do night buyers order more by day?")
    st.dataframe(u.groupby(u.n.gt(0).rename("Night buyer"))[["prior","day"]].mean())
    st.caption("Equal eight-week windows. Night buyers select themselves. See Fee experiment for randomized daytime evidence.")
elif page=="Ask Owl":
    from owl import answer, Clarify, STARTERS
    st.subheader("Ask about deliveries")
    st.caption("Rule-based answers from cleaned orders. The cards above follow the dashboard filters. Named filters in a question override them for that answer. Check the scope beneath each question.")
    filters=dict(city=city,band=band,week=week,experiment_group=group)
    ss=st.session_state
    if ss.get("owl_filters")!=filters:
        ss.owl_filters=filters
        ss.owl_context={}
    history=ss.setdefault("owl_history",[])
    def queue_owl(prompt=None):
        ss.owl_pending=prompt or ss.owl_input
        ss.owl_input=""
    def reset_owl():
        ss.owl_history=[]
        ss.owl_context={}
        ss.owl_input=""
        ss.pop("owl_pending",None)
    pending=ss.pop("owl_pending","").strip()
    if pending:
        try:
            result=answer(pending,p,u,filters,ss.owl_context)
            ss.owl_context=result["context"]
        except Clarify as err:
            result={"error":str(err),"suggestions":STARTERS}
        history.append((pending[:240],result))
        del history[:-20]
    if history:
        if len(history)>1:
            with st.expander(f"Earlier questions · {len(history)-1}"):
                for prompt,old in history[:-1]:
                    st.text(prompt)
                    if "error" in old:
                        st.caption(old["error"])
                    else:
                        st.caption(old["scope"])
                        st.markdown(old["text"])
                    st.divider()
        prompt,current=history[-1]
        with st.chat_message("user"):
            st.text(prompt)
        with st.chat_message("assistant",avatar="🦉"):
            if "error" in current:
                st.info(current["error"])
            else:
                st.caption(current["scope"])
                st.markdown(current["text"])
                chart=current["chart"]
                if len(chart)>1:
                    fig=go.Figure()
                    for i,col in enumerate(chart):
                        if current["line"]:
                            fig.add_scatter(x=chart.index,y=chart[col],name=col,mode="lines+markers",line_color=colors[i])
                        else:
                            fig.add_bar(x=chart.index,y=chart[col],name=col,
                                        marker_color=["#ff998f" if v<0 else colors[0] for v in chart[col]])
                    fig.update_yaxes(title=current["unit"])
                    fig.update_xaxes(type="category")
                    plot(fig,310)
                with st.expander("Show calculation and source totals"):
                    st.write(current["formula"])
                    st.dataframe(current["table"].round(3),width="stretch")
                    st.download_button("Download answer CSV",current["table"].to_csv().encode(),"owl_answer.csv","text/csv")
    tips=history[-1][1]["suggestions"] if history and ss.owl_context else STARTERS
    for cell,tip in zip(st.columns(3),tips):
        cell.button(tip,on_click=queue_owl,args=(tip,),width="stretch")
    st.text_input("Ask Owl",key="owl_input",max_chars=240,placeholder="Compare night margin in Hyderabad and Bengaluru",
                  on_change=queue_owl)
    st.button("Clear chat",on_click=reset_owl)
    st.caption("Try orders, GMV, net GMV, AOV, margin, total contribution, buyers, refund rate, repeat or on-time rate. Ask one metric at a time. Follow up with ‘By week’ or ‘What about Mumbai?’. Changing filters resets context. This session keeps the last 20 turns.")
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

elif page=="Cohort retention":
    st.subheader("Who came back in a later week?")
    cohort=retention(people)
    if cohort.empty:
        st.info("No night buyers in this group.")
        st.stop()
    cols=st.columns(3)
    buyers=int(cohort.loc[cohort["Weeks later"]==0,"Cohort size"].sum())
    cols[0].metric("Night buyers",f"{buyers:,}")
    for col,age,title in [(cols[1],1,"Next week"),(cols[2],4,"Four weeks later")]:
        eligible=cohort[cohort["Weeks later"]==age]
        denom=int(eligible["Cohort size"].sum())
        back=int(eligible["Active buyers"].sum())
        col.metric(title,f"{100*back/denom:.1f}%" if denom else "—")
        col.caption(f"{back:,} of {denom:,} eligible buyers")
    def matrix(key):
        return cohort.pivot(index="First week",columns="Weeks later",values=key).reindex(columns=range(8))
    rates=matrix("Retention %")
    starts=pd.Timestamp("2026-09-28")
    labels=[(starts+pd.Timedelta(days=7*(int(i)-1))).strftime("%d %b") for i in rates.index]
    periods=["First"]+[f"+{i} wk" for i in range(1,8)]
    fig=go.Figure(go.Heatmap(z=rates.to_numpy(),x=periods,y=labels,
        customdata=np.dstack([matrix("Active buyers"),matrix("Cohort size")]),
        colorscale=[[0,"#25232e"],[.35,"#573784"],[1,"#7746ad"]],zmin=0,zmax=100,
        text=rates.map(lambda v:"" if pd.isna(v) else f"{v:.1f}%").to_numpy(),
        texttemplate="%{text}",textfont=dict(color="#faf7ff"),xgap=4,ygap=4,showscale=False,
        hoverongaps=False,hovertemplate="%{y} · %{x}<br>%{customdata[0]:,.0f} of %{customdata[1]:,.0f} buyers<extra></extra>"))
    fig.update_yaxes(autorange="reversed",type="category",title="First night order · week of")
    fig.update_xaxes(side="top",type="category")
    plot(fig,400)
    st.caption("Each row starts with a buyer’s first night-order week. A return counts once in that exact week, even after a gap. Blank cells fall beyond 22 November. The headline rates pool only cohorts with enough follow-up.")
    st.info("Repeat rate includes another order in the same week. This view measures return in a different week.")
    export(cohort,"cohort_retention")

elif page=="Customer segments":
    st.subheader("Which customers drive night demand?")
    seg=segments(people)
    cross=int(seg.Users.iloc[3:].sum())
    a1,a2,a3=st.columns(3)
    a1.metric("Assigned users",f"{len(people):,}")
    a2.metric("Bought across weeks",f"{cross:,}")
    a3.metric("4+ weeks · order share",f"{seg['Orders %'].iloc[-1]:.1f}%")
    chart=seg.melt(id_vars="Segment",value_vars=["Users %","Orders %"],var_name="Share",value_name="Percent")
    fig=px.bar(chart,x="Percent",y="Segment",color="Share",barmode="group",orientation="h",
               color_discrete_sequence=colors,text_auto=".1f",category_orders={"Segment":seg.Segment.tolist()})
    fig.update_xaxes(ticksuffix="%",title=None)
    fig.update_yaxes(title=None)
    plot(fig,370)
    st.caption("Each assigned customer belongs to one group. An active week contains at least one night delivery. Same-week repeat buyers placed several orders in just one week.")
    st.dataframe(seg.round(2),hide_index=True,width="stretch")
    st.caption("GMV, contribution, AOV and contribution per order are in rupees. A late first purchase leaves fewer weeks to qualify for the 4+ group. Use Cohort retention to compare equal follow-up periods.")
    export(seg,"customer_segments")

elif page=="Store rankings":
    st.subheader("Which stores covered overnight staffing?")
    left,right=st.columns(2)
    market=left.selectbox("Store city",["All",*sorted(n.city.unique())])
    basis=right.selectbox("Rank by",["Contribution","CM per order"])
    observed=n if market=="All" else n[n.city==market]
    ranks=ranking(observed,basis)
    best=ranks.iloc[0]
    a1,a2,a3=st.columns(3)
    a1.metric("Profitable stores",f"{int((ranks.Contribution>0).sum())} of {len(ranks)}")
    a2.metric("Highest ranked",best.Store)
    a3.metric("Total contribution",money(ranks.Contribution.sum()))
    st.caption("Actual results across 56 nights and both fee groups. Each store carries ₹1,28,800 in staffing. Ranks recalculate within the selected city.")
    fig=go.Figure(go.Bar(x=ranks[basis],y=ranks.Store,orientation="h",customdata=ranks[["City","Orders"]].values,
        marker_color=["#53dbad" if x>0 else "#ff998f" for x in ranks[basis]],
        hovertemplate="%{y} · %{customdata[0]}<br>%{customdata[1]:,} orders<br>₹%{x:,.2f}<extra></extra>"))
    fig.update_xaxes(title=basis+" · ₹",zeroline=True,zerolinecolor="#ccc5de")
    fig.update_yaxes(autorange="reversed",type="category",dtick=1)
    plot(fig,max(270,len(ranks)*29+70))
    st.write(f"{best.Store} in {best.City} averaged {best['Orders per shift']:.1f} orders per night. At its actual basket and fee mix, it needed {best['Break-even per shift']:.1f} to cover staffing.")
    st.dataframe(ranks.round(2),hide_index=True,width="stretch")
    st.caption("Break-even orders per shift = ₹2,300 divided by average contribution before staffing. See Unit economics to simulate fee changes.")
    export(ranks,"store_rankings")
