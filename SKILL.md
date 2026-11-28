---
name: plot-atlas
description: Plot ML experiment results for a paper. Finds result plots in accepted ICLR, ICML and NeurIPS 2026 papers that communicate the same message (scaling, Pareto trade-off, ablation, crossover, robustness, ...), recommends a design, and writes editable matplotlib code from the plotkit templates that plots the user's actual data, then renders and checks it. Use when the user asks how to visualize or plot results, make a results figure, or improve an existing plot.
---

# PlotAtlas: plot results by what they need to say

Every plot panel in the atlas is annotated with its **message** (what the reader should conclude, e.g.
`tradeoff-pareto`, `attribute-ablation`, `regime-crossover`), **modifiers** (ours better, parity, holds across
settings), chart form, visual devices (log axis, highlighted method, reference line), axes, encodings, the data it
needs, a domain-free Vega-Lite-like spec, and a short critique. `plotkit/plotkit.py` has one editable matplotlib
function per common message (numpy + matplotlib only); `references/patterns.json` maps messages to functions.

All commands run from the repo root with `python3`; without a clone the scripts fall back to the website's data.

## Workflow

1. **Read the results and decide the message.** Load the user's data (CSV, JSON, logs, a table in the draft).
   Write the one sentence the plot must make the reader conclude, and pick 1-2 message labels
   (`python3 scripts/search.py --list` shows them with decision rules). Never invent or alter numbers.

2. **Find examples.**
   ```bash
   python3 scripts/search.py --message tradeoff-pareto --limit 15
   python3 scripts/search.py --message attribute-ablation --modifier ours-better --q "loss terms"
   python3 scripts/search.py --q "accuracy against number of sampling steps"     # by meaning
   ```
   `python3 scripts/show.py <paper id>` prints every plot of a paper with its spec, encoding and critique. Look at
   images when available: they are at `https://huggingface.co/datasets/fredzzp/atlas-figures/resolve/main/figs/<paper id>/fig<n>.png`.

3. **Recommend a design.** Chart form, what goes on x and y (log or linear), what color encodes (reserve one color
   for the user's method), which devices carry the message (better-direction arrow, reference line, fitted curve,
   error bands), and the panel layout. Point to 2-3 example plots and say what each does well.

4. **Write the code.** Start from the plotkit function named in the example (`plotkit` field), copy it into the
   user's project, and adapt it to their data: tidy columns, their labels and units, their method name. Use
   `plotkit.style()` for paper sizes (3.4 in single column; pass `width_in=7` for full width). Save PDF and PNG.

5. **Render and check.** Run the code, look at the PNG, and fix: overlapping labels, unreadable fonts at print
   size, legends covering data, misleading axes (truncated bars, unlabeled log scales), colors that do not survive
   greyscale. Show uncertainty when the data has it. Then hand over the script and the figure.

## Notes
- Messages, specs and critiques were written by a model; quoted takeaways are verbatim from the papers.
- Images are hosted only for openly licensed papers. Borrow designs, not artwork.
- Related skills: ExperimentAtlas (what to run), StoryAtlas (framing), Fig1 Atlas (Figure 1).
