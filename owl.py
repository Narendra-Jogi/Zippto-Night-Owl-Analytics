"""Deterministic question routing. User text is never evaluated or sent offsite."""
import re
import pandas as pd
from engine import compare

CM = "CM / order"
TOTAL = "Total contribution"
FORMULA = {
    "Orders":"Count of delivered orders",
    "GMV":"Sum of gross basket values before discounts and refunds",
    "Net GMV":"Sum of basket values less linked refunds",
    "AOV":"Gross GMV ÷ delivered orders",
    CM:"Average of 22% × (basket − discount) + fee − rider − packaging − allocated staffing",
    TOTAL:"Sum of order contributions after allocated staffing",
    "Repeat %":"100 × buyers with at least two deliveries ÷ distinct buyers within each result",
    "On time %":"100 × orders delivered within promised minutes ÷ delivered orders",
    "Refund %":"100 × refunded rupees ÷ gross GMV",
    "Buyers":"Distinct customers with a delivery"
}
PATTERNS = [
    ("Net GMV",r"net gmv"), ("AOV",r"aov|average (?:order|basket) (?:value|size)"),
    (TOTAL,r"total (?:contribution(?: margin)?|profit|margin|loss)"),
    (CM,r"cm|(?:contribution )?margin|profit(?:ability)?|loss(?:es)?|losing money|contribution"),
    ("Repeat %",r"repeat(?: rate)?"), ("On time %",r"on time|punctuality"),
    ("Refund %",r"refund(?: rate)?"), ("GMV",r"gmv"),
    ("Buyers",r"(?:unique |distinct )?(?:buyers|customers)"),
    ("Orders",r"orders?|deliveries|volume|demand")
]
LABEL = {"city":"City","store_id":"Store","week":"Week","hour":"Hour IST",
         "experiment_group":"Fee group","band":"Shift"}
WORDS = set("""a an the and or vs versus compare comparison between with against what which where
how many much was were is are did do does show give tell us me please can you our for from in during
of at on by per to across each it its that this about now then also same only all both any there
get break down breakdown into split rank ranked ranking list highest lowest best worst most least
fewest largest smallest high low more less lower higher first last has had have than why explain
drivers drive drives cost costs up lost money negative positive made make making generating
we placed delivered deliver received recorded see generated there their please performing perform performance trend weekly hourly launch since late time rate percentage number
city cities store stores week weeks hour hours group groups fee shift shifts band bands
order delivery paid control free day night daytime nighttime repeat""".split())
STARTERS = ["Which city has the lowest margin?", "Repeat by week", "Did free delivery build a habit?"]

class Clarify(ValueError):
    pass

def fmt(metric,v):
    if metric in ("Orders","Buyers"):
        return f"{v:,.0f}"
    if "%" in metric:
        return f"{v:.2f}%"
    return ("−" if v<0 else "")+f"₹{abs(v):,.2f}"

def experiment(users):
    d=compare(users)
    lift=100*d.loc["Orders / assigned","Difference"]/d.loc["Orders / assigned","Paid"]
    cost=d.loc["Variable CM / assigned","Difference"]
    fade=d.loc["Late minus early / week"]
    data=d.loc[[f"Week {i}" for i in range(1,9)],["Paid","Free"]]*1000
    data.index.name="Week"
    return dict(scope=f"Full randomized trial · {len(users):,} assigned users · all cities and weeks",
        text=f"Free delivery lifted night orders per assigned user by {lift:.2f}%. Contribution before staffing fell by ₹{abs(cost):.2f} per assigned user. The weekly advantage shrank by {abs(fade.Difference)*1000:.2f} orders per 1,000 users between the first and last four weeks. This does not establish a lasting habit.",
        formula="Weekly orders per 1,000 = 1,000 × night deliveries ÷ everyone assigned to that arm, including nonbuyers. Lift = free rate ÷ paid rate − 1. See Fee experiment for intervals.",
        table=data,chart=data,unit="Night orders per 1,000 assigned",line=True,
        suggestions=["Night margin by group","Night orders by week","Repeat by city"],context={})

def parse(question,p,filters,prev):
    q=" ".join(re.sub(r"[-_?,.!:]+"," ",question.lower()).split())
    if len(question)>240 or not q:
        raise Clarify("Ask one short question, up to 240 characters.")
    if re.search(r"\b(what if|simulate|charge|scenario|raise|cut|change fee)\b|₹",q):
        raise Clarify("For a hypothetical fee or volume change, use the sliders in Unit economics.")
    if re.search(r"\b(predict|forecast|next|future)\b",q):
        raise Clarify("Open Forecast for the next 28 nights and city prediction ranges.")
    if re.search(r"\b(retention|cohort)\b",q):
        raise Clarify("Open Cohort retention for exact-week returns, or ask for repeat rate here.")
    q=q.replace("order count","orders").replace("total orders","orders").replace("lose money","loss")
    q=q.replace("most negative","lowest").replace("on time delivery rate","on time")
    q=q.replace("repeat customers","repeat rate").replace("repeat buyers","repeat rate")
    q=q.replace("losing more money","loss").replace("losing less money","loss").replace("making money","profit")
    if re.search(r"\bweek\s*\d+\s+(to|through|until)\b",q):
        raise Clarify("Choose a single week or compare two specific weeks using ‘week 1 vs week 8’.")
    q=q.replace("bangalore","bengaluru").replace("gurgaon","gurugram")
    q=q.replace("daytime","day").replace("nighttime","night").replace("per order","")
    q=" ".join(q.split())
    q=re.sub(r"\bnight orders per (?:assigned )?user\b","frequency",q)
    if re.search(r"\b(lift|frequency|conversion|habit|experiment|assigned)\b",q):
        raise Clarify("For the whole randomized trial, ask ‘Did free delivery build a habit?’ For conversion and confidence intervals, open Fee experiment.")
    follow=bool(re.search(r"^(and |what about|how about|now |same |why\b|by |break |split |compare |show it|for |explain )",q))
    selections={k:[v] for k,v in filters.items() if v not in ("All","Both")}
    matches={}
    for k in ["city","store_id"]:
        names={str(s).lower():s for s in p[k].unique()}
        found=[names[t] for t in q.split() if t in names]
        if found:
            matches[k]=list(dict.fromkeys(found))
            q=" ".join(t for t in q.split() if t not in names)
    weeks=re.findall(r"\bweek\s*(\d+)\b",q)
    if weeks:
        if any(w not in list("12345678") for w in weeks):
            raise Clarify("Choose launch week 1 through 8.")
        matches["week"]=list(dict.fromkeys(map(int,weeks)))
        q=re.sub(r"\bweek\s*\d+\b"," ",q)
    for k,patterns in [("band",[("Night","night"),("Day","day")]),
                       ("experiment_group",[("free_delivery","free"),("control","control|paid")])]:
        vals=[v for v,s in patterns if re.search(r"\b("+s+r")\b",q)]
        if vals: matches[k]=vals
    metrics=[]
    for m,pat in PATTERNS:
        q,count=re.subn(r"\b(?:"+pat+r")\b"," ",q)
        if count: metrics.append(m)
    why=bool(re.search(r"\b(why|explain|drivers)\b",q))
    if len(metrics)>1:
        raise Clarify("Choose one metric at a time. You can keep the same filters in a follow-up.")
    if re.search(r"\b(first|last|since|from|to)\s+(week|day|night|\d)|\b(first|last)\b",q):
        raise Clarify("Use a specific launch week such as ‘week 2’.")
    if set(q.split())-WORDS:
        raise Clarify("I couldn't verify every part of that request. Try one metric, a city or store, a shift and an optional launch week.")
    if not metrics and not (matches or follow or why or "by " in q):
        raise Clarify("Choose a metric such as orders, AOV or margin.")
    m=metrics[0] if metrics else prev.get("metric")
    if why and m is None and matches: m=CM
    if not m or (why and m not in (CM,TOTAL)):
        raise Clarify("I can explain margin through recorded revenue and costs. For other metrics, ask for a breakdown such as ‘Orders by week’.")
    follow=follow or not metrics
    if follow and prev:
        selections=prev["selection"].copy()
    if "all cities" in q:
        selections.pop("store_id",None)
    if "both groups" in q:
        selections.pop("experiment_group",None)
    dims=[k for k,pat in [("week","weeks?|weekly|trend"),("hour","hours?|hourly"),
          ("city","city|cities"),("store_id","stores?"),("experiment_group","groups?"),
          ("band","shifts?|bands?")] if re.search(r"\b("+pat+r")\b",q)]
    for k in dims:
        if "all "+({"city":"cities","store_id":"stores","week":"weeks","experiment_group":"groups","band":"shifts"}.get(k,"~")) in q or (k=="band" and "both" in q):
            selections.pop(k,None)
    if "city" in matches and "store_id" not in matches: selections.pop("store_id",None)
    selections.update(matches)
    pairs=[k for k,v in matches.items() if len(v)>1]
    dims=[k for k in dims if k not in matches or len(matches[k])>1]
    if len(set(dims+pairs))>1:
        raise Clarify("Compare one dimension at a time, for example ‘AOV by city in week 2’.")
    dim=next(iter(pairs or dims),None)
    if dim is None and follow and prev and not matches:
        dim=prev["dim"]
    if dim is None and matches and follow and prev.get("dim") and prev["dim"] not in matches:
        dim=prev["dim"]
    if dim is None and len(selections.get("band",[]))!=1:
        dim="band"
    # Keep the user's intent, since "worst" changes direction across metrics.
    if re.search(r"\b(lowest|least|fewest|smallest|negative|lower)\b",q):
        intent="lowest"
    elif re.search(r"\b(highest|most|largest|higher)\b",q):
        intent="highest"
    elif "worst" in q.split():
        intent="worst"
    elif "best" in q.split():
        intent="best"
    else:
        intent=prev.get("intent","highest") if follow else "highest"
    low = intent=="lowest" or (intent=="best" and m=="Refund %") or (intent=="worst" and m!="Refund %")
    return dict(metric=m,selection=selections,dim=dim,low=low,intent=intent)

def answer(question,p,users,filters,prev=None):
    if question.lower().strip(" ?.!\n") in ("did free delivery build a habit","did free delivery work",
            "fee experiment","free delivery lift","did free delivery increase orders"):
        return experiment(users)
    ctx=parse(question,p,filters,prev or {})
    m,dim,sel=ctx["metric"],ctx["dim"],ctx["selection"]
    f=p
    for k,vals in sel.items():
        f=f[f[k].isin(vals)]
    if f.empty or any(not set(vals).issubset(set(f[k].unique())) for k,vals in sel.items()):
        raise Clarify("No matching deliveries for part of that selection. Check the city, week, store and shift.")
    scope=" · ".join(LABEL[k]+" "+", ".join(map(str,v)) for k,v in sel.items()) or "All deliveries"
    scope+=f" · {len(f):,} delivered orders"
    rows={}
    for key,g in (f.groupby(dim) if dim else [("Selection",f)]):
        counts=g.customer_id.value_counts()
        metrics={"Orders":len(g),"GMV":g.gmv.sum(),"Net GMV":g.net.sum(),"AOV":g.gmv.mean(),
                 CM:g.cm.mean(),TOTAL:g.cm.sum(),"Repeat %":100*(counts>=2).mean(),
                 "On time %":100*g.ontime.mean(),"Refund %":100*g.refund.sum()/g.gmv.sum(),
                 "Buyers":len(counts)}
        row={m:metrics[m]}
        if m in (CM,TOTAL):
            costs=g[["revenue","rider","pack","store"]]
            parts=costs.mean() if m==CM else costs.sum()
            row.update(dict(zip(["Revenue","Rider","Packaging","Staffing"],parts)))
        if m=="Repeat %":
            row.update({"Repeat buyers":int((counts>=2).sum()),"Distinct buyers":len(counts)})
        elif m=="On time %":
            row["On time"]=int(g.ontime.sum())
        elif m in ("Refund %","Net GMV"):
            row.update({"Gross GMV":g.gmv.sum(),"Refunded":g.refund.sum()})
        elif m=="AOV":
            row["Gross GMV"]=g.gmv.sum()
        if m!="Orders": row["Orders"]=len(g)
        rows[key]=row
    table=pd.DataFrame.from_dict(rows,orient="index").rename_axis(LABEL.get(dim,"Scope"))
    ranked=table.sort_values(m,ascending=ctx["low"],kind="stable")
    name=ranked.index[0]
    top=ranked.iloc[0]
    tag=(LABEL[dim]+" " if dim in ("hour","week") else "")+str(name)
    if len(table)>1:
        direction="lowest" if ctx["low"] else "highest"
        text=f"**{tag}** has the {direction} {m} at **{fmt(m,top[m])}**."
        if (ranked[m]==top[m]).sum()>1: text+=" The top value is tied."
        elif len(table)==2:
            text+=f" {ranked.index[-1]} recorded {fmt(m,ranked[m].iloc[-1])}."
    else:
        text=f"**{m}** · **{fmt(m,top[m])}**"
    formula=FORMULA[m]+"."
    line=dim in ("hour","week")
    graph=(table if line else ranked)[[m]]
    unit=m
    if m in (CM,TOTAL):
        basis=" per order" if m==CM else " in total"
        text+=f" {tag} recorded {fmt(m,top.Revenue)} in revenue, {fmt(m,top.Rider+top.Packaging)} in rider and packaging costs, and {fmt(m,top.Staffing)} in staffing{basis}."
        if len(table)>1:
            other=ranked.iloc[-1]
            parts=["Revenue","Rider","Packaging","Staffing"]
            delta=(top[parts]-other[parts])*[1,-1,-1,-1]
            driver=delta.abs().idxmax()
            text+=f" The largest component of the gap versus {ranked.index[-1]} is {driver.lower()} ({fmt(m,delta[driver])}{basis} impact)."
        else:
            graph=pd.DataFrame({"₹":[top.Revenue,-top.Rider,-top.Packaging,-top.Staffing,top[m]]},
                              index=["Revenue","Rider","Packaging","Staffing","Contribution"])
            unit="₹"+basis
        formula+=" Staffing follows the original store-date allocation. Differences describe the accounts and cannot establish causation."
    if m=="Refund %":
        formula+=" A lower refunded share is better. The worst group has the highest refunded share."
    if dim=="experiment_group":
        formula+=" These are delivered-order summaries. Use Fee experiment for randomized effects including nonbuyers."
    tips=["By week","By store","What about Mumbai?"]
    if m in (CM,TOTAL): tips=["By city","By week","What about Bengaluru?"]
    if dim=="week": tips=["By city","What about week 8?","By store"]
    if dim=="city": tips=["By store","By week","What about Mumbai?"] if m!=CM else ["Why?","By week","What about Mumbai?"]
    if dim=="store_id": tips=["By city","By week","What about Bengaluru?"]
    return dict(context=ctx,scope=scope,text=text,formula=formula,table=ranked if not line else table,
                chart=graph,unit=unit,line=line,suggestions=tips)
