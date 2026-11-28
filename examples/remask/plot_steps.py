"""Gen. PPL vs. sampling steps: ReMask matches MDLM's quality with far fewer steps.

Design adapted from PlotAtlas plotkit.budget_curve (+ style()). Edit the CONFIG block below.
Usage: python3 plot_steps.py [results.csv]  ->  fig_steps.pdf, fig_steps.png
"""
import csv
import sys
from collections import defaultdict

import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

# ----------------------------------------------------------------- CONFIG
CSV = sys.argv[1] if len(sys.argv) > 1 else "results.csv"
OUT = "fig_steps"
OURS, BASE = "ReMask (ours)", "MDLM"
COLORS = {OURS: "#d1495b", BASE: "#30638e"}     # one reserved color for ours (plotkit.OURS)
MARKERS = {OURS: "o", BASE: "s"}
REF_STEPS = 256          # baseline's best (largest-budget) point = the quality bar to match
MATCH_STEPS = 64         # fewest ReMask steps whose mean beats the bar (checked below, not assumed)
WIDTH_IN = 3.4           # single column; use 7.0 for full width


def style(font_size=9, width_in=WIDTH_IN):
    """plotkit.style(): paper sizes, 8-9 pt text, no top/right spines, embedded TrueType fonts."""
    mpl.rcParams.update({
        "figure.figsize": (width_in, width_in * 0.72), "savefig.dpi": 300, "savefig.bbox": "tight",
        "font.size": font_size, "axes.labelsize": font_size, "legend.fontsize": font_size - 1,
        "xtick.labelsize": font_size - 1, "ytick.labelsize": font_size - 1,
        "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25,
        "grid.linewidth": 0.6, "lines.linewidth": 1.6, "lines.markersize": 4, "legend.frameon": False,
        "pdf.fonttype": 42, "ps.fonttype": 42,
    })


# ----------------------------------------------------------------- data (no values altered)
runs = defaultdict(list)                        # (sampler, steps) -> [gen_ppl per seed]
with open(CSV) as f:
    for r in csv.DictReader(f):
        runs[(r["sampler"], int(r["steps"]))].append(float(r["gen_ppl"]))

def series(name):
    steps = np.array(sorted(s for (m, s) in runs if m == name))
    vals = [np.array(runs[(name, s)]) for s in steps]
    mean = np.array([v.mean() for v in vals])
    std = np.array([v.std(ddof=1) for v in vals])
    return steps, vals, mean, std

data = {m: series(m) for m in (BASE, OURS)}
ref = data[BASE][2][list(data[BASE][0]).index(REF_STEPS)]
match = data[OURS][2][list(data[OURS][0]).index(MATCH_STEPS)]
assert match < ref, f"ReMask@{MATCH_STEPS} ({match:.1f}) does not beat MDLM@{REF_STEPS} ({ref:.1f})"
n_seeds = len(next(iter(runs.values())))

# ----------------------------------------------------------------- plot
style()
fig, ax = plt.subplots()
for m in (BASE, OURS):
    steps, vals, mean, std = data[m]
    c = COLORS[m]
    ax.fill_between(steps, mean - std, mean + std, color=c, alpha=0.18, linewidth=0)
    for s, v in zip(steps, vals):                                   # individual seeds, faint
        ax.scatter(np.full(len(v), s), v, s=5, color=c, alpha=0.35, linewidths=0, zorder=2)
    ax.plot(steps, mean, color=c, marker=MARKERS[m], label=m, zorder=3)

# quality bar: MDLM's best (256-step) Gen. PPL, and the step saving to reach it
ax.axhline(ref, color="0.35", lw=0.8, ls="--", zorder=1)
ax.text(16.5, ref - 0.8, f"MDLM, {REF_STEPS} steps", fontsize=7, color="0.3", ha="left", va="top")
ax.annotate("", xy=(MATCH_STEPS, ref), xytext=(REF_STEPS, ref),
            arrowprops=dict(arrowstyle="->", color=COLORS[OURS], lw=1.3, shrinkA=5, shrinkB=0), zorder=4)
ax.text(np.sqrt(MATCH_STEPS * REF_STEPS), ref + 0.8, f"{REF_STEPS // MATCH_STEPS}$\\times$ fewer steps",
        ha="center", va="bottom", fontsize=8, color=COLORS[OURS], fontweight="bold")

ax.set_xscale("log", base=2)
ax.set_xticks(data[BASE][0])
ax.xaxis.set_major_formatter(mpl.ticker.ScalarFormatter())
ax.xaxis.set_minor_locator(mpl.ticker.NullLocator())
ax.set_xlabel("Sampling steps")
ax.set_ylabel(r"Generative perplexity $\downarrow$")
ax.set_ylim(20, None)
ax.legend(loc="upper right")
ax.text(0.98, 0.70, f"mean $\\pm$ std, {n_seeds} seeds", transform=ax.transAxes,
        ha="right", fontsize=7, color="0.35")

fig.savefig(f"{OUT}.pdf")
fig.savefig(f"{OUT}.png")
print(f"MDLM@{REF_STEPS}: {ref:.2f}   ReMask@{MATCH_STEPS}: {match:.2f}   -> wrote {OUT}.pdf/.png")
