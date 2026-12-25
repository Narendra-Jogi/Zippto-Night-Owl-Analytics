"""Reproduce the fee sensitivity table with python experiment.py --write."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from engine import build, compare

OUTPUT = Path(__file__).with_name("fee_effects.csv")
METRICS = ["Night conversion, %", "Orders / assigned", "Variable CM / assigned",
           "Day orders / assigned", "Late minus early / week", "AOV", "CM / order"]
REPS, SEED = 2000, 20260928

def outcomes(means):
    # Standardize both totals before taking ratios, retaining zero-order users.
    assert means[1] > 0
    return np.r_[means[:5], means[5:]/means[1]]

def estimates(arms, rng=None):
    fits, raw, target = [], [], 0
    for x,y in arms:
        n = len(x)
        w = np.ones(n) if rng is None else np.bincount(rng.integers(n,size=n), minlength=n)
        wx = x.T * w
        xy = wx @ y
        fits.append(np.linalg.solve(wx @ x, xy))
        target = target + wx[0] @ x
        raw.append(outcomes(xy[0]/n))
    # Each replicate uses its own pooled baseline distribution.
    target /= target[0]
    adj = [outcomes(target @ b) for b in fits]
    return np.array([raw[1]-raw[0],adj[1]-adj[0]])

def analyse(users):
    assert users.customer_id.is_unique and len(users)==42000
    u = users.sort_values("customer_id").reset_index(drop=True)
    x = pd.get_dummies(u[["one","age","prior","city"]],columns=["city"],drop_first=True).to_numpy(float)
    x[:,1:] -= x[:,1:].mean(axis=0)
    y = u[["converted","n","v","day","fade","basket","m"]].to_numpy(float)
    free = u.experiment_group.eq("free_delivery").to_numpy()
    arms = [(x[k], y[k]) for k in (~free,free)]
    raw,adjusted = estimates(arms)
    np.testing.assert_allclose(raw, compare(u).loc[METRICS,"Difference"],atol=1e-8)
    # Cross-check separate fits with one fully interacted least-squares regression.
    design = np.c_[x, x*free[:,None]]
    coef = np.linalg.lstsq(design,y,rcond=None)[0]
    np.testing.assert_allclose(adjusted,outcomes(coef[0]+coef[x.shape[1]])-outcomes(coef[0]),atol=1e-8)
    rng = np.random.default_rng(SEED)
    boot = np.stack([estimates(arms,rng) for _ in range(REPS)])
    lo,hi = np.quantile(boot,[.025,.975],axis=0)
    return pd.DataFrame({"Metric":METRICS,"Raw":raw,"Raw low":lo[0],"Raw high":hi[0],
                         "Adjusted":adjusted,"Low":lo[1],"High":hi[1]})

if __name__ == "__main__":
    result = analyse(build()[1])
    print("TABLE_BEGIN")
    print(result.to_csv(index=False,float_format="%.8f").strip())
    print("TABLE_END",flush=True)
    if "--write" in sys.argv:
        result.to_csv(OUTPUT,index=False,float_format="%.8f")
    else:
        pd.testing.assert_frame_equal(result,pd.read_csv(OUTPUT),atol=1e-6,rtol=0)
