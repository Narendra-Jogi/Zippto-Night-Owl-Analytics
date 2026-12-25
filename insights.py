"""Night Owl follow-up analyses. Inputs are the validated launch-period frames."""
import numpy as np
import pandas as pd

LABELS = ["No night order", "One order", "Repeat in one week", "2–3 active weeks", "4+ active weeks"]

def activity(users):
    return users[[f"w{i}" for i in range(1,9)]].to_numpy() > 0

def retention(users):
    """Exact-week retention. Age 0 is the first week with a night order."""
    active = activity(users)
    active = active[active.any(axis=1)]
    first = active.argmax(axis=1)
    rows = []
    for start in sorted(set(first)):
        group = active[first == start, start:]
        for age, count in enumerate(group.sum(axis=0)):
            rows.append((start+1, age, len(group), count, 100*count/len(group)))
    return pd.DataFrame(rows, columns=["First week","Weeks later","Cohort size","Active buyers","Retention %"])

def segments(users):
    weeks = activity(users).sum(axis=1)
    code = np.select([users.n.eq(0),users.n.eq(1),weeks==1,weeks<4],[0,1,2,3],default=4)
    g = users.groupby(code).agg(Buyers=("n","size"),Orders=("n","sum"),GMV=("basket","sum"),
                               Contribution=("m","sum")).reindex(range(5),fill_value=0)
    g.index = pd.Index(LABELS,name="Segment")
    g["Users %"] = 100*g.Buyers/len(users)
    g["Orders %"] = 100*g.Orders/max(1,g.Orders.sum())
    g["AOV"] = g.GMV/g.Orders.replace(0,np.nan)
    g["CM per order"] = g.Contribution/g.Orders.replace(0,np.nan)
    return g.rename(columns={"Buyers":"Users"}).reset_index()

def ranking(nights, by="Contribution"):
    g = nights.groupby(["city","store_id"],as_index=False).agg(
        Orders=("cm","size"),GMV=("gmv","sum"),Staffing=("store","sum"),
        Contribution=("cm","sum"),Before=("variable","sum"))
    g["CM per order"] = g.Contribution/g.Orders
    g["Orders per shift"] = g.Orders/56
    g["Break-even per shift"] = g.Staffing*g.Orders/(56*g.Before.where(g.Before>0))
    g = g.sort_values([by,"store_id"],ascending=[False,True]).reset_index(drop=True)
    g.insert(0,"Rank",g[by].rank(method="min",ascending=False).astype(int))
    return g.rename(columns={"store_id":"Store","city":"City","Before":"Before staffing"})
