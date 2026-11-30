"""Same-day co-degradation lift against distance and tail-risk ratio against the CVaR level."""
import matplotlib.pyplot as plt
from style import CASE, load, panel, save

rb = load("rho_bins.csv").query("kind == 'any'")
tc = load("tail_curves.csv").query("alpha > 0")
fig, axs = plt.subplots(1, 2, figsize=(6.8, 2.5))
ax = axs[0]
for (r, y), (lab, c, ls) in CASE.items():
    d = rb.query("region == @r and year == @y").sort_values("d")
    ax.plot(d.d, d.lift, ls, color=c, lw=1.3, marker="o", ms=2.5, label=lab)
ax.axhline(1, color="0.5", lw=0.6)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_yticks([0.5, 1, 2, 4, 8])
ax.set_yticklabels(["0.5", "1", "2", "4", "8"])
ax.set_xlabel("Distance between airports (km)")
ax.set_ylabel("Co-degradation lift")
ax.legend(loc="lower left", ncol=1)
panel(ax, "(a)")
ax = axs[1]
for (r, y), (lab, c, ls) in CASE.items():
    d = tc.query("region == @r and year == @y")
    ax.fill_between(d.alpha, d.lo, d.hi, color=c, alpha=0.12, lw=0)
    ax.plot(d.alpha, d.ratio, ls, color=c, lw=1.3, label=lab)
ax.axhline(1, color="0.5", lw=0.6)
ax.set_xlabel(r"CVaR level $\alpha$")
ax.set_ylabel("Observed / independent CVaR")
ax.set_xlim(0.5, 0.99)
panel(ax, "(b)")
fig.tight_layout(w_pad=2.0)
save(fig, "fig02_dependence")
