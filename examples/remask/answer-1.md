I've made the figure and the script that draws it. It plots your actual numbers, which back up the claim: ReMask at 64 steps has lower generative perplexity than MDLM at 256 steps.

![fig](fig_steps.png)

## What accepted papers did for this kind of result
PlotAtlas files this as a "quality vs. budget" comparison where your method wins. The three closest examples:

- **ICLR 2026, Partition Generative Modeling, Fig. 1 right** (`iclr26-4942`): the closest match, also generative perplexity on OpenWebText against MDLM. It puts the budget on a log x-axis, draws one curve per method, and keeps the y-axis linear, so the reader sees the whole curve shift. The atlas notes it never says which step count each point is. Your x-axis is the step count, so that problem doesn't come up.
- **ICML 2026, PPDL, Fig. 6** (`icml26-0342`): the mean over 3 runs with a ±1 std band. This is the same seed setup as yours, and it's the standard way to show spread.
- **ICLR 2026, `iclr26-4047` Fig. 4**: says directly that the method matches the baseline's quality at a fraction of the budget. The caption carries the claim and the plot backs it up.

## Design I chose
- **x-axis:** sampling steps on a log-2 scale, labelled 16 to 256, so the points are evenly spaced. **y-axis:** generative perplexity, linear, starting at 20 and marked ↓ (lower is better).
- **Colour:** red is reserved for ReMask and MDLM is blue. The two methods also use different marker shapes (circle and square), so they stay distinguishable in greyscale.
- **Seeds:** each line is the mean of the 3 seeds, with a ±1 std band and the individual seed values as faint dots. The spread is small (std 0.15 to 0.95), so the bands are thin.
- **The main point:** a dashed line marks MDLM's 256-step perplexity (31.2). An arrow runs along it to 64 steps, labelled "4× fewer steps", where ReMask's 3-seed mean is 28.4.

## Checks
I rendered it at single-column width (3.4 in) and looked at the result. On the first two renders the reference-line label ran into the ReMask curve, so I moved it. In the final version nothing overlaps, the legend doesn't cover any data, and the smallest text is 7 pt. The script also refuses to draw the "4×" label unless ReMask at 64 steps really does beat MDLM at 256.

## Things to check in your draft
1. **The abstract's numbers come from one seed.** "42.1 → 27.8 at 64 steps" are the seed-0 values. The 3-seed means are **41.8 ± 0.8 → 28.4 ± 0.7**. I'd use the means so the text matches the figure.
2. **The 4× saving shows up twice.** ReMask at 32 steps (33.1) also beats MDLM at 128 steps (35.6). That's worth a sentence in the caption.
3. **Steps vs. compute.** The draft says the budget schedule keeps the total number of network evaluations equal to MDLM's. If that's true, steps here measure compute, and you can call it a 4× reduction in compute, not just in steps. If ReMask uses more network evaluations per step, the x-axis should say so.

Suggested caption: *"Generative perplexity on OpenWebText against sampling steps (mean ± std over 3 seeds). ReMask with 64 steps beats MDLM with 256 steps, a 4× reduction in steps."*

## Files
In `ex_plot/`:
- `plot_steps.py`: the script. Labels, colours, the reference step count and the width are set at the top; for a full-width figure, change `WIDTH_IN = 7.0`. Run it with `python3 plot_steps.py results.csv`.
- `fig_steps.pdf`, `fig_steps.png`