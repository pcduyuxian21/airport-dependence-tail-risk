"""Network-interaction share of the CVaR increment and cumulative pairwise contribution against distance."""
import matplotlib.pyplot as plt
from style import CASE, load, panel, save

tc = load("tail_curves.csv").query("alpha > 0")
pc = load("pair_cum.csv")
fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5))
ax = axs[0]
for (r, y), (lab, c, ls) in CASE.items():
    d = tc.query("region == @r and year == @y")
    ax.plot(d.alpha, 100 * (1 - d.d_agg / d.d_total), ls, color=c, lw=1.3, label=lab)
ax.set_xlabel(r"CVaR level $\alpha$")
ax.set_ylabel("Network share of increment (%)")
ax.set_xlim(0.5, 0.99)
ax.set_ylim(0, 105)
ax.legend(loc="lower left")
panel(ax, "(a)")
ax = axs[1]
for (r, y), (lab, c, ls) in CASE.items():
    d = pc.query("region == @r and year == @y")
    ax.plot(d.d, 100 * d.share, ls, color=c, lw=1.3, label=lab)
d = pc.query("region == 'cn' and year == 2025")
ax.plot(d.d, 100 * d.pair_frac, color="0.55", lw=0.9, ls=":")
ax.annotate("share of airport pairs", xy=(1000, 100 * d.query("d == 1000").pair_frac.iloc[0]), xytext=(160, 55),
            fontsize=8, color="0.4", arrowprops=dict(arrowstyle="-", color="0.6", lw=0.6))
ax.axvline(100, color="0.75", lw=0.6)
ax.set_xscale("log")
ax.set_xlabel("Pair distance up to (km)")
ax.set_ylabel("Cumulative share (%)")
ax.set_ylim(0, 125)
panel(ax, "(b)")
fig.tight_layout(w_pad=2.0)
save(fig, "fig03_mechanism")
