"""Annual frequency of days whose network loss exceeds a threshold, by dependence model."""
import matplotlib.pyplot as plt
from style import CASE, MODEL, load, panel, save

ex = load("exceedance.csv")
cases = [k for k in CASE if len(ex.query("region == @k[0] and year == @k[1]"))]
fig, axs = plt.subplots(1, len(cases), figsize=(1.75 * len(cases) + 0.4, 2.75), sharey=True, squeeze=False)
for i, (r, y) in enumerate(cases):
    ax = axs[0, i]
    e = ex.query("region == @r and year == @y")
    for m, (lab, c, ls) in MODEL.items():
        d = e.query("model == @m")
        if m == "SGT":
            ax.fill_between(100 * d.x, d.lo.clip(lower=0.05), d.hi.clip(lower=0.05), color=c, alpha=0.12, lw=0)
        ax.plot(100 * d.x, d.rate.clip(lower=0.01), ls, color=c, lw=1.2, label=lab)
    o = e.query("model == 'OBS'")
    ax.step(100 * o.x, o.rate.clip(lower=0.01), where="post", color="k", lw=1.0, label="Observed")
    ax.set_yscale("log")
    ax.set_ylim(0.03, 60)
    ax.set_xlim(0.5, 12)
    ax.set_title(CASE[(r, y)][0])
    ax.set_xlabel("Daily loss above (%)")
    if i == 0:
        ax.set_ylabel("Days per year")
    panel(ax, "(%s)" % "abcd"[i])
handles, labels = axs[0, -1].get_legend_handles_labels()
fig.legend(handles, labels, loc="lower center", ncol=len(labels), fontsize=7, frameon=False)
fig.tight_layout(w_pad=0.8, rect=(0, 0.09, 1, 1))
save(fig, "figS1_exceedance")
