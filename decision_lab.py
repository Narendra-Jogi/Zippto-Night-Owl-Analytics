"""Night contribution scenarios. All calculations refer to the same 56 nights."""
import numpy as np
import pandas as pd

# Fee None preserves each store's recorded fee mix.
PRESETS = {"Current operations":(None,58,7,2300,100),
           "Growth first":(10,58,7,2300,110),
           "Profitability first":(30,50,7,2000,90)}

def baseline(n):
    g=n.groupby(["city","store_id"]).agg(orders=("cm","size"),actual=("cm","sum"),
        revenue=("revenue","sum"),fees=("delivery_fee","sum"),staff=("store","sum"))
    g["goods"]=g.revenue-g.fees
    return g.reset_index()

def simulate(base,active,fee,rider,pack,staff,volume,avoidable=0):
    d=base.copy()
    live=d.store_id.isin(active)
    d["Open"]=live
    d["Fee"]=d.fees/d.orders if fee is None else float(fee)
    d["Unit before staffing"]=d.goods/d.orders+d.Fee-rider-pack
    d["Projected orders"]=d.orders*volume/100*live
    d["Fixed cost"]=np.where(live,56*staff,d.staff*(1-avoidable/100))
    d["Projected CM"]=d["Projected orders"]*d["Unit before staffing"]-d["Fixed cost"]
    d["Change"]=d["Projected CM"]-d.actual
    d["CM per order"]=d["Projected CM"]/d["Projected orders"].where(live)
    d["Break-even orders per night"]=staff/d["Unit before staffing"].where(live & d["Unit before staffing"].gt(0))
    d["Orders per night"]=d["Projected orders"]/56
    return d

def threshold(d):
    # Include unavoidable costs across all closed stores. Hold open-store mix fixed.
    qty=d.loc[d.Open,"orders"].sum()
    variable=(d.orders*d.Open*d["Unit before staffing"]).sum()
    return int(np.ceil(qty*d["Fixed cost"].sum()/variable)) if variable>0 else None

def rupees(v):
    return ("−" if v<0 else "")+f"₹{abs(v):,.2f}"

def show(n,plot,colors):
    import streamlit as st
    import plotly.graph_objects as go
    base=baseline(n)
    cities=sorted(base.city.unique())
    st.subheader("What would it take to break even?")
    st.caption("Eight-week simulation · 28 Sep – 22 Nov 2026 · Compare hypothetical changes with the actual 16-store network.")
    choice=st.selectbox("Starting strategy",[*PRESETS,"Custom"])
    if choice=="Custom":
        left,right=st.columns(2)
        keep=left.checkbox("Keep recorded fees",value=False)
        fee=left.slider("Flat delivery fee (₹)",0,50,25,disabled=keep)
        if keep:
            fee=None
        rider=left.slider("Rider cost per order (₹)",30,80,58)
        pack=right.slider("Packaging per order (₹)",3,15,7)
        staff=right.slider("Staffing per store-night (₹)",1000,3000,2300,50)
        volume=right.slider("Order volume vs actual (%)",50,120,100)
    else:
        fee,rider,pack,staff,volume=PRESETS[choice]
    price="Recorded fees" if fee is None else f"₹{fee} fee on every delivery"
    st.write(f"**{price}** · ₹{rider} rider · ₹{pack} packaging · ₹{staff:,} per open store-night · {volume}% volume")
    st.caption("Preset volumes and cost reductions are assumptions. The fee experiment does not estimate demand at these prices.")
    a,b=st.columns(2)
    markets=a.multiselect("Cities operating at night",cities,default=cities)
    available=sorted(base[base.city.isin(markets)].store_id)
    omit=b.multiselect("Stores to close within these cities",available)
    active=set(available)-set(omit)
    saving=0
    if len(active)<len(base):
        saving=st.slider("Staffing cost avoided at closed stores (%)",0,100,0,5)
        st.caption("Closed stores lose all orders. Their original staffing cost remains unless you explicitly assume savings. No demand moves to another store or time.")
    d=simulate(base,active,fee,rider,pack,staff,volume,saving)
    gross=d["Projected CM"].sum()
    actual=d.actual.sum()
    change=gross-actual
    qty=d["Projected orders"].sum()
    target=threshold(d)
    profitable=int((d["Projected CM"]>0).sum())
    a,b,c=st.columns(3)
    a.metric("Projected contribution",rupees(gross))
    b.metric("Change vs actual",rupees(change))
    c.metric("Contribution per order",rupees(gross/qty) if qty else "—")
    a,b,c=st.columns(3)
    a.metric("Projected orders",f"{qty:,.0f}")
    b.metric("Break-even orders",f"{target:,}" if target is not None else "—")
    c.metric("Profitable open stores",f"{profitable} of {len(active)}")
    if not active:
        st.info("No stores are open. Only unavoidable staffing costs remain.")
    elif target is None:
        st.warning("Each additional order contributes zero or less before staffing. Revisit pricing and variable costs.")
    elif gross>=0:
        st.success(f"This scenario covers staffing. Test whether the network can sustain at least {target/56:,.1f} orders per night before expanding.")
    else:
        st.info(f"At this mix, break-even requires about {(target-qty)/56:,.1f} additional orders per night across the open stores. Test fees or staffing before expanding.")
    st.caption(f"Actual contribution {rupees(actual)} · Projected 30-night contribution {rupees(gross*30/56)} · 30-night change {rupees(change*30/56)} at the same daily pace.")
    city=d.groupby("city")[["actual","Projected CM","Change"]].sum().rename(columns={"actual":"Actual CM"})
    fig=go.Figure()
    for label,color in zip(["Actual CM","Projected CM"],colors):
        fig.add_bar(x=city.index,y=city[label],name=label,marker_color=color,hovertemplate="%{x} · ₹%{y:,.2f}<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Eight-week contribution · ₹",zerolinecolor="#9792aa")
    plot(fig,335)
    st.dataframe(city.round(2),width="stretch")
    st.markdown("**Store decisions**")
    detail=d[["city","store_id","Open","orders","Projected orders","actual","Projected CM","Change",
              "CM per order","Orders per night","Break-even orders per night","Fixed cost","Fee"]].sort_values("Projected CM",ascending=False)
    st.dataframe(detail.round(2),hide_index=True,width="stretch")
    with st.expander("How the simulation works"):
        st.write("Open stores keep their historical basket and discount mix. Multiply actual orders by the volume assumption, then multiply by 22% of the average discounted basket plus fee less rider and packaging. Deduct 56 staffing shifts per open store and any unavoidable cost at closed stores.")
        st.write("Break-even divides all remaining fixed costs by weighted contribution per order before staffing and rounds up. Fractional expected orders remain in financial calculations. The 30-night figure scales the result by 30/56. Contribution excludes corporate overhead. Actual refunds follow the same treatment as Unit economics.")
    export=detail.assign(Strategy=choice,Fee_policy=price,Rider_cost=rider,Packaging=pack,
                         Staffing_per_open_night=staff,Volume_pct=volume,Avoidable_pct=saving)
    st.download_button("Download scenario CSV",export.round(4).to_csv(index=False).encode("utf-8-sig"),"cfo_scenario.csv","text/csv")
