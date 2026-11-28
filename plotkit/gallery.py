"""Render every plotkit pattern with synthetic example data (no real results) -> site/patterns/<function>.png/.svg.
Also the test suite: every function must run on its example. Usage: python plotkit/gallery.py [out dir]"""
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).parent))
import plotkit as pk

rng = np.random.default_rng(7)
M = ["Baseline A", "Baseline B", "Ours"]


def ex():
    D = {}
    D["gap_bars"] = lambda: pk.gap_bars({"dataset": [d for d in ["Task 1", "Task 2", "Task 3"] for _ in M], "method": M * 3,
        "score": [61, 64, 69, 48, 50, 55, 72, 73, 78]}, "dataset", "score", "method", ours="Ours")
    D["ranking_dots"] = lambda: pk.ranking_dots({"model": [f"Model {c}" for c in "ABCDEFGH"] + ["Ours"],
        "accuracy": [52, 55, 58, 60, 61, 63, 66, 67, 71], "ci": [2] * 9}, "model", "accuracy", ours="Ours", err="ci")
    xs = [1, 2, 4, 8, 16]
    D["parity_curves"] = lambda: pk.parity_curves({"budget": xs * 2, "score": [50, 58, 64, 68, 70, 49, 57, 64, 68.5, 70.2],
        "lo": [48, 56, 62, 66, 68, 47, 55, 62, 66.5, 68.2], "hi": [52, 60, 66, 70, 72, 51, 59, 66, 70.5, 72.2],
        "method": ["Expensive"] * 5 + ["Ours (cheap)"] * 5}, "budget", "score", "method", lo="lo", hi="hi", ours="Ours (cheap)")
    D["consistency_grid"] = lambda: pk.consistency_grid({"metric": [m for m in ["Metric 1", "Metric 2", "Metric 3"] for _ in range(6)],
        "dataset": ["D1", "D1", "D1", "D2", "D2", "D2"] * 3, "method": M * 6, "value": list(rng.uniform(40, 70, 18))}, "metric", "dataset", "value", "method", ours="Ours")
    t = rng.uniform(0, 10, 60)
    D["fidelity_scatter"] = lambda: pk.fidelity_scatter({"true value": list(t) * 2, "estimate": list(t + rng.normal(0, 0.3, 60)) + list(t * 0.8 + rng.normal(0, 1, 60)),
        "method": ["Ours"] * 60 + ["Baseline"] * 60}, "true value", "estimate", method="method", ours="Ours")
    D["trend_lines"] = lambda: pk.trend_lines({"noise level": [0, .1, .2, .3, .4] * 2, "accuracy": [80, 78, 75, 71, 66, 80, 72, 61, 50, 41],
        "method": ["Ours"] * 5 + ["Baseline"] * 5}, "noise level", "accuracy", series="method", ours="Ours")
    n = np.array([1e6, 3e6, 1e7, 3e7, 1e8])
    D["scaling_loglog"] = lambda: pk.scaling_loglog({"parameters": list(n) * 2, "loss": list(5 * n ** -0.08) + list(5.4 * n ** -0.06),
        "family": ["Ours"] * 5 + ["Baseline"] * 5}, "parameters", "loss", series="family", extrapolate_to=1e9, ours="Ours")
    st = np.repeat(np.arange(0, 1000, 50), 3)
    D["training_curves"] = lambda: pk.training_curves({"step": list(st) * 2, "reward": list(1 - np.exp(-st / 300) + rng.normal(0, .04, len(st))) + list(0.8 * (1 - np.exp(-st / 400)) + rng.normal(0, .04, len(st))),
        "run": ["Ours"] * len(st) + ["Baseline"] * len(st), "seed": list(np.tile([0, 1, 2], len(st) // 3)) * 2}, "step", "reward", "run", seed="seed", ours="Ours")
    b = [1, 2, 4, 8, 16, 32]
    D["crossover"] = lambda: pk.crossover({"data size (k)": b * 2, "accuracy": [40, 52, 61, 67, 71, 73, 55, 60, 64, 66, 67, 68],
        "method": ["Large model"] * 6 + ["Small model"] * 6}, "data size (k)", "accuracy", "method", logx=True)
    D["optimum_sweep"] = lambda: pk.optimum_sweep({"temperature": [0.1, 0.3, 0.5, 0.7, 0.9, 1.1], "score": [60, 66, 70, 69, 64, 57]}, "temperature", "score")
    D["pareto"] = lambda: pk.pareto({"latency (ms)": [12, 30, 80, 200, 45, 15], "accuracy": [70, 74, 78, 80, 76, 77],
        "method": ["A", "B", "C", "D", "E", "Ours"]}, "latency (ms)", "accuracy", "method", ours="Ours", logx=True)
    s = [1, 2, 4, 8, 16, 32]
    D["budget_curve"] = lambda: pk.budget_curve({"sampling steps": s * 2, "quality": [20, 35, 48, 57, 62, 64, 45, 55, 60, 63, 64, 64.5],
        "method": ["Baseline"] * 6 + ["Ours"] * 6}, "sampling steps", "quality", "method", ours="Ours")
    D["ablation_delta"] = lambda: pk.ablation_delta({"variant": ["Full", "w/o component A", "w/o component B", "w/o loss C", "random init"],
        "score": [72, 65, 69.5, 71, 60]}, "variant", "score", full="Full")
    D["dose_response"] = lambda: pk.dose_response({"strength": [0, .5, 1, 1.5, 2] * 2, "effect": [0, .2, .45, .6, .7, 0, .02, .03, .02, .05],
        "condition": ["Target subspace"] * 5 + ["Random subspace"] * 5}, "strength", "effect", "condition", control_name="Random subspace")
    D["sensitivity_heatmap"] = lambda: pk.sensitivity_heatmap({"learning rate": [a for a in ["1e-4", "3e-4", "1e-3"] for _ in range(3)],
        "batch size": ["64", "128", "256"] * 3, "accuracy": [70, 71, 70.5, 72, 72.4, 71.9, 68, 69, 66]}, "learning rate", "batch size", "accuracy")
    D["transfer_matrix"] = lambda: pk.transfer_matrix({"train": [a for a in "ABC" for _ in range(3)], "test": list("ABC") * 3,
        "accuracy": [90, 62, 55, 60, 88, 58, 50, 57, 91]}, "train", "test", "accuracy")
    D["seed_spread"] = lambda: pk.seed_spread({"method": ["Baseline"] * 10 + ["Ours"] * 10, "score": list(rng.normal(60, 4, 10)) + list(rng.normal(64, 1, 10))}, "method", "score", ours="Ours")
    D["distribution_overlay"] = lambda: pk.distribution_overlay({"confidence": list(rng.beta(5, 2, 400)) + list(rng.beta(2, 3, 400)),
        "group": ["correct"] * 400 + ["wrong"] * 400}, "confidence", "group")
    x = rng.uniform(0, 1, 30)
    D["correlation_scatter"] = lambda: pk.correlation_scatter({"proxy score": x, "human rating": 2 + 3 * x + rng.normal(0, .35, 30)}, "proxy score", "human rating")
    nn = np.array([100, 300, 1000, 3000, 10000])
    D["theory_overlay"] = lambda: pk.theory_overlay({"n": nn, "error": 2 / np.sqrt(nn) * rng.uniform(.9, 1.1, 5), "se": 0.1 / np.sqrt(nn)}, "n", "error",
        theory=lambda v: 2 / np.sqrt(v), err="se", logx=True, logy=True, theory_label="bound 2/√n")
    return D


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "site" / "patterns")
    out.mkdir(parents=True, exist_ok=True)
    pk.style()
    for name, f in ex().items():
        r = f()
        fig = r if isinstance(r, plt.Figure) else r.figure
        fig.savefig(out / f"{name}.png", dpi=170); fig.savefig(out / f"{name}.svg")
        plt.close("all")
        print("ok", name)


if __name__ == "__main__":
    main()
