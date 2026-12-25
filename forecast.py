"""Four-week night demand under unchanged fees and store coverage."""
import numpy as np
import pandas as pd
from scipy.stats import t

MODELS = ("Last week", "2-week mean", "4-week mean", "Weekday mean", "Exponential smoothing")
ALL = "All cities"

def weights(model, n):
    # Apply each weight to the corresponding Monday, Tuesday, etc.
    if model == MODELS[-1]:
        w = .5 ** np.arange(n,0,-1,dtype=float)
        w[0] *= 2  # initialize the level with the first observation
        return w
    k = dict(zip(MODELS[:4], (1,2,4,n)))[model]
    return np.r_[np.zeros(n-k), np.ones(k)/k]

def bounds(weekly, w, steps, point):
    # For a fixed model and iid normal weekly noise, remove the level and
    # the weight direction so the variance estimate is independent of w @ y.
    x = np.column_stack([np.ones(len(w)),w])
    coef,_,rank,_ = np.linalg.lstsq(x,weekly,rcond=None)
    df = len(w)-rank
    sigma = np.linalg.norm(weekly-x@coef)/np.sqrt(df)
    width = t.ppf(.90,df)*sigma*np.sqrt(steps+steps**2*(w@w))
    return max(0,int(np.floor(point-width))),int(np.ceil(point+width))

def project(nights):
    dates = pd.date_range("2026-09-28",periods=56)
    daily = nights.groupby(["date","city"]).size().unstack(fill_value=0).reindex(dates,fill_value=0)
    assert daily.to_numpy().sum()==len(nights) and len(daily.columns)==4
    cities = list(daily.columns)
    daily[ALL] = daily.sum(axis=1)
    cube = daily.to_numpy().reshape(8,7,-1)
    actual = cube.sum(axis=1)
    history = pd.DataFrame(actual,index=dates[::7],columns=daily.columns)
    rows = []
    for model in MODELS:
        for cut in range(4,8):
            # No holdout data enters the fit. Forecast all remaining weeks at once.
            pred = weights(model,cut) @ actual[:cut]
            for target in range(cut,8):
                for j,city in enumerate(daily.columns):
                    rows.append([model,city,cut,target+1,target+1-cut,actual[target,j],pred[j]])
    tests = pd.DataFrame(rows,columns=["Model","City","Through week","Target week","Horizon","Observed","Predicted"])
    tests["Absolute error"] = (tests.Predicted-tests.Observed).abs()
    scores = tests.groupby(["City","Model"],sort=False).agg(
        MAE=("Absolute error","mean"),RMSE=("Absolute error",lambda e: np.sqrt(np.mean(e**2))),
        WAPE=("Absolute error","sum"),volume=("Observed","sum")).reset_index()
    scores["WAPE %"] = 100*scores.pop("WAPE")/scores.pop("volume")
    net = scores[scores.City==ALL]
    winner = net.loc[net.MAE.idxmin(),"Model"]
    w = weights(winner,8)
    pattern = np.tensordot(w,cube[:,:,:-1],axes=1)
    # Allocate integer orders across city-weekdays using largest remainders.
    counts = np.floor(pattern).astype(int)
    extra = int(round(pattern.sum())-counts.sum())
    ix = np.argsort(-(pattern-counts).ravel(),kind="stable")[:extra]
    counts.flat[ix] += 1
    future = pd.DataFrame(np.tile(counts,(4,1)),columns=cities,
                          index=pd.date_range(dates[-1]+pd.offsets.Day(1),periods=28))
    future[ALL] = future.sum(axis=1)
    future.index.name = "Date"
    rows = []
    for j,city in enumerate(daily.columns):
        point = int(future[city].iloc[:7].sum())
        for steps in (1,4):
            lo,hi = bounds(actual[:,j],w,steps,point*steps)
            rows.append([city,steps,point*steps,lo,hi])
    plan = pd.DataFrame(rows,columns=["City","Weeks","Orders","Low 80%","High 80%"])
    return winner,history,future,plan,scores,tests

if __name__ == "__main__":
    from engine import build
    post = build()[0]
    n = post[post.band=="Night"]
    winner,h,f,p,s,b = project(n)
    assert h[ALL].tolist()==[3946,3766,3791,3560,3538,3637,3567,3538]
    assert len(b)==250 and (b["Target week"]>b["Through week"]).all()
    assert f.index[0]==pd.Timestamp("2026-11-23") and f.index[-1]==pd.Timestamp("2026-12-20")
    assert (f[ALL]==f.drop(columns=ALL).sum(axis=1)).all()
    assert (p["Low 80%"]<=p.Orders).all() and (p["High 80%"]>=p.Orders).all()
    assert p[p.Weeks==4].set_index("City").Orders.to_dict()==f.sum().to_dict()
    for m in MODELS:
        assert np.isclose(weights(m,8).sum(),1)
    base = b[(b.City==ALL)&(b.Model=="Last week")&(b.Horizon==1)]
    assert base["Absolute error"].mean()==55
    assert winner=="Last week" and f[ALL].sum()==14152
    assert p[(p.City==ALL)&(p.Weeks==4)].iloc[0,3:].tolist()==[13170,15134]
    assert np.isclose(s[(s.City==ALL)&(s.Model==winner)].MAE.iloc[0],45.4)
    assert np.array_equal(f.iloc[:7].to_numpy(), n.groupby(["date","city"]).size().unstack().tail(7).assign(**{ALL:lambda z:z.sum(axis=1)}).to_numpy())
    print(winner,p.to_string(index=False),s[s.City==ALL].to_string(index=False),f.head(7).to_string(),sep="\n")
    print(b[(b.City==ALL)&(b.Model==winner)].to_string(index=False))
