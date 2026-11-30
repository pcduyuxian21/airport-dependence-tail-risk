"""Model-based tail importance: TI estimated on synthetic years drawn from a spatial t copula
fitted to one training year (airport-month marginals pooled over a +-1 month window)."""
import os
import sys
import numpy as np
import pandas as pd
from common import RES, load_states
from risk import eval_matrix
from depmodel import NEAR_KM, dist_matrix, fit_ordinal, sample, build_C, select_nu, cn_groups

OUT = os.path.join(RES, "modelti")
os.makedirs(OUT, exist_ok=True)
ALPHA = 0.90
K_AS = 16
WINDOW = int(os.environ.get("WINDOW", 1))


def tail_importance(Gs, alpha):
    G = pd.concat(Gs, ignore_index=True)
    L = eval_matrix(G)
    thr = np.quantile(L, alpha)
    tl = np.nonzero(L >= thr)[0]
    Lt, Pt = eval_matrix(G.iloc[tl], grad_k=K_AS)
    Pt = Pt * (Lt / np.maximum(Pt.sum(1), 1e-12))[:, None]
    return Pt.mean(0), L


if __name__ == "__main__":
    smoke = "--smoke" in sys.argv
    year = int(os.environ.get("YEAR", 2024))
    region = os.environ.get("REGION", "cn")
    ny = 3 if smoke else int(os.environ.get("NYEARS", 30))
    F = load_states(year)
    cols = list(F.columns)
    n = len(cols)
    if region == "cn":
        D, groups = dist_matrix(cols), cn_groups(cols)
    else:
        from us_02_network import us_groups
        from importlib import import_module
        D, groups = import_module("07_depmodels").us_dist(cols), us_groups(cols)
    par, _ = fit_ordinal(F, D)
    near = (D < NEAR_KM) & ~np.eye(n, dtype=bool)
    rng = np.random.default_rng(year)
    C = build_C(n, D, par)
    nu, gaps = select_nu(F, C, near, rng, WINDOW, 8, groups)
    print(year, "fit", par.round(3), "nu", nu, "gaps", {str(k): round(v, 3) for k, v in gaps.items()}, flush=True)
    out = pd.DataFrame(index=cols)
    for name, CC, nn in (("TI-ST", C, nu), ("TI-INDM", np.eye(n), None)):
        ti, L = tail_importance(sample(F, CC, ny, rng, nn, WINDOW, groups), ALPHA)
        out[name] = ti
        print(name, "mean", L.mean().round(5), "top", list(out[name].sort_values(ascending=False).index[:8]), flush=True)
    out.to_csv(os.path.join(OUT, f"scores_{region}_{year}{'_smoke' if smoke else ''}.csv"))
