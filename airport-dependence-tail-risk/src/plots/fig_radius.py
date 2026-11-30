"""Mean loss and CVaR95 against the substitution radius, observed dependence versus independence (China 2025)."""
import matplotlib.pyplot as plt
from style import load, panel, save

d = load("radius.csv").sort_values("r")
fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.4))
for ax, (col, lab, sc), p in zip(axs, [("mean", "Mean daily loss (%)", 100), ("cvar0.95", r"CVaR$_{0.95}$ (%)", 100)], "ab"):
    o, s = sc * d[col + "_obs"], sc * d[col + "_shf"]
    ax.fill_between(d.r, s, o, color="#1f4e79", alpha=0.12, lw=0)
    ax.plot(d.r, o, "-o", color="#1f4e79", ms=3, lw=1.3, label="Observed dependence")
    ax.plot(d.r, s, "--s", color="#9e9e9e", ms=3, lw=1.3, label="Independent")
    ax.axvline(100, color="0.75", lw=0.6)
    ax.set_xlabel("Substitution radius (km)")
    ax.set_ylabel(lab)
    ax.set_xticks([0, 50, 100, 150, 200])
    panel(ax, "(%s)" % p)
axs[0].legend(loc="upper right")
fig.tight_layout(w_pad=2.0)
save(fig, "fig04_radius")
