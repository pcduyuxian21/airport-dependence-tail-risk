"""Baselines: Motter-Lai cascade damage and single-airport full-closure consequence."""
import os
import pickle
import numpy as np
import pandas as pd
import networkx as nx
from common import PROC, RES, load_states
from risk import eval_matrix

OUT = os.path.join(RES, "baselines")
os.makedirs(OUT, exist_ok=True)
ALPHA_ML = 0.2


def motter_lai(G, start, cap):
    H = G.copy()
    H.remove_node(start)
    failed = {start}
    while True:
        load = nx.betweenness_centrality(H, normalized=False)
        over = [v for v, l in load.items() if l > cap[v]]
        if not over:
            break
        H.remove_nodes_from(over)
        failed.update(over)
    n = G.number_of_nodes()
    gc = max((len(c) for c in nx.connected_components(H)), default=0)
    return 1 - gc / n


if __name__ == "__main__":
    F = load_states()
    cols = list(F.columns)
    net = pickle.load(open(os.path.join(PROC, "network.pkl"), "rb"))
    legs = net["legs"]
    G = nx.Graph()
    G.add_edges_from(zip(legs.src, legs.dst))
    load0 = nx.betweenness_centrality(G, normalized=False)
    cap = {v: (1 + ALPHA_ML) * l for v, l in load0.items()}
    dmg = [motter_lai(G, a, cap) if a in G else 0.0 for a in cols]
    pd.DataFrame({"airport": cols, "damage": dmg}).to_csv(os.path.join(OUT, "motter_lai.csv"), index=False)
    X = pd.DataFrame(np.eye(len(cols)), columns=cols)
    Lf = eval_matrix(X, nproc=4)
    pd.DataFrame({"airport": cols, "loss": Lf}).to_csv(os.path.join(OUT, "single_full.csv"), index=False)
    print(pd.DataFrame({"a": cols, "ml": dmg, "full": Lf}).sort_values("full", ascending=False).head(12))
