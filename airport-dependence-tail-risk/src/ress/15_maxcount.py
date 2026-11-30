"""Largest daily number of degraded airports: observed versus within-month permutations."""
import os
import numpy as np
import pandas as pd
from importlib import import_module
from common import PROC, RES

run = import_module("04_run")
FILES = {("cn", 2025): "states.parquet", ("cn", 2024): "states_2024.parquet",
         ("us", 2025): "us_states_2025.parquet", ("us", 2024): "us_states_2024.parquet"}

if __name__ == "__main__":
    rows = []
    for (reg, y), f in FILES.items():
        F = pd.read_parquet(os.path.join(PROC, f))
        rng = np.random.default_rng(1)
        m = [(run.apply_perm(F.values, run.perm_index(F, rng)) > 0).sum(1).max() for _ in range(200)]
        rows.append(dict(region=reg, year=y, obs=int((F.values > 0).sum(1).max()), perm_mean=np.mean(m), perm_max=int(np.max(m))))
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(RES, "plotdata", "maxcount.csv"), index=False)
    print(d)
