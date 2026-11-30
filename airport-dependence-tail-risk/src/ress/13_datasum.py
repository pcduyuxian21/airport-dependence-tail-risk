"""Data and network summary for the data section; weather share of cancellations on US tail days."""
import os
import io
import glob
import pickle
import zipfile
import numpy as np
import pandas as pd
from common import PROC, DATA, RES

OUT = os.path.join(RES, "plotdata")


def net_stats(name):
    with open(os.path.join(PROC, name), "rb") as fh:
        n = pickle.load(fh)
    legs = n["legs"]
    pairs = {tuple(sorted((a, b))) for a in n["subs"] for b in n["subs"][a]}
    return dict(legs=len(legs), paths=len(n["p_od"]), nodes=len(n["nodes"]), sub_pairs=len(pairs),
                demand=float(legs.q.sum()), hubs=" ".join(n["hubs"]))


def state_stats(F):
    return dict(airports=F.shape[1], deg_rate=float((F > 0).values.mean()), sev_rate=float((F >= 0.5).values.mean()),
                days_sev=int((F >= 0.5).any(axis=1).sum()), mean_deg_per_day=float((F > 0).sum(1).mean()),
                max_deg_per_day=int((F > 0).sum(1).max()))


def us_counts(year, keep):
    n_all, n_keep = 0, 0
    for z in sorted(glob.glob(os.path.join(DATA, "external", "bts", f"bts_on_time_{year}_*.zip"))):
        with zipfile.ZipFile(z) as zz:
            name = [x for x in zz.namelist() if x.endswith(".csv")][0]
            d = pd.read_csv(zz.open(name), usecols=["Origin", "Dest", "Cancelled"])
        d = d[d.Cancelled == 0]
        n_all += 2 * len(d)
        n_keep += int(d.Origin.isin(keep).sum() + d.Dest.isin(keep).sum())
    return n_all // 2, n_keep / n_all


if __name__ == "__main__":
    rows = []
    for year in (2025, 2024):
        suf = "" if year == 2025 else f"_{year}"
        F = pd.read_parquet(os.path.join(PROC, f"states{suf}.parquet"))
        P = pd.read_parquet(os.path.join(PROC, f"movements{suf}.parquet"))
        nflt = pd.read_parquet(os.path.join(PROC, f"flights_all{suf}.parquet"), columns=["flt"]).shape[0]
        r = dict(region="cn", year=year, records=nflt, cover=float(P[F.columns].sum().sum() / P.sum().sum()), **state_stats(F))
        rows.append(r)
    for year in (2025, 2024):
        F = pd.read_parquet(os.path.join(PROC, f"us_states_{year}.parquet"))
        nflt, cov = us_counts(year, set(F.columns))
        rows.append(dict(region="us", year=year, records=nflt, cover=cov, **state_stats(F)))
    D = pd.DataFrame(rows)
    D.to_csv(os.path.join(OUT, "datasum.csv"), index=False)
    print(D.to_string())
    N = pd.DataFrame([dict(region="cn", **net_stats("network.pkl")), dict(region="us", **net_stats("network_us.pkl"))])
    N.to_csv(os.path.join(OUT, "netsum.csv"), index=False)
    print(N.drop(columns="hubs").to_string())
    out = []
    for year in (2025, 2024):
        C = pd.read_parquet(os.path.join(PROC, f"us_cancel_{year}.parquet"))
        day = C.groupby(level=0).sum()
        L = np.load(os.path.join(RES, "core", f"core_us_full_{year}.npz"), allow_pickle=True)
        s = pd.Series(L["L"], index=pd.to_datetime(L["days"]))
        day.index = pd.to_datetime(day.index)
        day = day.reindex(s.index).fillna(0)
        tail = s >= s.quantile(0.95)
        for lab, m in (("tail", tail), ("other", ~tail)):
            tot = day[m].sum()
            out.append(dict(year=year, days=lab, weather=tot.get("B", 0) / tot.sum(), nas=tot.get("C", 0) / tot.sum(),
                            carrier=tot.get("A", 0) / tot.sum(), cancels_per_day=tot.sum() / m.sum()))
    W = pd.DataFrame(out)
    W.to_csv(os.path.join(OUT, "us_cancel_cause.csv"), index=False)
    print(W.round(3).to_string())
