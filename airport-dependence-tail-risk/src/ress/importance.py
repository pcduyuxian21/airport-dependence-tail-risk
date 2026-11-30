"""Recent comparison methods, estimated on a given set of training days."""
import numpy as np
import pandas as pd
import networkx as nx
from risk import eval_matrix, cvar


def mlfb_aie(legs, cols):
    """Multi-layer flow betweenness combined with adjacency information entropy (Ma et al., RESS 2026)."""
    share = legs.groupby("layer").q.sum()
    share = share / share.sum()
    fb = pd.Series(0.0, index=sorted(set(legs.src) | set(legs.dst)))
    for layer, g in legs.groupby("layer"):
        G = nx.Graph()
        for r in g.itertuples():
            w = G[r.src][r.dst]["weight"] + r.n if G.has_edge(r.src, r.dst) else r.n
            G.add_edge(r.src, r.dst, weight=w)
        H = G.subgraph(max(nx.connected_components(G), key=len)).copy()
        cb = pd.Series(nx.current_flow_betweenness_centrality(H, weight="weight"))
        fb = fb.add(share[layer] * cb / cb.max(), fill_value=0)
    G = nx.Graph()
    G.add_edges_from(zip(legs.src, legs.dst))
    deg = dict(G.degree())
    aie = {}
    for v in G:
        ks = np.array([deg[u] for u in G[v]], float)
        p = ks / ks.sum()
        aie[v] = -(p * np.log(p)).sum()
    aie = pd.Series(aie)
    s = 0.5 * fb / fb.max() + 0.5 * aie / aie.max()
    return s.reindex(cols).fillna(0).values


def fv_independent(F, days, rng, reps=3):
    """Multi-state Fussell-Vesely importance under independent airport states."""
    cols = list(F.columns)
    num = np.zeros(len(cols))
    den = 0.0
    for _ in range(reps):
        G = shuffle(F.iloc[days], rng)
        L = eval_matrix(G)
        den += L.sum()
        rows, keys = [], []
        for j in range(len(cols)):
            for d in np.nonzero(G.values[:, j] > 0)[0]:
                r = G.values[d].copy()
                r[j] = 0.0
                rows.append(r)
                keys.append((j, d))
        Lr = eval_matrix(pd.DataFrame(np.array(rows), columns=cols))
        for (j, d), v in zip(keys, Lr):
            num[j] += L[d] - v
    return num / max(den, 1e-12)


def cim(F, L, days, alpha, rng, reps=3):
    """Correlation importance: tail risk change when one airport is made independent of the rest."""
    cols = list(F.columns)
    sub = F.iloc[days]
    Lsub = L[days]
    base = cvar(Lsub, alpha)
    out = np.zeros(len(cols))
    rows, keys = [], []
    for r in range(reps):
        for j in range(len(cols)):
            col = sub.iloc[:, j].values.copy()
            new = col.copy()
            for _, idx in sub.groupby(sub.index.month).indices.items():
                new[idx] = col[idx][rng.permutation(len(idx))]
            for d in np.nonzero(new != col)[0]:
                row = sub.values[d].copy()
                row[j] = new[d]
                rows.append(row)
                keys.append((r, j, d))
    Lr = eval_matrix(pd.DataFrame(np.array(rows), columns=cols))
    acc = {}
    for (r, j, d), v in zip(keys, Lr):
        acc.setdefault((r, j), {})[d] = v
    for j in range(len(cols)):
        vals = []
        for r in range(reps):
            x = Lsub.copy()
            for d, v in acc.get((r, j), {}).items():
                x[d] = v
            vals.append(base - cvar(x, alpha))
        out[j] = np.mean(vals)
    return out


def shuffle(sub, rng):
    G = sub.copy()
    for _, idx in sub.groupby(sub.index.month).indices.items():
        for j in range(G.shape[1]):
            G.iloc[idx, j] = sub.iloc[idx, j].values[rng.permutation(len(idx))]
    return G
