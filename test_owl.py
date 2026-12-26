from engine import build
from owl import answer,Clarify
import numpy as np

p,u,*_ = build()
def ask(q,ctx=None,**kw):
    return answer(q,p,u,{"band":"Night",**kw},ctx)

rank=ask("Which city has the lowest margin?")
assert rank["table"].index[0]=="Hyderabad"
assert "Staffing".lower() in rank["text"]
assert "Hyderabad" in ask("Why?",rank["context"])["text"]
pair=ask("Why is Hyderabad losing more money than Bengaluru?")
assert len(pair["table"])==2 and "staffing" in pair["text"]
assert ask("Orders in Bangalore")["table"].iloc[0,0]==10070
assert ask("How many night orders?")["table"].iloc[0,0]==29343
assert np.isclose(ask("Repeat rate")["table"].iloc[0,0],100*7687/8968)
assert np.isclose(ask("Refund rate")["table"].iloc[0,0],2.7188,atol=.0001)
assert ask("Orders by week")["table"].Orders.tolist()==[3946,3766,3791,3560,3538,3637,3567,3538]
assert ask("Free vs paid orders")["table"].Orders.to_dict()=={"control":13589,"free_delivery":15754}
assert ask("Day vs night orders")["table"].Orders.to_dict()=={"Night":29343,"Day":144383}
assert ask("Orders in week 1")["table"].Orders.sum()==3946
assert ask("Orders by store")["table"].Orders.sum()==29343
assert ask("Orders by hour")["table"].Orders.sum()==29343
assert "14.85%" in ask("Did free delivery build a habit?")["text"]
assert round(ask("Total contribution")["table"].iloc[0,0],2)==-631513.43
assert round(ask("Margin for SBEN01")["table"].iloc[0,0],2)==.25
first=ask("AOV in Mumbai")
second=ask("What about Bengaluru?",first["context"])
assert round(second["table"].iloc[0,0],2)==477.32
assert ask("By week",second["context"])["table"].Orders.sum()==10070
assert ask("How many orders were placed in Mumbai?")["table"].Orders.sum()==8973
assert ask("Repeat rate")["table"]["Repeat buyers"].iloc[0]==7687
assert ask("Which store has the highest total contribution?")["table"].index[0]=="SBEN01"
assert ask("Which city has the most negative contribution margin per order?")["table"].index[0]=="Hyderabad"
assert round(ask("Net GMV by city",band="Both")["table"].loc["Bengaluru","Net GMV"],2)==32123771.74
assert ask("Orders week 1 vs week 8")["table"].Orders.sum()==3946+3538
for q in ["Orders week 1 to week 8","GMV in Delhi","orders in week 99","Forecast orders","orders and GMV",
          "What if delivery costs ₹20?","show passwords","orders in London","orders in week 0"]:
    try: ask(q)
    except Clarify: continue
    raise AssertionError(q)
print("Ask Owl metrics, comparisons, trial, context and unsupported requests passed")

# 10 business measures x 4 ways to ask. Calculate expected answers from totals.
night=p[p.band=="Night"]
checks={
    "refund rate":lambda g:100*g.refund.sum()/g.gmv.sum(),
    "orders":lambda g:len(g),
    "margin":lambda g:g.cm.sum()/len(g),
    "total contribution":lambda g:g.cm.sum(),
    "GMV":lambda g:g.gmv.sum(),
    "net GMV":lambda g:g.gmv.sum()-g.refund.sum(),
    "AOV":lambda g:g.gmv.sum()/len(g),
    "on time rate":lambda g:100*g.ontime.sum()/len(g),
    "repeat rate":lambda g:100*g.customer_id[g.customer_id.duplicated()].nunique()/g.customer_id.nunique(),
    "buyers":lambda g:g.customer_id.nunique()
}
count=0
for metric,calculate in checks.items():
    values={city:calculate(g) for city,g in night.groupby("city")}
    for word in ["best","worst","highest","lowest"]:
        high=word in ("best","highest")
        if metric=="refund rate" and word in ("best","worst"):
            high=word=="worst"
        question=f"Which city had the {word} {metric}?"
        result=ask(question)
        expected=sorted(values,key=values.get,reverse=high)
        assert result["table"].index.tolist()==expected,question
        assert expected[0] in result["text"]
        np.testing.assert_allclose(result["table"].iloc[:,0],[values[k] for k in expected])
        print(question,expected[0],round(values[expected[0]],4))
        count+=1
assert count==40
ctx=ask("Which city has the worst margin?")["context"]
assert ask("What about refund rate?",ctx)["table"]["Refund %"].is_monotonic_decreasing
print("40 ranking questions passed plus cross-metric follow-up")
