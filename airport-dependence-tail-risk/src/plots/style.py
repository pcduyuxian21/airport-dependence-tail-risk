import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PD = os.path.join(ROOT, "results", "plotdata")
RES = os.path.join(ROOT, "results")
FIGS = os.path.join(ROOT, "figures")
os.makedirs(FIGS, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9, "legend.fontsize": 8, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.bbox": "tight", "savefig.pad_inches": 0.02,
})

CASE = {("cn", 2025): ("China 2025", "#1f4e79", "-"), ("cn", 2024): ("China 2024", "#6fa8dc", "--"),
        ("us", 2025): ("US 2025", "#8b1e1e", "-"), ("us", 2024): ("US 2024", "#e08080", "--")}
MODEL = {"IND": ("Independent", "#9e9e9e", ":"), "BETA": ("Common shock", "#b8860b", "-."),
         "SGAUSS": ("Spatial Gaussian", "#4a7ab5", "--"), "SGT": ("Spatial grouped $t$", "#1f4e79", "-")}


def load(name):
    return pd.read_csv(os.path.join(PD, name))


def panel(ax, s):
    ax.text(-0.13, 1.02, s, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")


def save(fig, name):
    fig.savefig(os.path.join(FIGS, name + ".pdf"))
    fig.savefig(os.path.join(FIGS, name + ".png"), dpi=200)
    plt.close(fig)
