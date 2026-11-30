"""Summaries for figures and tables. Reads finished result files only; no network optimisation."""
import os
import numpy as np
import pandas as pd
from scipy import stats
from common import RES, PROC, load_states
from risk import cvar
from depmodel import dist_matrix, bvn_upper

OUT = os.path.join(RES, "plotdata")
os.makedirs(OUT, exist_ok=True)
CASES = [("cn", 2025, "full"), ("cn", 2024, "2024"), ("us", 2025, "us_full_2025"), ("us", 2024, "us_full_2024")]
ALPHAS = np.round(np.arange(0.50, 0.996, 0.01), 2)


def dist_for(region, cols):
    if region == "cn":
        return dist_matrix(cols)
    from importlib import import_module
    return import_module("07_depmodels").us_dist(cols)


def states(region, year):
    if region == "cn":
        return load_states(year)
    return pd.read_parquet(os.path.join(PROC, f"us_states_{year}.parquet"))


def pair_rho_fast(F):
    X = F.values > 0
    p = X.mean(0).clip(1e-3, 1 - 1e-3)
    z = stats.norm.isf(p)
    n = X.shape[1]
    a, b = np.triu_indices(n, 1)
    cnt = X.sum(0)
    ok = (cnt[a] >= 5) & (cnt[b] >= 5)
    a, b = a[ok], b[ok]
    pab = (X[:, a] & X[:, b]).mean(0)
    lo, hi = np.full(len(a), -0.9), np.full(len(a), 0.99)
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        up = bvn_upper(z[a], z[b], mid) < pab
        lo = np.where(up, mid, lo)
        hi = np.where(up, hi, mid)
    return a, b, 0.5 * (lo + hi)


def tail_curves():
    rows = []
    for region, year, tag in CASES:
        f = os.path.join(RES, "core", f"core_{tag}.npz")
        if not os.path.exists(f):
            continue
        z = np.load(f, allow_pickle=True)
        L, Lsh, S, Ash = z["L"], z["Lsh"], z["S"], z["Ash"]
        A = S.sum(1)
        for al in ALPHAS:
            cs_all = np.array([cvar(x, al) for x in Lsh])
            co, cs = cvar(L, al), cs_all.mean()
            ao, ash = cvar(A, al), np.mean([cvar(x, al) for x in Ash])
            q = np.quantile(cs_all, [0.025, 0.975])
            rows.append(dict(region=region, year=year, alpha=al, obs=co, shf=cs, ratio=co / cs,
                             lo=co / q[1], hi=co / q[0], d_total=co - cs, d_agg=ao - ash))
        rows.append(dict(region=region, year=year, alpha=-1, obs=L.mean(), shf=Lsh.mean(), ratio=L.mean() / Lsh.mean(),
                         d_total=L.mean() - Lsh.mean(), d_agg=A.mean() - Ash.mean()))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "tail_curves.csv"), index=False)


def rho_curves():
    rows, fits = [], []
    edges = np.array([0, 100, 200, 300, 450, 600, 800, 1000, 1300, 1600, 2000, 2500, 3000, 4000, 5000])
    for region, year, _ in CASES:
        F = states(region, year)
        cols = list(F.columns)
        D = dist_for(region, cols)
        X = (F.values > 0).astype(float)
        Xs = (F.values >= 0.5).astype(float)
        mon = pd.DatetimeIndex(F.index).month
        a, b = np.triu_indices(len(cols), 1)
        d = D[a, b]
        k = np.digitize(d, edges) - 1
        for lab, M in (("any", X), ("severe", Xs)):
            J = M.T @ M
            E = np.zeros_like(J)
            for mm in np.unique(mon):
                sel = mon == mm
                c = M[sel].sum(0)
                E += np.outer(c, c) / sel.sum()
            ja, ea = J[a, b], E[a, b]
            for i in range(len(edges) - 1):
                m = k == i
                if m.sum() >= 10 and ea[m].sum() > 0:
                    rows.append(dict(region=region, year=year, kind=lab, d=np.median(d[m]),
                                     lift=ja[m].sum() / ea[m].sum(), n=int(m.sum())))
        fp = os.path.join(RES, "depmodels", f"fit_{region}_{year}.csv")
        if os.path.exists(fp):
            par = pd.read_csv(fp, index_col=0).iloc[:, 0]
            fits.append(dict(region=region, year=year, **par.to_dict()))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "rho_bins.csv"), index=False)
    pd.DataFrame(fits).to_csv(os.path.join(OUT, "rho_fits.csv"), index=False)


def pair_curves():
    rows, tops = [], []
    grid = np.unique(np.r_[np.round(np.geomspace(20, 5000, 90)), 100, 150, 300, 1000])
    for region, year, _ in CASES:
        f = os.path.join(RES, "pairs", f"pairs_{region}_{year}.csv")
        if not os.path.exists(f):
            continue
        P = pd.read_csv(f)
        cols = sorted(set(P.a) | set(P.b))
        D = pd.DataFrame(dist_for(region, cols), index=cols, columns=cols)
        P["d"] = D.values[D.index.get_indexer(P.a), D.columns.get_indexer(P.b)]
        tot = P.delta.sum()
        for g in grid:
            m = P.d <= g
            rows.append(dict(region=region, year=year, d=g, share=P.delta[m].sum() / tot, pair_frac=m.mean()))
        t = P.sort_values("delta", ascending=False).head(8).copy()
        t["share"] = t.delta / tot
        t["region"], t["year"] = region, year
        tops.append(t[["region", "year", "a", "b", "d", "delta", "share"]])
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "pair_cum.csv"), index=False)
    pd.concat(tops).to_csv(os.path.join(OUT, "pair_top.csv"), index=False)


def exceedance():
    rows = []
    grid = np.round(np.arange(0.005, 0.1301, 0.005), 3)
    for region, year, tag in CASES:
        f = os.path.join(RES, "depmodels", f"sims_{region}_{year}.npz")
        c = os.path.join(RES, "core", f"core_{tag}.npz")
        if not (os.path.exists(f) and os.path.exists(c)):
            continue
        S = np.load(f)
        L = np.load(c, allow_pickle=True)["L"]
        for x in grid:
            rows.append(dict(region=region, year=year, model="OBS", x=x, rate=(L > x).sum(), lo=np.nan, hi=np.nan))
            for m in S.files:
                e = (S[m] > x).sum(1)
                rows.append(dict(region=region, year=year, model=m, x=x, rate=e.mean(),
                                 lo=np.quantile(e, 0.1), hi=np.quantile(e, 0.9)))
        d = pd.read_csv(os.path.join(RES, "depmodels", f"depmodels_{region}_{year}.csv"))
        summ = [dict(region=region, year=year, model="OBS", mean=L.mean(), cvar90=cvar(L, .9), cvar95=cvar(L, .95),
                     cvar99=cvar(L, .99), amax=L.max())]
        for m, g in d.groupby("model", sort=False):
            r = dict(region=region, year=year, model=m, mean=g["mean"].mean(), amax=g.amax.median())
            for col, al in [("cvar90", 0.9), ("cvar95", 0.95), ("cvar99", 0.99)]:
                r[col] = g[col].mean()
                r["p_" + col] = (g[col] >= cvar(L, al)).mean()
            r["near"] = g.near.mean()
            r["p_amax"] = (g.amax >= L.max()).mean()
            summ.append(r)
        pd.DataFrame(summ).to_csv(os.path.join(OUT, f"depsum_{region}_{year}.csv"), index=False)
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "exceedance.csv"), index=False)


if __name__ == "__main__":
    tail_curves()
    pair_curves()
    exceedance()
    rho_curves()
    print("done")
