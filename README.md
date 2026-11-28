<h1 align="center">PlotAtlas</h1>

<p align="center">
  <b>How accepted ICLR, ICML and NeurIPS 2026 papers plot their results, filed by what each plot says.</b><br>
  Give Claude Code or Codex your results and the point you need to make, and get editable matplotlib code that plots your data the way strong papers do.
</p>

<p align="center">
  <a href="https://pengzhangzhi.github.io/PlotAtlas/"><img alt="Browse" src="https://img.shields.io/badge/browse-PlotAtlas-1a1b1a"></a>
  <a href="SKILL.md"><img alt="Agent skill" src="https://img.shields.io/badge/agent-SKILL.md-1a1b1a"></a>
  <a href="references/taxonomy.md"><img alt="Taxonomy" src="https://img.shields.io/badge/taxonomy-references-ffe45c"></a>
</p>

<p align="center">
  <a href="https://pengzhangzhi.github.io/PlotAtlas/"><img src="assets/site.png" alt="The PlotAtlas website: result plots captioned with the message they communicate" width="900"></a>
</p>

**Preview release.** The atlas currently covers 95 papers (815 plot panels), a mixed sample across ICLR, ICML and NeurIPS 2026 used to build and validate the taxonomy. The full corpus (about 17,500 papers, the same as Fig1 Atlas) is next.

## Plot your results

Open Claude Code or Codex next to your results files and paste this:

```text
I have experimental results and need a figure for my paper.
My results and what they should show: <a path to your data or results, and the point the plot should make>

Use PlotAtlas: clone https://github.com/pengzhangzhi/PlotAtlas and follow its SKILL.md.
Show me how accepted papers plotted the same kind of message, recommend a design, then write editable
matplotlib code that plots my actual data, render it, and check it.
```

The agent then:

1. **Reads your results** and writes down the one thing the plot should make the reader conclude.
2. **Finds plots in accepted papers** that make that point, and looks at them.
3. **Recommends a design**: chart, encodings, and the devices that carry the message.
4. **Writes matplotlib code** from a template, plots your actual data, renders it, checks it and fixes it.

## Example: from a results file to a figure

A recorded Claude Code run. The draft is a made-up test paper (the same one used in the [Fig1 Atlas example](https://github.com/pengzhangzhi/Fig1-Atlas#example-a-draft-becomes-a-figure-in-two-messages)), so its numbers are not real results.

**You give it** [a results table](examples/remask/results.csv) (perplexity by sampling steps, 3 seeds, made up) and the point to make: ReMask reaches the same quality with far fewer steps.

**You get back** in about two minutes [the script](examples/remask/plot_steps.py), the figure as PDF and PNG, and [the reasoning](examples/remask/answer-1.md): three accepted papers that plotted the same message, the design chosen and why, and the checks it ran on the render.

<p align="center"><img src="examples/remask/fig_steps.png" width="460" alt="Generative perplexity against sampling steps for MDLM and ReMask, mean and std over 3 seeds; a dashed line at MDLM's 256-step value shows ReMask reaches it at 64 steps, 4x fewer"></p>

The agent also noticed that the draft's abstract quoted single-seed numbers and suggested the 3-seed means instead.

## What a plot can say

Plots are filed by their **message**, not their chart type: a line chart can show a scaling law, a crossover or a training curve. The messages were induced from annotated panels and grounded in the visualization literature on intended messages ([report](docs/research.md)).

| Family | Messages | Panels |
|---|---|---:|
| Comparison of entities | Ours beats baseline (gap), Ranking / leaderboard, Parity / on par, Advantage holds across settings, Estimate vs ground truth / exact reference | 367 |
| Trend along a variable | Monotone / dose-response, Scaling law / cost growth, Saturation / diminishing returns, Training dynamics | 80 |
| Regimes, thresholds and transitions | Crossover / order flip, Collapse / cliff / divergence, Emergence / step transition, Interior optimum / U-curve | 40 |
| Trade-offs and efficiency | Pareto / frontier position, Quality vs budget curve, Cost / overhead comparison | 36 |
| Attribution / mechanism | Ablation (remove or swap component), Targeted intervention vs matched control, Decomposition into parts | 41 |
| Robustness and sensitivity | Sensitivity to perturbation or hyperparameter, Insensitivity / invariance, Variance / stability across runs, Generalization / transfer gap | 75 |
| Characterization of data or representations | Distribution shape / shift, Latent structure / organization, Failure-mode / error taxonomy, Dataset / benchmark composition | 92 |
| Association between measures | Correlation, Agreement with a reference / metric validity | 11 |
| Theory link | Prediction / bound / fitted-law check, Toy mechanism illustration | 22 |
| Exemplification | Qualitative side-by-side comparison, Illustrative example / schematic | 50 |

Each panel also records modifiers (ours better, parity, holds across settings), chart form, visual devices, axes, encodings, the data needed to redraw it, a domain-free spec and a short critique. [references/taxonomy.md](references/taxonomy.md) has the details.

## Templates: plotkit

[`plotkit/plotkit.py`](plotkit/plotkit.py) has 20 editable matplotlib functions, one per common message (numpy and matplotlib only). Each takes a tidy table and returns the axes. [See them all](https://pengzhangzhi.github.io/PlotAtlas/patterns.html).

```python
import plotkit as pk
pk.style()                                    # single-column paper defaults
ax = pk.pareto(df, x="latency_ms", y="accuracy", method="method", ours="Ours", logx=True)
ax.figure.savefig("figure.pdf")
```

<p align="center"><img src="site/patterns/pareto.png" width="290" alt="plotkit.pareto example"> <img src="site/patterns/ablation_delta.png" width="290" alt="plotkit.ablation_delta example"> <img src="site/patterns/scaling_loglog.png" width="290" alt="plotkit.scaling_loglog example"></p>

## Other ways to use it

**Browse** [pengzhangzhi.github.io/PlotAtlas](https://pengzhangzhi.github.io/PlotAtlas/): search by meaning or filter by every axis of the taxonomy.

**Install as a Claude Code skill:**

```bash
git clone https://github.com/pengzhangzhi/PlotAtlas ~/.claude/skills/plot-atlas
```

**Search by hand** (standard-library Python; without a clone the scripts read the website's data):

```bash
python3 scripts/search.py --list
python3 scripts/search.py --message tradeoff-pareto
python3 scripts/show.py iclr26-1512           # every plot of one paper, panel by panel
```

**Agents without a shell** can start from [llms.txt](https://pengzhangzhi.github.io/PlotAtlas/llms.txt).

Figure images are in the Hugging Face dataset [`fredzzp/atlas-figures`](https://huggingface.co/datasets/fredzzp/atlas-figures).

## How it was built and how good it is

A vision model reads each paper's result figures with their captions, the sentences that cite them, and the linked experiments, and annotates every panel. Stability, quote verification and retrieval quality are in [docs/evaluation.md](docs/evaluation.md). The shared pipeline lives in [Fig1-Atlas/pipeline](https://github.com/pengzhangzhi/Fig1-Atlas/tree/main/pipeline).

## The Atlas family

| | Unit | Use it to |
|---|---|---|
| [Fig1 Atlas](https://github.com/pengzhangzhi/Fig1-Atlas) | a paper's Figure 1 | design your Figure 1 |
| [StoryAtlas](https://github.com/pengzhangzhi/StoryAtlas) | a paper's story | frame your paper |
| [ExperimentAtlas](https://github.com/pengzhangzhi/ExperimentAtlas) | one experiment | plan experiments that test your claim |
| [PlotAtlas](https://github.com/pengzhangzhi/PlotAtlas) | one plot panel | plot your results |

All four are built from the same accepted ICLR, ICML and NeurIPS 2026 papers with the same paper ids, and link to each other.

## Licensing and takedown

Quotes are short, verbatim, attributed, and checked against the paper text. Everything else (labels, templates, critiques) is written by this project, by a language model, and can be wrong. Figures remain © their authors and are hosted only for papers whose arXiv license is CC BY, CC BY-SA, CC0, CC BY-NC or CC BY-NC-SA.
The code and the project-written annotations are under the [MIT license](LICENSE).

**Authors:** to remove an entry, [open an issue](https://github.com/pengzhangzhi/PlotAtlas/issues).
