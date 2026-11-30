"""Cross-year hardening curves: CVaR0.9 reduction against the number of hardened airports (China)."""
import os
import pandas as pd
import matplotlib.pyplot as plt
from style import RES, panel, save

H = os.path.join(RES, "harden")
d = pd.read_csv(os.path.join(H, "harden_xyear.csv"))
STY = [("ORACLE", "Hindsight optimum", "k", (0, (4, 2)), 1.0),
       ("TI", "TI", "#1f4e79", "-", 1.6),
       ("FV", "FV", "#9e9e9e", "-", 1.1),
       ("CIM", "CIM", "#b8860b", "-.", 1.1),
       ("TDC", "Throughput", "#e08080", "-", 1.1),
       ("MLFB-AIE", "MLFB-AIE", "#8b1e1e", ":", 1.3)]
fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.75), sharey=True)
for ax, (split, title), p in zip(axs, [("2024to2025", "Ranked on 2024, tested on 2025"),
                                       ("2025to2024", "Ranked on 2025, tested on 2024")], "ab"):
    s = d[d.split == split]
    o = s[s.method == "ORACLE"].sort_values("k")
    t = s[s.method == "TI"].sort_values("k")
    ax.fill_between(o.k, 100 * t.red.values, 100 * o.red.values, color="#1f4e79", alpha=0.08, lw=0)
    for key, lab, c, ls, lw in STY:
        g = s[s.method == key].sort_values("k")
        if len(g):
            ax.plot(g.k, 100 * g.red, ls=ls, color=c, lw=lw, marker="o", ms=2.5, label=lab)
    ax.set_xlabel("Hardened airports $k$")
    ax.set_title(title)
    ax.set_xticks([1, 3, 5, 10, 15, 20])
    panel(ax, "(%s)" % p)
axs[0].set_ylabel(r"Reduction of CVaR$_{0.9}$ (%)")
h, lab = axs[0].get_legend_handles_labels()
fig.legend(h, lab, loc="lower center", ncol=6, bbox_to_anchor=(0.5, 0.0), handlelength=2.2, columnspacing=1.0)
fig.tight_layout(w_pad=1.5, rect=(0, 0.1, 1, 1))
save(fig, "fig06_harden")
