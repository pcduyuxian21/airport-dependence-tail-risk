"""Summary of dependence models against the observed year: CVaR, recovered share of the increment,
share of synthetic years reaching the observed value, frequency of extreme days, and the nearby severe rate."""
import os
import numpy as np
import pandas as pd
from importlib import import_module
from common import RES
from risk import cvar
from depmodel import NEAR_KM, near_severe_rate, tail_stats

pdm = import_module("12_plotdata")
OUT = os.path.join(RES, "plotdata")

if __name__ == "__main__":
    rows = []
    for region, year, tag in pdm.CASES:
        f = os.path.join(RES, "depmodels", f"sims_{region}_{year}.npz")
        c = os.path.join(RES, "core", f"core_{tag}.npz")
        if not (os.path.exists(f) and os.path.exists(c)):
            continue
        L = np.load(c, allow_pickle=True)["L"]
        F = pdm.states(region, year)
        D = pdm.dist_for(region, list(F.columns))
        near = np.triu((D <= NEAR_KM) & (D > 0), 1)
        obs = tail_stats([F], near)
        S = np.load(f)
        d = pd.read_csv(os.path.join(RES, "depmodels", f"depmodels_{region}_{year}.csv"))
        x6 = np.sort(L)[-2]
        base = dict(region=region, year=year)
        rows.append(dict(base, model="OBS", cvar95=cvar(L, .95), cvar99=cvar(L, .99), amax=L.max(),
                         cnt99=obs[1], near=obs[2], x2=x6, days_x2=2.0))
        ind = d[d.model == "IND"].cvar95.mean()
        for m, g in d.groupby("model", sort=False):
            r = dict(base, model=m, cvar95=g.cvar95.mean(), cvar99=g.cvar99.mean(), amax=g.amax.median(),
                     cnt99=g.cnt99.mean(), near=g.near.mean(), x2=x6)
            r["recover"] = (r["cvar95"] - ind) / (cvar(L, .95) - ind)
            r["p95"] = (g.cvar95 >= cvar(L, .95)).mean()
            r["p99"] = (g.cvar99 >= cvar(L, .99)).mean()
            r["pmax"] = (S[m].max(1) >= L.max()).mean()
            r["days_x2"] = (S[m] >= x6).sum(1).mean()
            rows.append(r)
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUT, "model_table.csv"), index=False)
    pd.set_option("display.width", 200)
    print(out.round(4).to_string())
