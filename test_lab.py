from engine import build
from decision_lab import baseline, simulate, threshold, PRESETS
import numpy as np

p=build()[0]
n=p[p.band=="Night"]
base=baseline(n)
ids=set(base.store_id)
current=simulate(base,ids,*PRESETS["Current operations"])
np.testing.assert_allclose(current.actual,current["Projected CM"],atol=1e-6)
assert current["Projected orders"].sum()==29343
assert np.isclose(current.actual.sum(),-631513.4296,atol=.01,rtol=0)
assert (current["Projected CM"]>0).sum()==1
assert np.isclose(simulate(base,ids,25,58,7,2300,100)["Projected CM"].sum(),-237663.4296,atol=.01,rtol=0)
for name,params in PRESETS.items():
    d=simulate(base,ids,*params)
    goal=threshold(d)
    unit=(d["Unit before staffing"]*d.orders).sum()/d.orders.sum()
    assert (goal-1)*unit < d["Fixed cost"].sum() <= goal*unit
    print(name,d["Projected CM"].sum(),goal)
assert simulate(base,[],*PRESETS["Current operations"])["Projected CM"].sum()==-2060800
closed=simulate(base,[],*PRESETS["Current operations"],100)
assert threshold(closed) is None and closed["Projected CM"].sum()==0
assert closed["CM per order"].isna().all()
one=simulate(base,["SBEN01"],*PRESETS["Current operations"],100)
assert round(one["Projected CM"].sum(),2)==636.62
assert one["Projected orders"].sum()==2588
assert np.isclose(simulate(base,["SBEN01"],*PRESETS["Current operations"],50)["Projected CM"].sum(),636.62-15*64400,atol=.01,rtol=0)
print("All scenario reconciliations passed")
