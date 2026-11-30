"""Hardening experiment with two-fold blocked cross-validation (alternating fortnights)."""
import os
import sys
import numpy as np
import pandas as pd
from common import RES, OLD, load_states
from risk import eval_matrix, cvar
import pickle
from common import PROC
from importance import mlfb_aie, fv_independent, cim

CORE = os.path.join(RES, "core")
OUT = os.path.join(RES, "harden")
os.makedirs(OUT, exist_ok=True)
ETA = 0.5
ALPHA = 0.90
KS = [1, 3, 5, 10, 15, 20]
K_AS = 8
R_IND = 5



class Evaluator:
    def __init__(self, F, Lbase):
        self.F, self.Lbase, self.cache = F, Lbase, {}

    def losses(self, days, hsets):
        """days: array of day positions; hsets: list of frozensets (one per query)."""
        need, seen = [], set()
        for d in days:
            for h in hsets:
                key = (d, frozenset(a for a in h if self.F.iat[d, self.F.columns.get_loc(a)] > 0))
                if key[1] and key not in self.cache and key not in seen:
                    need.append(key)
                    seen.add(key)
        if need:
            rows = []
            for d, h in need:
                r = self.F.iloc[d].copy()
                for a in h:
                    r[a] *= (1 - ETA)
                rows.append(r.values)
            G = pd.DataFrame(np.array(rows), columns=self.F.columns)
            for key, v in zip(need, eval_matrix(G)):
                self.cache[key] = v
        out = np.zeros((len(hsets), len(days)))
        for i, h in enumerate(hsets):
            for j, d in enumerate(days):
                key = (d, frozenset(a for a in h if self.F.iat[d, self.F.columns.get_loc(a)] > 0))
                out[i, j] = self.cache[key] if key[1] else self.Lbase[d]
        return out


def tail_share(PHI, L, days, alpha):
    thr = np.quantile(L[days], alpha)
    sel = days[L[days] >= thr]
    return PHI[sel].mean(0)


def ind_tail_share(F, days, alpha, rng):
    out = []
    sub = F.iloc[days]
    for _ in range(R_IND):
        G = sub.copy()
        for _, idx in sub.groupby(sub.index.month).indices.items():
            for j in range(G.shape[1]):
                G.iloc[idx, j] = sub.iloc[idx, j].values[rng.permutation(len(idx))]
        Lg = eval_matrix(G)
        thr = np.quantile(Lg, alpha)
        tl = np.nonzero(Lg >= thr)[0]
        Lt, Pt = eval_matrix(G.iloc[tl], grad_k=K_AS)
        Pt = Pt * (Lt / np.maximum(Pt.sum(1), 1e-12))[:, None]
        out.append(Pt.mean(0))
    return np.mean(out, axis=0)


def greedy(ev, days, cand, kmax, alpha):
    chosen, path = [], []
    for _ in range(kmax):
        rest = [c for c in cand if c not in chosen]
        Lm = ev.losses(days, [frozenset(chosen + [c]) for c in rest])
        vals = [cvar(x, alpha) for x in Lm]
        best = rest[int(np.argmin(vals))]
        chosen.append(best)
        path.append(min(vals))
    return chosen


def method_scores(F, L, PHI, S, TI0, days, cols, rng, extras):
    sc = dict(extras)
    sc["FV"] = fv_independent(F, days, rng)
    sc["RBIM"] = S[days].mean(0)
    sc["CIM"] = cim(F, L, days, ALPHA, rng)
    sc["TI-IND"] = TI0.mean(0) if TI0 is not None else ind_tail_share(F, days, ALPHA, rng)
    sc["EAS"] = PHI[days].mean(0)
    sc["TI"] = tail_share(PHI, L, days, ALPHA)
    return sc


def load_core(tag, year):
    z = np.load(os.path.join(CORE, f"core_{tag}.npz"), allow_pickle=True)
    F = load_states(year).loc[pd.to_datetime(z["days"])]
    L, PHI = z["L"], z["PHI"]
    PHI = PHI * (L / np.maximum(PHI.sum(1), 1e-12))[:, None]
    return F, L, PHI, z["S"], z["TI0"]


def evaluate(ev, L, te, rankings, label, rec):
    b90, b95, bm = cvar(L[te], ALPHA), cvar(L[te], 0.95), L[te].mean()
    for m, r in rankings.items():
        Lm = ev.losses(te, [frozenset(r[:k]) for k in KS])
        for k, x in zip(KS, Lm):
            rec.append(dict(split=label, method=m, k=k, red=1 - cvar(x, ALPHA) / b90,
                            red95=1 - cvar(x, 0.95) / b95, red_mean=1 - x.mean() / bm, top=" ".join(r[:k])))


if __name__ == "__main__":
    smoke = "--smoke" in sys.argv
    if smoke:
        KS[:] = [1, 3, 5]
    F5, L5, PHI5, S5, TI5 = load_core("full", 2025)
    F4, L4, PHI4, S4, TI4 = load_core("2024", 2024)
    cols = list(F5.columns)
    assert cols == list(F4.columns)
    rk = pd.read_csv(os.path.join(OLD, "results_real", "rankings_real_unified.csv")).set_index("airport")
    extras = {"MLFB-AIE": mlfb_aie(pickle.load(open(os.path.join(PROC, "network.pkl"), "rb"))["legs"], cols),
              "CRITIC-TOPSIS": -rk.reindex(cols)["OURS"].fillna(1e9).values,
              "TDC": pd.read_csv(os.path.join(RES, "baselines", "single_full.csv")).set_index("airport").reindex(cols)["loss"].fillna(0).values}
    rng = np.random.default_rng(7)
    ev4, ev5 = Evaluator(F4, L4), Evaluator(F5, L5)
    rec = []
    all4, all5 = np.arange(len(F4)), np.arange(len(F5))
    if smoke:
        all4 = all4[F4.index.month.isin([7, 8, 9])]
        all5 = all5[F5.index.month.isin([7, 8, 9])]
    sc = method_scores(F4, L4, PHI4, S4, TI4, all4, cols, rng, extras)
    rankings = {m: [cols[i] for i in np.argsort(-v, kind="stable")] for m, v in sc.items()}
    cand = sorted({a for r in rankings.values() for a in r[:25]})
    rankings["GREEDY"] = greedy(ev4, all4, cand, max(KS), ALPHA)
    rankings["ORACLE"] = greedy(ev5, all5, cand, max(KS), ALPHA)
    pd.DataFrame({m: pd.Series(r[:30]) for m, r in rankings.items()}).to_csv(os.path.join(OUT, f"rankings_{'smoke' if smoke else 'xyear'}.csv"), index=False)
    evaluate(ev5, L5, all5, rankings, "2024to2025", rec)
    print("cross-year done", len(ev5.cache))
    sc = method_scores(F5, L5, PHI5, S5, TI5, all5, cols, rng, extras)
    rk2 = {m: [cols[i] for i in np.argsort(-v, kind="stable")] for m, v in sc.items()}
    rk2["GREEDY"] = greedy(ev5, all5, cand, max(KS), ALPHA)
    rk2["ORACLE"] = greedy(ev4, all4, cand, max(KS), ALPHA)
    evaluate(ev4, L4, all4, rk2, "2025to2024", rec)
    pd.DataFrame({m: pd.Series(r[:30]) for m, r in rk2.items()}).to_csv(
        os.path.join(OUT, f"rankings2_{'smoke' if smoke else 'xyear'}.csv"), index=False)
    df = pd.DataFrame(rec)
    df.to_csv(os.path.join(OUT, f"harden_{'smoke' if smoke else 'xyear'}.csv"), index=False)
    for col in ("red", "red95", "red_mean"):
        print(col); print(df.pivot_table(index=["split", "method"], columns="k", values=col).round(3).to_string())
