"""Dependence models against the observed year: (a) what each model reproduces, (b) recovered share of the
CVaR95 increment."""
import numpy as np
import matplotlib.pyplot as plt
from style import CASE, MODEL, load, panel, save

t = load("model_table.csv")
obs = t[t.model == "OBS"].set_index(["region", "year"])
cases = [k for k in CASE if k in obs.index]
MK = {("cn", 2025): "o", ("cn", 2024): "s", ("us", 2025): "^", ("us", 2024): "D"}
fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.6), gridspec_kw=dict(width_ratios=[1, 1.25]))
ax = axs[0]
for (r, y) in cases:
    o = obs.loc[(r, y)]
    for m, (lab, c, _) in MODEL.items():
        g = t[(t.region == r) & (t.year == y) & (t.model == m)].iloc[0]
        ax.scatter(g.cnt99 / o.cnt99, g.near / o.near, s=22, marker=MK[(r, y)], color=c,
                   edgecolor="white", lw=0.4, zorder=3)
ax.axhline(1, color="0.7", lw=0.6)
ax.axvline(1, color="0.7", lw=0.6)
ax.scatter([1], [1], s=60, marker="*", color="k", zorder=4)
ax.set_yscale("log")
ax.set_xlim(0.3, 1.3)
ax.set_ylim(0.07, 3)
ax.set_yticks([0.1, 0.3, 1, 3])
ax.set_yticklabels(["0.1", "0.3", "1", "3"])
ax.set_xlabel("Simultaneous count, model/observed")
ax.set_ylabel("Nearby joint severe rate,\nmodel/observed")
panel(ax, "(a)")
for (r, y) in cases:
    ax.scatter([], [], marker=MK[(r, y)], color="0.4", s=18, label=CASE[(r, y)][0])
ax.legend(loc="upper left", fontsize=7, handletextpad=0.2, borderaxespad=0.2)
ax = axs[1]
ms = ["BETA", "SGAUSS", "SGT"]
w = 0.26
x = np.arange(len(cases))
for i, m in enumerate(ms):
    v = [100 * t[(t.region == r) & (t.year == y) & (t.model == m)].recover.iloc[0] for r, y in cases]
    ax.bar(x + (i - 1) * w, v, w, color=MODEL[m][1], label=MODEL[m][0])
ax.axhline(100, color="k", lw=0.6, ls=(0, (4, 2)))
ax.set_xticks(x)
ax.set_xticklabels([CASE[k][0] for k in cases])
ax.set_ylabel("Recovered increment (%)")
ax.set_ylim(0, 110)
panel(ax, "(b)")
h, lab = ax.get_legend_handles_labels()
hi = axs[0].scatter([], [], marker="o", s=18, color=MODEL["IND"][1])
fig.legend([hi] + h, [MODEL["IND"][0]] + lab, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.03))
fig.tight_layout(w_pad=3.0, rect=(0, 0.07, 1, 1))
save(fig, "fig05_models")
