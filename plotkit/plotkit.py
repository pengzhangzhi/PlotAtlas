"""plotkit: editable matplotlib templates for the plot messages in PlotAtlas.

One function per message pattern. Every function takes tidy data (a pandas DataFrame or a dict of equal-length
lists), returns the matplotlib Axes, and hard-codes nothing about your topic. Copy the function you need into your
project and edit it; that is the intended use.

    from plotkit import pareto, style
    style()                                   # paper-ready defaults (fonts, sizes, colors)
    ax = pareto(df, x="latency_ms", y="accuracy", method="method", ours="Ours", logx=True)
    ax.figure.savefig("fig.pdf")

Patterns (message id from PlotAtlas -> function):
  compare-superiority-gap      gap_bars          compare-ranking               ranking_dots
  compare-parity               parity_curves     compare-consistency           consistency_grid
  compare-fidelity-to-truth    fidelity_scatter  trend-monotone / saturation   trend_lines
  trend-scaling                scaling_loglog    trend-training-dynamics       training_curves
  regime-crossover             crossover         regime-optimum                optimum_sweep
  tradeoff-pareto              pareto            tradeoff-budget-curve         budget_curve
  attribute-ablation           ablation_delta    attribute-intervention        dose_response
  robustness-sensitivity       sensitivity_heatmap  robustness-generalization-gap  transfer_matrix
  robustness-variance          seed_spread       characterize-distribution     distribution_overlay
  association-correlation      correlation_scatter  theory-prediction-match    theory_overlay
Requires numpy and matplotlib only.
"""
import math
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

OURS = "#d1495b"                     # the one color reserved for the proposed method
PALETTE = ["#30638e", "#00798c", "#edae49", "#66a182", "#8d96a3", "#2e4057", "#a8763e", "#6b4e71"]
GREY = "#8d96a3"


def style(font_size=9, width_in=3.4):
    """Paper-ready defaults: a single-column figure (3.4 in) with 8-9 pt text, no top/right spines."""
    mpl.rcParams.update({
        "figure.figsize": (width_in, width_in * 0.72), "figure.dpi": 150, "savefig.dpi": 300, "savefig.bbox": "tight",
        "font.size": font_size, "axes.titlesize": font_size + 1, "axes.labelsize": font_size, "legend.fontsize": font_size - 1,
        "xtick.labelsize": font_size - 1, "ytick.labelsize": font_size - 1, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.6, "lines.linewidth": 1.6, "lines.markersize": 4,
        "legend.frameon": False, "axes.prop_cycle": mpl.cycler(color=PALETTE), "pdf.fonttype": 42, "ps.fonttype": 42,
    })


# ---------------------------------------------------------------- data helpers
def _col(d, k):
    return np.asarray(d[k]) if k is not None else None


def _groups(d, key):
    vals = list(dict.fromkeys(list(d[key])))           # order of first appearance
    keys = np.asarray(d[key])
    return [(v, keys == v) for v in vals]


def _color(name, i, ours):
    return OURS if ours is not None and name == ours else PALETTE[i % len(PALETTE)]


def _ax(ax):
    return ax if ax is not None else plt.subplots()[1]


def _band(ax, x, lo, hi, color):
    ax.fill_between(x, lo, hi, color=color, alpha=0.18, linewidth=0)


# ---------------------------------------------------------------- compare
def gap_bars(d, group, value, method, ours=None, err=None, annotate_gap=True, higher_is_better=True, ax=None):
    """Grouped bars: methods side by side within each group (dataset/task); ours highlighted; gap to best baseline printed."""
    ax = _ax(ax)
    groups = list(dict.fromkeys(list(d[group]))); methods = list(dict.fromkeys(list(d[method])))
    G, M, V = np.asarray(d[group]), np.asarray(d[method]), _col(d, value).astype(float)
    E = _col(d, err).astype(float) if err else None
    w = 0.8 / len(methods)
    for j, m in enumerate(methods):
        xs, ys, es = [], [], []
        for i, g in enumerate(groups):
            sel = (G == g) & (M == m)
            if sel.any():
                xs.append(i + (j - (len(methods) - 1) / 2) * w); ys.append(V[sel][0]); es.append(E[sel][0] if E is not None else 0)
        ax.bar(xs, ys, w * 0.92, yerr=es if E is not None else None, color=_color(m, j, ours), label=m, capsize=2, linewidth=0)
    if annotate_gap and ours is not None:
        for i, g in enumerate(groups):
            sel = G == g
            o = V[sel & (M == ours)]
            b = V[sel & (M != ours)]
            if len(o) and len(b):
                best = b.max() if higher_is_better else b.min()
                ax.annotate(f"{o[0] - best:+.1f}", (i + (methods.index(ours) - (len(methods) - 1) / 2) * w, o[0]),
                            ha="center", va="bottom", fontsize=mpl.rcParams["font.size"] - 1, color=OURS, xytext=(0, 2), textcoords="offset points")
    ax.set_xticks(range(len(groups)), groups); ax.set_ylabel(value); ax.grid(axis="x", visible=False)
    ax.legend(ncol=min(len(methods), 4), loc="upper left", bbox_to_anchor=(0, 1.18))
    return ax


def ranking_dots(d, item, value, ours=None, err=None, higher_is_better=True, ax=None):
    """Many entities sorted on one metric (horizontal dot plot); reads as an ordering with the top on top."""
    ax = _ax(ax)
    I, V = np.asarray(d[item]), _col(d, value).astype(float)
    E = _col(d, err).astype(float) if err else None
    o = np.argsort(V) if higher_is_better else np.argsort(-V)
    y = np.arange(len(o))
    if E is not None:
        ax.errorbar(V[o], y, xerr=E[o], fmt="none", ecolor=GREY, elinewidth=1)
    ax.scatter(V[o], y, color=[OURS if I[k] == ours else PALETTE[0] for k in o], zorder=3, s=22)
    ax.set_yticks(y, I[o]); ax.set_xlabel(value); ax.grid(axis="y", visible=False)
    for t in ax.get_yticklabels():
        if t.get_text() == ours:
            t.set_color(OURS); t.set_fontweight("bold")
    return ax


def parity_curves(d, x, y, method, lo=None, hi=None, ours=None, ax=None):
    """Curves that overlap within their bands: the cheaper method loses nothing."""
    ax = _ax(ax)
    for i, (m, sel) in enumerate(_groups(d, method)):
        X, Y = _col(d, x)[sel].astype(float), _col(d, y)[sel].astype(float)
        o = np.argsort(X); c = _color(m, i, ours)
        ax.plot(X[o], Y[o], marker="o", color=c, label=m)
        if lo and hi:
            _band(ax, X[o], _col(d, lo)[sel][o].astype(float), _col(d, hi)[sel][o].astype(float), c)
    ax.set_xlabel(x); ax.set_ylabel(y); ax.legend()
    return ax


def consistency_grid(d, facet, group, value, method, ours=None, ncols=3, sharey=False):
    """Small multiples: the same comparison repeated per facet (dataset, model, metric). Returns the figure."""
    facets = list(dict.fromkeys(list(d[facet])))
    nrows = math.ceil(len(facets) / ncols)
    w = mpl.rcParams["figure.figsize"][0]
    fig, axes = plt.subplots(nrows, ncols, figsize=(w * ncols * 0.62, w * 0.62 * nrows + 0.3), sharey=sharey, squeeze=False)
    F = np.asarray(d[facet])
    for k, f in enumerate(facets):
        sub = {c: np.asarray(d[c])[F == f] for c in (group, value, method)}
        ax = axes[k // ncols][k % ncols]
        gap_bars(sub, group, value, method, ours=ours, annotate_gap=False, ax=ax)
        ax.set_title(str(f)); ax.legend().remove()
    for k in range(len(facets), nrows * ncols):
        axes[k // ncols][k % ncols].axis("off")
    h, l = axes[0][0].get_legend_handles_labels()
    fig.legend(h, l, ncol=min(len(l), 5), loc="upper center", bbox_to_anchor=(0.5, 1.04))
    fig.tight_layout()
    return fig


def fidelity_scatter(d, truth, estimate, method=None, ours=None, ax=None):
    """Estimates against ground truth with the y = x line; closeness to the diagonal is the message."""
    ax = _ax(ax)
    T, E = _col(d, truth).astype(float), _col(d, estimate).astype(float)
    if method:
        for i, (m, sel) in enumerate(_groups(d, method)):
            ax.scatter(T[sel], E[sel], s=14, alpha=0.8, color=_color(m, i, ours), label=m)
        ax.legend()
    else:
        ax.scatter(T, E, s=14, alpha=0.8, color=PALETTE[0])
    lo, hi = min(T.min(), E.min()), max(T.max(), E.max())
    ax.plot([lo, hi], [lo, hi], ls="--", color=GREY, lw=1, label="_y=x")
    ax.set_xlabel(truth); ax.set_ylabel(estimate); ax.set_aspect("equal", adjustable="datalim")
    return ax


# ---------------------------------------------------------------- trend
def trend_lines(d, x, y, series=None, lo=None, hi=None, ours=None, logx=False, ax=None):
    """y as a function of a swept x, one line per series, optional uncertainty band."""
    ax = _ax(ax)
    groups = _groups(d, series) if series else [(y, np.ones(len(d[x]), bool))]
    for i, (s, sel) in enumerate(groups):
        X, Y = _col(d, x)[sel].astype(float), _col(d, y)[sel].astype(float)
        o = np.argsort(X); c = _color(s, i, ours)
        ax.plot(X[o], Y[o], marker="o", color=c, label=s)
        if lo and hi:
            _band(ax, X[o], _col(d, lo)[sel][o].astype(float), _col(d, hi)[sel][o].astype(float), c)
    if logx:
        ax.set_xscale("log")
    ax.set_xlabel(x); ax.set_ylabel(y)
    if series:
        ax.legend()
    return ax


def scaling_loglog(d, x, y, series=None, fit=True, extrapolate_to=None, ours=None, ax=None):
    """Log-log scaling with a power-law fit per series (y = a * x^b); the fitted exponent goes in the legend."""
    ax = _ax(ax)
    groups = _groups(d, series) if series else [("", np.ones(len(d[x]), bool))]
    for i, (s, sel) in enumerate(groups):
        X, Y = _col(d, x)[sel].astype(float), _col(d, y)[sel].astype(float)
        c = _color(s, i, ours)
        lab = str(s)
        if fit and len(X) >= 2:
            b, a = np.polyfit(np.log(X), np.log(Y), 1)
            xs = np.geomspace(X.min(), X.max(), 50)
            ax.plot(xs, np.exp(a) * xs ** b, color=c, lw=1, ls="-")
            if extrapolate_to:                    # the extrapolated part is dotted: it is a prediction, not data
                xe = np.geomspace(X.max(), extrapolate_to, 30)
                ax.plot(xe, np.exp(a) * xe ** b, color=c, lw=1, ls=":")
            lab = f"{s} (slope {b:.2f})".strip()
        ax.scatter(X, Y, color=c, s=18, zorder=3, label=lab)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel(x); ax.set_ylabel(y); ax.legend()
    _plain_log_ticks(ax.yaxis)
    return ax


def _plain_log_ticks(axis):
    """log axes spanning less than a decade get plain numbers instead of 2x10^0 style labels"""
    from matplotlib.ticker import FuncFormatter, LogLocator
    lo, hi = axis.get_view_interval()
    if hi / max(lo, 1e-12) < 30:
        axis.set_major_locator(LogLocator(subs=(1.0, 1.5, 2.0, 3.0, 5.0, 7.0)))
        axis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
        axis.set_minor_formatter(FuncFormatter(lambda v, _: ""))


def training_curves(d, step, value, run, seed=None, smooth=0, ours=None, ax=None):
    """Metric over training steps; with a seed column, the mean is drawn with a min-max band."""
    ax = _ax(ax)
    for i, (r, sel) in enumerate(_groups(d, run)):
        S, V = _col(d, step)[sel].astype(float), _col(d, value)[sel].astype(float)
        c = _color(r, i, ours)
        steps = np.unique(S)
        M = np.array([V[S == s].mean() for s in steps])
        if smooth > 1:
            M = np.convolve(np.pad(M, (smooth - 1, 0), mode="edge"), np.ones(smooth) / smooth, mode="valid")
        ax.plot(steps, M, color=c, label=r, lw=2.2 if r == ours else 1.4)
        if seed:
            _band(ax, steps, [V[S == s].min() for s in steps], [V[S == s].max() for s in steps], c)
    ax.set_xlabel(step); ax.set_ylabel(value); ax.legend()
    return ax


# ---------------------------------------------------------------- regime
def crossover(d, x, y, series, logx=False, ax=None):
    """Two curves that swap order; the crossover x is computed by linear interpolation and marked."""
    ax = trend_lines(d, x, y, series=series, logx=logx, ax=ax)
    g = _groups(d, series)
    if len(g) == 2:
        (s1, a), (s2, b) = g
        X1, Y1 = _col(d, x)[a].astype(float), _col(d, y)[a].astype(float)
        X2, Y2 = _col(d, x)[b].astype(float), _col(d, y)[b].astype(float)
        xs = np.unique(np.concatenate([X1, X2]))
        diff = np.interp(xs, *zip(*sorted(zip(X1, Y1)))) - np.interp(xs, *zip(*sorted(zip(X2, Y2))))
        k = np.where(np.sign(diff[:-1]) != np.sign(diff[1:]))[0]
        if len(k):
            i = k[0]; xc = xs[i] - diff[i] * (xs[i + 1] - xs[i]) / (diff[i + 1] - diff[i])
            ax.axvline(xc, color=GREY, ls="--", lw=1)
            ax.annotate(f"crossover ≈ {xc:.3g}", (xc, ax.get_ylim()[1]), ha="left", va="top", fontsize=mpl.rcParams["font.size"] - 1,
                        xytext=(3, -3), textcoords="offset points", color=GREY)
    return ax


def optimum_sweep(d, x, y, lo=None, hi=None, higher_is_better=True, logx=False, ax=None):
    """A one-knob sweep with an interior optimum; the best setting is marked."""
    ax = trend_lines(d, x, y, lo=lo, hi=hi, logx=logx, ax=ax)
    X, Y = _col(d, x).astype(float), _col(d, y).astype(float)
    k = int(np.argmax(Y) if higher_is_better else np.argmin(Y))
    ax.scatter([X[k]], [Y[k]], s=70, facecolor="none", edgecolor=OURS, linewidth=1.5, zorder=4)
    ax.annotate(f"best: {X[k]:g}", (X[k], Y[k]), xytext=(6, 6), textcoords="offset points", color=OURS, fontsize=mpl.rcParams["font.size"] - 1)
    return ax


# ---------------------------------------------------------------- trade-off
def pareto(d, x, y, method, ours=None, logx=False, lower_x_is_better=True, higher_y_is_better=True, label_points=True, ax=None):
    """Cost-quality plane: every method a point, the Pareto frontier drawn, an arrow toward the good corner."""
    ax = _ax(ax)
    X, Y, M = _col(d, x).astype(float), _col(d, y).astype(float), np.asarray(d[method])
    for i, m in enumerate(dict.fromkeys(M)):
        sel = M == m
        ax.scatter(X[sel], Y[sel], s=40 if m == ours else 22, color=_color(m, i, ours), zorder=3, label=m,
                   marker="*" if m == ours else "o")
        if label_points:
            for xx, yy in zip(X[sel], Y[sel]):
                ax.annotate(m, (xx, yy), xytext=(4, 3), textcoords="offset points", fontsize=mpl.rcParams["font.size"] - 1.5,
                            color=OURS if m == ours else "#333")
    sx = 1 if lower_x_is_better else -1; sy = -1 if higher_y_is_better else 1
    order = np.lexsort((sy * Y, sx * X)); front, best = [], math.inf
    for k in order:
        v = sy * Y[k]
        if v < best:
            best = v; front.append(k)
    ax.plot(X[front], Y[front], color=GREY, lw=1, ls="--", zorder=2)
    if logx:
        ax.set_xscale("log")
    ax.annotate("better", xy=(0.06 if lower_x_is_better else 0.94, 0.94 if higher_y_is_better else 0.06), xycoords="axes fraction",
                xytext=(0.22 if lower_x_is_better else 0.78, 0.78 if higher_y_is_better else 0.22), textcoords="axes fraction",
                arrowprops=dict(arrowstyle="->", color=GREY), color=GREY, fontsize=mpl.rcParams["font.size"] - 1, ha="center")
    ax.set_xlabel(x); ax.set_ylabel(y)
    if not label_points:
        ax.legend()
    return ax


def budget_curve(d, budget, quality, method, ours=None, logx=True, ax=None):
    """Quality as a function of a swept budget (steps, tokens, latency), one curve per method."""
    return trend_lines(d, budget, quality, series=method, ours=ours, logx=logx, ax=ax)


# ---------------------------------------------------------------- attribute
def ablation_delta(d, variant, value, full, higher_is_better=True, err=None, ax=None):
    """Each variant's change relative to the full model, as horizontal bars sorted by damage. Differences, not raw scores."""
    ax = _ax(ax)
    Vn, V = np.asarray(d[variant]), _col(d, value).astype(float)
    E = _col(d, err).astype(float) if err else None
    base = V[Vn == full][0]
    keep = Vn != full
    delta = V[keep] - base; names = Vn[keep]; es = E[keep] if E is not None else None
    o = np.argsort(delta if higher_is_better else -delta)
    ax.barh(range(len(o)), delta[o], xerr=es[o] if es is not None else None, color=[PALETTE[0] if (x < 0) == higher_is_better else PALETTE[3] for x in delta[o]], height=0.6)
    ax.axvline(0, color="#333", lw=0.8)
    ax.set_yticks(range(len(o)), names[o]); ax.set_xlabel(f"change in {value} vs. {full} ({base:g})"); ax.grid(axis="y", visible=False)
    return ax


def dose_response(d, strength, effect, condition, ours=None, control_name=None, ax=None):
    """Effect of an intervention at graded strength, against a random or matched control drawn in grey."""
    ax = _ax(ax)
    for i, (c, sel) in enumerate(_groups(d, condition)):
        X, Y = _col(d, strength)[sel].astype(float), _col(d, effect)[sel].astype(float)
        o = np.argsort(X)
        ax.plot(X[o], Y[o], marker="o", color=GREY if c == control_name else _color(c, i, ours), ls="--" if c == control_name else "-", label=c)
    ax.set_xlabel(strength); ax.set_ylabel(effect); ax.legend()
    return ax


# ---------------------------------------------------------------- robustness
def sensitivity_heatmap(d, x, y, value, fmt="{:.1f}", cmap="viridis", ax=None):
    """Two knobs on the axes, the metric as color with values printed; a flat map means robust, a peak means tune."""
    ax = _ax(ax)
    xs, ys = list(dict.fromkeys(list(d[x]))), list(dict.fromkeys(list(d[y])))
    Z = np.full((len(ys), len(xs)), np.nan)
    for a, b, v in zip(d[x], d[y], d[value]):
        Z[ys.index(b), xs.index(a)] = float(v)
    im = ax.imshow(Z, cmap=cmap, aspect="auto", origin="lower")
    for i in range(len(ys)):
        for j in range(len(xs)):
            if not np.isnan(Z[i, j]):
                r, g, b, _ = im.cmap(im.norm(Z[i, j]))          # text color from the cell's luminance
                ax.text(j, i, fmt.format(Z[i, j]), ha="center", va="center", fontsize=mpl.rcParams["font.size"] - 1.5,
                        color="black" if 0.299 * r + 0.587 * g + 0.114 * b > 0.55 else "white")
    ax.set_xticks(range(len(xs)), xs); ax.set_yticks(range(len(ys)), ys); ax.set_xlabel(x); ax.set_ylabel(y); ax.grid(False)
    ax.figure.colorbar(im, ax=ax, label=value, fraction=0.046)
    return ax


def transfer_matrix(d, source, target, value, fmt="{:.0f}", cmap="Blues", ax=None):
    """Train-on rows by test-on columns; the diagonal is in-distribution, off-diagonal is the generalization gap."""
    ax = sensitivity_heatmap(d, target, source, value, fmt=fmt, cmap=cmap, ax=ax)
    n = min(len(set(d[source])), len(set(d[target])))
    for k in range(n):
        ax.add_patch(plt.Rectangle((k - 0.5, k - 0.5), 1, 1, fill=False, edgecolor=OURS, lw=1.2))
    ax.set_xlabel(f"evaluated on ({target})"); ax.set_ylabel(f"trained on ({source})")
    return ax


def seed_spread(d, method, value, ours=None, ax=None):
    """Every run as a dot, the mean as a bar: the spread across seeds or prompts is the message."""
    ax = _ax(ax)
    rng = np.random.default_rng(0)
    for i, (m, sel) in enumerate(_groups(d, method)):
        V = _col(d, value)[sel].astype(float); c = _color(m, i, ours)
        ax.scatter(i + rng.uniform(-0.12, 0.12, len(V)), V, s=12, color=c, alpha=0.75, zorder=3)
        ax.hlines(V.mean(), i - 0.25, i + 0.25, color=c, lw=2)
    ax.set_xticks(range(len(_groups(d, method))), [m for m, _ in _groups(d, method)]); ax.set_ylabel(value); ax.grid(axis="x", visible=False)
    return ax


# ---------------------------------------------------------------- characterize / associate / theory
def distribution_overlay(d, value, group, bins=30, density=True, ax=None):
    """Overlaid histograms (step outlines) per group, so shifts and tails are visible."""
    ax = _ax(ax)
    allv = _col(d, value).astype(float)
    edges = np.histogram_bin_edges(allv, bins=bins)
    for i, (g, sel) in enumerate(_groups(d, group)):
        ax.hist(allv[sel], bins=edges, density=density, histtype="stepfilled", alpha=0.25, color=PALETTE[i % len(PALETTE)])
        ax.hist(allv[sel], bins=edges, density=density, histtype="step", lw=1.3, color=PALETTE[i % len(PALETTE)], label=g)
    ax.set_xlabel(value); ax.set_ylabel("density" if density else "count"); ax.legend()
    return ax


def correlation_scatter(d, x, y, label=None, logx=False, ax=None):
    """Two measures per item with a least-squares line and Pearson/Spearman r in the corner."""
    ax = _ax(ax)
    X, Y = _col(d, x).astype(float), _col(d, y).astype(float)
    ax.scatter(X, Y, s=16, color=PALETTE[0], alpha=0.8, zorder=3)
    xx = np.log(X) if logx else X
    b, a = np.polyfit(xx, Y, 1); xs = np.linspace(xx.min(), xx.max(), 50)
    ax.plot(np.exp(xs) if logx else xs, a + b * xs, color=GREY, lw=1)
    r = np.corrcoef(xx, Y)[0, 1]
    rank = lambda v: np.argsort(np.argsort(v))
    rho = np.corrcoef(rank(X), rank(Y))[0, 1]
    ax.text(0.03, 0.95, f"r = {r:.2f}, ρ = {rho:.2f}", transform=ax.transAxes, va="top", fontsize=mpl.rcParams["font.size"] - 1)
    if label:
        for xi, yi, t in zip(X, Y, d[label]):
            ax.annotate(str(t), (xi, yi), xytext=(3, 2), textcoords="offset points", fontsize=mpl.rcParams["font.size"] - 2)
    if logx:
        ax.set_xscale("log")
    ax.set_xlabel(x); ax.set_ylabel(y)
    return ax


def theory_overlay(d, x, y, theory, err=None, logx=False, logy=False, theory_label="theory", ax=None):
    """Measured points (with error bars) on top of a predicted curve: theory(xs) -> ys is a Python function."""
    ax = _ax(ax)
    X, Y = _col(d, x).astype(float), _col(d, y).astype(float)
    xs = np.geomspace(X.min(), X.max(), 200) if logx else np.linspace(X.min(), X.max(), 200)
    ax.plot(xs, theory(xs), color=GREY, lw=1.4, ls="--", label=theory_label)
    ax.errorbar(X, Y, yerr=_col(d, err).astype(float) if err else None, fmt="o", color=OURS, ms=4, capsize=2, label="measured")
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(x); ax.set_ylabel(y); ax.legend()
    return ax


MESSAGE_TO_FUNCTION = {
    "compare-superiority-gap": "gap_bars", "compare-ranking": "ranking_dots", "compare-parity": "parity_curves",
    "compare-consistency": "consistency_grid", "compare-fidelity-to-truth": "fidelity_scatter",
    "trend-monotone": "trend_lines", "trend-saturation": "trend_lines", "trend-scaling": "scaling_loglog",
    "trend-training-dynamics": "training_curves", "regime-crossover": "crossover", "regime-optimum": "optimum_sweep",
    "regime-failure-onset": "trend_lines", "regime-emergence": "trend_lines",
    "tradeoff-pareto": "pareto", "tradeoff-budget-curve": "budget_curve", "tradeoff-cost-advantage": "gap_bars",
    "attribute-ablation": "ablation_delta", "attribute-intervention": "dose_response", "attribute-decomposition": "gap_bars",
    "robustness-sensitivity": "sensitivity_heatmap", "robustness-insensitivity": "trend_lines", "robustness-variance": "seed_spread",
    "robustness-generalization-gap": "transfer_matrix", "characterize-distribution": "distribution_overlay",
    "association-correlation": "correlation_scatter", "association-agreement": "fidelity_scatter",
    "theory-prediction-match": "theory_overlay",
}
