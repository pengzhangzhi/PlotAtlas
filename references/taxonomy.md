# Plot messages

Taxonomy version v1. Source: v0 (Elzer/Carberry intended messages, FT Visual Vocabulary, Amar tasks) revised with taxonomy discovery on 500 panels (discovery_plot.json).

Counts are over the current 815 plot panels. Labels are multi-label where noted; the first label is primary.

## How it changed from the literature-only draft (v0)

- message labels rewritten from 500 annotated panels; added fidelity-to-truth, regime-optimum, cost-advantage, generalization-gap, dataset-composition, qualitative-comparison vs illustration
- consistency and parity are also modifiers, not only messages (they qualify a comparison)
- explicit decision rules for entity count and reference type, after annotators split identical panels between gap and ranking

## What the plot says (`message`)

What should the reader conclude from this panel? One primary message, optionally one secondary. Decision rules: 4 or fewer compared entities = superiority gap, 5 or more = ranking; a reference from data or an oracle = fidelity-to-truth, from theory = prediction-match, from humans = agreement.

### Comparison of entities

**Ours beats baseline (gap)** (`compare-superiority-gap`, 152). One entity, usually the proposed method, is clearly better than one or a few baselines, and the size of the gap is the message.
  Use if: There are two to four entities, one is highlighted, and the takeaway is 'X is better than Y by a margin'. Not if: Use compare-ranking for a full ordering of many entities, and compare-consistency when the point is that the win repeats across facets or datasets.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f4a) (ICLR 2026): The PipelineRL curve (green) reaches the common plateau at far less compute than the two PPO off-policy variants, which converge toward a similar asymptote.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f5a) (ICLR 2026): CISPO and GSPO curves track each other and keep rising toward ~0.59, while DAPO flattens near 0.52.

**Ranking / leaderboard** (`compare-ranking`, 53). Many entities are ordered on a metric so the reader reads off the order, the top entity and the spread.
  Use if: There are five or more entities, or sorted bars or tables, and the reader cares about the full order or the top-k. Not if: Use compare-superiority-gap when only ours-versus-rest matters, and compare-consistency when the order is shown to repeat across settings.
  - [Seeing Through the Brain: New Insights from Decoding Visual Stimuli with fMRI](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-0728#f7) (ICLR 2026): Keywords containing 'spatial' take nearly all of the top ranks, and the newly generated words (orange) score above most of the initial words (gray).
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f2) (ICLR 2026): ScaleRL rises fastest and plateaus highest, MiniMax catches up toward a similar asymptote, and the other recipes plateau lower. Some curves cross, and DeepSeek's later points fall below its extrapolation.

**Parity / on par** (`compare-parity`, 26). Two or more entities are shown to perform about the same, often to argue that a cheaper method loses nothing.
  Use if: The curves or bars overlap, and the stated claim is 'comparable', 'on par' or 'no significant difference'. Not if: Use robustness-insensitivity when the overlapping entities are settings of one knob rather than competing methods.
  - [Overthinking Reduction with Decoupled Rewards and Curriculum Data Scheduling](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4047#f3c) (ICLR 2026): Dashed (Our) and solid (Base) curves nearly overlap for each benchmark across K, with small gaps at low K on AIME2025.
  - [Overthinking Reduction with Decoupled Rewards and Curriculum Data Scheduling](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4047#f8c) (ICLR 2026): Dashed and solid curves nearly coincide for all three datasets, with small deviations at high K.

**Advantage holds across settings** (`compare-consistency`, 76). The same comparative result, such as ours being best or a fixed ordering, repeats across datasets, models, metrics or difficulty levels.
  Use if: The panel is faceted or grouped over settings, and the claim uses 'consistently', 'across all' or 'trends are consistent'. Not if: Use compare-superiority-gap when there is a single setting, and robustness-sensitivity when settings are levels of a perturbation and the point is how much the metric degrades.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f11) (ICLR 2026): Code, math, and math-only curves each follow a sigmoid fit, and the extended × points sit on the dotted extrapolations. Asymptotes are similar (0.595-0.615) and the code curve rises more slowly.
  - [Mastering Sparse CUDA Generation through Pretrained Models and Deep Reinforcement Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2747#f3a) (ICLR 2026): SparseRL (red) generally has the highest median GFLOPS in most nnz bins, and performance for all methods rises with nnz. In the 7.3-7.9 bin the boxes are wide and overlap, and in 7.9-8.5 cuSPARSE is close to SparseRL.

**Estimate vs ground truth / exact reference** (`compare-fidelity-to-truth`, 60). Estimates from each method are plotted against a ground-truth, exact or oracle reference, either directly or as an error ratio, so the reader sees which method is closest.
  Use if: There is a truth, exact, oracle or reference-posterior curve, or the y-axis is error or ratio to the truth. Not if: Use theory-prediction-match when the reference is a theoretical prediction or fitted law rather than ground-truth data.
  - [Learning Biophysical Models of Large-Scale Multineuronal Data To Enable Precise Neurostimulation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-0518#f4) (ICML 2026): Points follow the y=x diagonal at large values but spread widely and flatten at small amplitudes. Velocity and thresholds are closer to the diagonal with a few outliers.
  - [Distribution Transformers: Fast Approximate Bayesian Inference With On-The-Fly Prior Adaptation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3973#f1) (ICML 2026): The 1- and 2-component curves visibly miss the peak, while the 5- and 20-component curves lie on top of the exact density.

### Trend along a variable

**Monotone / dose-response** (`trend-monotone`, 31). The metric rises or falls steadily with x, for example error growing with difficulty or task complexity.
  Use if: The claim is of the form 'more X gives more or less Y', with no special point on the curve. Not if: Use trend-scaling when the axes are log-log or compute/size with a power-law reading, and regime-failure-onset when there is a sharp cliff.
  - [InfoTok: Adaptive Discrete Video Tokenizer via Information-Theoretic Compression](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1692#f3) (ICLR 2026): As the rate setting drops from 0.81 to 0.31, the frames lose fine detail but keep the overall structure. PSNR and BPP16 both fall (for example 28.24 to 25.86 PSNR and 0.75 to 0.35 BPP16 in the left clip).
  - [InfoTok: Adaptive Discrete Video Tokenizer via Information-Theoretic Compression](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1692#f6) (ICLR 2026): The usage bar shrinks across frames (65%, 50%, 29%, 17%) and the white (kept) region of the mask thins from a large area to scattered pixels, while the reconstructions still look like the originals.

**Scaling law / cost growth** (`trend-scaling`, 17). A metric or cost is plotted against scale (nodes, compute, memory length, dimension), usually on log axes, to show its growth rate.
  Use if: The x-axis is a scale variable, log axes or power-law fits are used, and the claim is about the growth rate. Not if: Use regime-crossover when two scaling curves swap order and the swap point is the message.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f1a) (ICLR 2026): Sigmoid fits to early points continue as dotted extrapolations that pass through the later × markers for both the 8B dense and 17Bx16 MoE models, with the MoE curve above the dense one.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f1b) (ICLR 2026): Both models' AIME-24 pass rates rise noisily with compute, with the MoE consistently above the dense 8B.

**Saturation / diminishing returns** (`trend-saturation`, 7). Gains flatten as x grows, so extra budget, attempts or data stop helping.
  Use if: A plateau or shrinking increments is the stated point. Not if: Use tradeoff-budget-curve when cost and quality are plotted together to choose an operating point.
  - [Mixture-of-Experts Can Surpass Dense LLMs Under Strictly Equal Resource](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4363#f2a) (ICLR 2026): BPC drops steeply at low compute and then flattens as compute increases at fixed D.
  - [Incentivizing Truthfulness and Collaborative Fairness in Bayesian Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3678#f9c) (ICML 2026): All values drop sharply from |Dp| of 0 to 60, then flatten. T stays slightly on top.

**Training dynamics** (`trend-training-dynamics`, 25). Quantities are plotted over training steps or generations to show how a run behaves (stable, converging, co-moving metrics).
  Use if: The x-axis is steps, epochs or generations, the point is the behaviour of the run itself, and there is no head-to-head method claim. Not if: Use compare-superiority-gap when training curves are used mainly to show that ours ends above a baseline.
  - [InfoTok: Adaptive Discrete Video Tokenizer via Information-Theoretic Compression](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1692#f5) (ICLR 2026): The green Token Usage bar is lowest in the static start and end frames (about 29-38%), peaks at 60% at Frame 120 when the camera moves, and falls to 29-30% once the scene settles. The reconstructions stay close to the originals, with white (kept) mask regions concentrated on complex areas.
  - [Mastering Sparse CUDA Generation through Pretrained Models and Deep Reinforcement Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2747#f6a) (ICLR 2026): Value loss rises early to about 0.75, then falls and levels off near 0.05, with test slightly above train and noisier.

### Regimes, thresholds and transitions

**Crossover / order flip** (`regime-crossover`, 10). Two or more curves swap their ordering at some x, so which option is best depends on the regime.
  Use if: The curves intersect and the claim is 'A is better below x*, B above'. Not if: Use compare-superiority-gap when one curve dominates everywhere.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f9a) (ICLR 2026): The 14k curve rises quickly and plateaus near 0.61, while the 34k curve starts lower, then crosses it and extrapolates to about 0.65.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f9b) (ICLR 2026): On AIME-24 the 14k run leads early, the 34k run overtakes it at about 16k GPU hours, and 34k ends higher.

**Collapse / cliff / divergence** (`regime-failure-onset`, 8). Performance breaks down sharply beyond a threshold or after some time (blow-up, cliff, collapse).
  Use if: There is an abrupt drop or explosion and the claim names a failure. Not if: Use characterize-failure-mode for a static breakdown of failure types with no threshold along x, and robustness-generalization-gap for seen-versus-unseen collapse.
  - [Perception-Aware Policy Optimization for Multimodal Reasoning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-3900#f4dapo-7b) (ICLR 2026): The DAPO-7B curve peaks near step 140 and then drops sharply, while PAPO keeps rising to the end.
  - [Perception-Aware Policy Optimization for Multimodal Reasoning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-3900#f11a) (ICLR 2026): The collapsed run's reward falls after about step 140, while the no-collapse run keeps rising.

**Emergence / step transition** (`regime-emergence`, 5). A property appears suddenly, as a step, jump or onset layer, instead of growing smoothly.
  Use if: There is a staircase or jump and the claim is 'emerges' or 'identifies at step k'. Not if: Use regime-failure-onset when the jump is a degradation.
  - [Strong Helps Weak: Directional Cross-Modal Alignment Transfer in Multi-modal LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=neurips26-2955#f3) (NeurIPS 2026): Correlation is erratic and often negative or low in the early layers, becomes high (about 0.8–0.95) for every pair after about layer 19, and then some pairs drop sharply in the last layers.
  - [Unlearning Isn't Invisible: Detecting Unlearning Traces in LLMs from Model Outputs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-3274#f4d) (ICLR 2026): The Original distribution is a very narrow spike at about 0 and the RMU distribution is a slightly broader peak, so there is a shift in spread. The scale makes it hard to read.

**Interior optimum / U-curve** (`regime-optimum`, 17). A sweep has a best interior value, such as a U-shaped loss or a peak at r*.
  Use if: There is a U or inverted-U and the claim names an optimal setting. Not if: Use robustness-sensitivity when the sweep is shown to justify a hyperparameter range rather than to identify an optimum.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f4b) (ICLR 2026): The k=8 and k=4 curves nearly overlap at A=0.52, while k=12 plateaus lower at A=0.49.
  - [Mastering Sparse CUDA Generation through Pretrained Models and Deep Reinforcement Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2747#f8) (ICLR 2026): For each matrix, speed peaks at an interior shared-memory size (about 24-36 KB) and then falls beyond the 48 KB threshold line.

### Trade-offs and efficiency

**Pareto / frontier position** (`tradeoff-pareto`, 14). Methods are placed in a cost-versus-quality plane and ours sits on or beyond the frontier, in the 'good corner'.
  Use if: It is a scatter or bubble of methods on two competing axes, and the claim is 'best of both' or 'Pareto-optimal'. Not if: Use tradeoff-budget-curve when a single method is swept over a budget.
  - [Reasoning as Representation: Rethinking Visual Reinforcement Learning in Image Quality Assessment](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1185#f1) (ICLR 2026): RALI is a tiny red bubble at the top-right, touching the large Q-Insight bubble, so it matches the accuracy of the largest models at a fraction of the size.
  - [Overthinking Reduction with Decoupled Rewards and Curriculum Data Scheduling](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4047#f3b) (ICLR 2026): Our method sits alone in the top-left corner, with the highest PNRP and the fewest tokens. The base model is at far bottom-right.

**Quality vs budget curve** (`tradeoff-budget-curve`, 16). Quality is plotted against a swept budget (rate, max length, steps, sparsity), often with a paired cost panel, to show where a method sits.
  Use if: The x-axis is a resource knob, and the claim is 'better quality at every budget' or 'flat until a knee'. Not if: Use trend-saturation when no efficiency comparison is intended.
  - [Overthinking Reduction with Decoupled Rewards and Curriculum Data Scheduling](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4047#f4a) (ICLR 2026): Our Pass@1 is far above Base at small limits and converges at large limits. Our average tokens flatten near 5K while Base keeps rising to about 16K.
  - [Overthinking Reduction with Decoupled Rewards and Curriculum Data Scheduling](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4047#f8a) (ICLR 2026): Our Pass@1 is above Base at low limits and matches it at 32768, with far fewer tokens.

**Cost / overhead comparison** (`tradeoff-cost-advantage`, 6). Bars or lines show that ours uses far less compute or memory than a competitor, with no quality axis.
  Use if: Only the cost is shown and the claim is about efficiency. Not if: Use trend-scaling when growth with size is the emphasis.
  - [Reasoning as Representation: Rethinking Visual Reinforcement Learning in Image Quality Assessment](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1185#f6) (ICLR 2026): Q-Insight's time and memory grow steeply with batch size (23 s and 28 GB at 64). RALI's stay near the bottom (1.0 s and 4.8 GB at 64).
  - [InfoTok: Adaptive Discrete Video Tokenizer via Information-Theoretic Compression](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1692#f4g) (ICLR 2026): ElasticTok's overhead bar (11.00) towers over the two InfoTok bars (1.00 each), so ElasticTok needs 11x the extra evaluations.

### Attribution / mechanism

**Ablation (remove or swap component)** (`attribute-ablation`, 33). The full system is compared with variants that lack or replace a component, to show that the component matters.
  Use if: Variants are named 'w/o X', 'LOO' or 'fix vs default', or are before/after a processing step. Not if: Use attribute-intervention when there is a matched control and a dose knob.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f5b) (ICLR 2026): The FP32 curve keeps climbing past 0.58 while the default flattens near 0.52. They overlap early, and default is slightly ahead at low compute.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f6a) (ICLR 2026): The effective-batch curve lies above the plain batch curve and plateaus at 0.54 vs 0.52, while the plain batch curve fits as slightly steeper (B 4.55 vs 2.68).

**Targeted intervention vs matched control** (`attribute-intervention`, 2). A specific internal component is amplified or removed, often at graded strength, against random or energy-matched controls to establish causal relevance.
  Use if: There are control conditions, an α or γ strength axis, or removal from a mechanistic analysis. Not if: Use attribute-ablation for an architecture or recipe component removed without a matched control.
  - [AMUSE: Anytime Muon with Stable Gradient Evaluation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=neurips26-3817#f9) (NeurIPS 2026): After the dotted line at step 500, large γ (bulk) with small α gives the fastest loss decrease, and large α gives a slow, noisy loss.
  - [D-CORE: Incentivizing Task Decomposition in Large Reasoning Models for Complex Tool Use](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-5949#f3d) (ICML 2026): Hatched manual-decomposition bars are higher than vanilla for all four models (e.g., 38.0→49.5, 48.0→60.0).

**Decomposition into parts** (`attribute-decomposition`, 6). A total (runtime, score, competency profile) is split into components to show which part dominates.
  Use if: It shows stacked parts that sum to a whole, or a per-component profile of one total. Not if: Use characterize-failure-mode when the parts are error categories.
  - [Towards the Explainability of Temporal Graph Networks via Memory Backtracking and Topological Attribution](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-5763#f8) (ICML 2026): Total time grows steeply, roughly exponentially, with tree depth, and at depth 10 the memory time (red) or event-selection time (teal) dominates while topology time is negligible. The dominant part differs by dataset.
  - [Grounding or Guessing? Visual Signals for Detecting Hallucinations in Sign Language Translation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-3223#f6) (ICLR 2026): The content tokens (freundlich, wird, im, nord) have tall bars and high sigmoid values in orange regions, while the gray tokens have near-zero or negative margins.

### Robustness and sensitivity

**Sensitivity to perturbation or hyperparameter** (`robustness-sensitivity`, 33). The metric degrades or changes noticeably as a perturbation or hyperparameter varies.
  Use if: It is a sweep, or a reference-versus-perturbed overlay, and the claim is 'degrades', 'depends on' or 'chosen setting'. Not if: Use robustness-insensitivity when the claim is 'unchanged'.
  - [Incentivizing Truthfulness and Collaborative Fairness in Bayesian Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3678#f7a) (ICML 2026): T leads at zero noise, all curves decline, and S overtakes T at high noise.
  - [Incentivizing Truthfulness and Collaborative Fairness in Bayesian Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3678#f7c) (ICML 2026): N overtakes T at about 0.15 noise and D collapses.

**Insensitivity / invariance** (`robustness-insensitivity`, 19). Results barely change across settings of a knob, so the method or conclusion is robust.
  Use if: There are overlapping curves or bars across levels of one factor, with claims like 'remains comparable' or 'tracks the original'. Not if: Use compare-parity when the overlapping entities are different methods.
  - [High-dimensional Analysis of Synthetic Data Selection](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2940#f1a) (ICLR 2026): Three horizontal, flat curves at distinct levels (about 0.33, 0.45 and 0.75) show that excess risk does not change with cosine similarity, and the empirical dots sit on the theory lines.
  - [Incentivizing Truthfulness and Collaborative Fairness in Bayesian Learning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3678#f8a) (ICML 2026): T is highest and values fall with the fraction, so T remains best under a distribution shift in the validation set.

**Variance / stability across runs** (`robustness-variance`, 8). Spread across seeds, checkpoints or test sets is the message (a tight method versus a noisy one, or an error margin).
  Use if: It is a strip, violin or replicate overlay, and the claim is about variance or stability. Not if: Use compare-superiority-gap when only means matter.
  - [The Art of Scaling Reinforcement Learning Compute for LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1322#f8a) (ICLR 2026): Three independent runs overlap almost exactly with nearly identical curves, and the fitted A varies from 0.595 to 0.610.
  - [Noise-Adaptive Diffusion Sampling for Inverse Problems Without Task-Specific Tuning](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2982#f3) (ICLR 2026): The error maps look similar for DPS and ours, with DAPS noisier. In the std maps, ours is much paler, DPS has visible blobs (circled in red) and DAPS is uniformly dark blue.

**Generalization / transfer gap** (`robustness-generalization-gap`, 15). Performance on seen or source conditions is contrasted with unseen or target conditions, often as a train-by-eval or source-by-target matrix with a strong diagonal.
  Use if: There are seen/unseen curves or a diagonal-dominant transfer heatmap. Not if: Use characterize-structure when the heatmap encodes similarity rather than transfer performance.
  - [Optimal Transport under Group Fairness Constraints](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-5910#f4right) (ICML 2026): Test fairness loss for the learned costs is close to the dashed train level (the gap is larger for MLP) and about two orders of magnitude below vanilla OT.
  - [Towards a Universal Causal Reasoner](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=neurips26-3264#f5left) (NeurIPS 2026): Single-form training peaks on its own form (the diagonal), and the Diverse row is highest or tied in every column, with only a modest gain on NL.

### Characterization of data or representations

**Distribution shape / shift** (`characterize-distribution`, 34). It shows a histogram, density or binned distribution of a quantity, or the overlap or shift between groups' distributions.
  Use if: The form is a histogram, KDE, violin or binned shares, and the claim is about skew, modes, separation or overlap. Not if: Use characterize-dataset-composition for descriptive benchmark statistics (sizes, shares) meant only to document the dataset.
  - [HELIX: Hybrid Encoding with Learnable Identity and Cross-dimensional Synthesis for Time Series Imputation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-1621#f7) (ICML 2026): The within-group box sits above zero with a higher median than the between-group box, which is centered near zero, but the two distributions overlap heavily and both have wide ranges.
  - [OpenWhistle: A Large-Scale Longitudinal Dataset and Benchmark of Bottlenose Dolphin Vocalizations](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=neurips26-5220#f2b) (NeurIPS 2026): Recording hours concentrate between about 06:00 and 18:00 UTC, within the green human-interaction window and around the feeding times.

**Latent structure / organization** (`characterize-structure`, 28). Clusters, blocks, spectra, subspaces or trajectories in a representation reveal an organizing structure.
  Use if: It is an embedding, block heatmap, eigen-spectrum, dendrogram or latent trajectory, and the claim is 'separable', 'block structure', 'outliers' or 'shared core'. Not if: Use association-agreement when the structure is explicitly matched against an external reference such as geography.
  - [Reasoning as Representation: Rethinking Visual Reinforcement Learning in Image Quality Assessment](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1185#f4left) (ICLR 2026): KonIQ (blue) and SPAQ (orange) form two largely separate clusters in visual-token space.
  - [Reasoning as Representation: Rethinking Visual Reinforcement Learning in Image Quality Assessment](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1185#f4right) (ICLR 2026): KonIQ and SPAQ points are heavily interleaved in reasoning-text space, so the domain gap shrinks. Some small single-dataset clusters remain.

**Failure-mode / error taxonomy** (`characterize-failure-mode`, 16). It shows which kinds of errors occur and how often, or which conditions models fail on.
  Use if: There are error categories, confusion matrices, or condition-wise weakness bars (for example symbolic vs NL, naive vs non-naive). Not if: Use regime-failure-onset when failure depends on a threshold along a continuous x.
  - [Overthinking Reduction with Decoupled Rewards and Curriculum Data Scheduling](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-4047#f4b) (ICLR 2026): Self-correction words (Wait, But) and conclusion words (So) are much less frequent for Our than Base. Exploration and context words barely change.
  - [CIRBench: Evaluating Large Language Models as LLVM IR Optimizers](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-1366#f5) (ICML 2026): Accuracy is high (yellow) for the early columns and falls to near zero (dark blue) for the last columns, and every model shows the same pattern. Grok and Deepseek also have mid-range dips. Column labels are unreadable, so the pass names cannot be read from the image.

**Dataset / benchmark composition** (`characterize-dataset-composition`, 14). Descriptive statistics document a new dataset or benchmark: shares, counts, coverage over time, lengths.
  Use if: It is a pie, donut, count bar or cumulative-growth plot in a dataset section, with no hypothesis tested. Not if: Use characterize-distribution when the distribution is evidence for a scientific claim.
  - [CIRBench: Evaluating Large Language Models as LLVM IR Optimizers](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-1366#f3) (ICML 2026): Repair and Transform are almost evenly split between Easy, Medium and Hard. Refactor shifts toward Hard (50/70/80), and Analysis is roughly balanced (35/34/31). Transform has the most instances (300 in total).
  - [OpenWhistle: A Large-Scale Longitudinal Dataset and Benchmark of Bottlenose Dolphin Vocalizations](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=neurips26-5220#f2a) (NeurIPS 2026): Cumulative recording hours grow to 6,272 h, with a plateau in the second half of 2023 and a step-down in dolphin count from 5 to 3 early on.

### Association between measures

**Correlation** (`association-correlation`, 9). Scatter with a fit, or a correlation matrix, quantifying how strongly two measures move together.
  Use if: It shows r or ρ, a fit line, or a correlation heatmap between metrics. Not if: Use association-agreement when one side is a trusted reference that the other should reproduce.
  - [HELIX: Hybrid Encoding with Learnable Identity and Cross-dimensional Synthesis for Time Series Imputation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-1621#f2b) (ICML 2026): Embedding similarity falls roughly linearly as geographic distance grows, with a moderate negative correlation and a wide scatter around the fit.
  - [Strong Helps Weak: Directional Cross-Modal Alignment Transfer in Multi-modal LLMs](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=neurips26-2955#f2) (NeurIPS 2026): In all four panels, checkpoints with higher Alignment have higher benchmark accuracy along a dashed purple fit line, with r and ρ printed in each panel, and many merged checkpoints fall below the red dotted original-model line.

**Agreement with a reference / metric validity** (`association-agreement`, 2). A learned or automatic quantity is shown to match, or mis-match, a reference such as geography, human judgment or detector labels.
  Use if: It shows split-triangle or overlay against a reference, a detector confusion matrix, or a metric-versus-perception check. Not if: Use compare-fidelity-to-truth when several estimators compete to match the truth.
  - [HELIX: Hybrid Encoding with Learnable Identity and Cross-dimensional Synthesis for Time Series Imputation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-1621#f2a) (ICML 2026): Strong learned connections (red, thick) concentrate between stations that sit close together in the dense urban cluster, while long-range links are weak and blue.
  - [HELIX: Hybrid Encoding with Learnable Identity and Cross-dimensional Synthesis for Time Series Imputation](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-1621#f2c) (ICML 2026): The upper (learned) and lower (geographic) triangles show broadly similar hot-spot patterns, for example DS-NZ/WS/TT/GY, so learned similarity mirrors geographic proximity.

### Theory link

**Prediction / bound / fitted-law check** (`theory-prediction-match`, 12). Empirical points are overlaid on a theoretical curve, bound or extrapolated fit, and they agree.
  Use if: It shows theory lines with dots, fit-then-extrapolate, a bound above a measurement, or a tail-fit check of an assumption. Not if: Use theory-toy-illustration when there is no quantitative prediction, only a qualitative depiction.
  - [High-dimensional Analysis of Synthetic Data Selection](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2940#f1b) (ICLR 2026): Excess risk falls steadily and convexly as n_s/p grows, and the curves keep a fixed order, with ρ_s=0.9 lowest and ρ_s=0.1 highest, while the empirical dots follow the theory lines.
  - [High-dimensional Analysis of Synthetic Data Selection](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-2940#f1c) (ICLR 2026): Excess risk drops convexly as the covariance scale grows, the curves keep their order by ρ_s, and the empirical dots lie on the theory lines.

**Toy mechanism illustration** (`theory-toy-illustration`, 10). A constructed low-dimensional example (1-D function, quiver field, anchor embedding, smoothing sweep) makes a property such as continuity, an identifiability symmetry or convergence visible.
  Use if: It uses synthetic or toy settings, and the claim is 'shows a jump', 'removes discontinuity' or 'converges to the mean'. Not if: Use exemplify-qualitative-comparison when real-task outputs are being compared.
  - [SoftJAX & SoftTorch: Empowering Automatic Differentiation Libraries with Informative Gradients](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-2860#f3) (ICML 2026): In the middle panel the arrows vanish wherever x<0 and y<0, and the lower-left region is blank. The right panel has arrows everywhere. The left panel (true gradient) has arrows only in the upper-right quadrant.
  - [Orthogonal Concept Erasure for Diffusion Models](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3292#f2) (ICML 2026): Case A (magnitude changed, direction and inter-neuron geometry kept) still gives clear cats. Case B (small layer-wise rotation) and Case C (neuron-wise rotation) give blurry or unrelated images, so angular information carries the concept.

### Exemplification

**Qualitative side-by-side comparison** (`exemplify-qualitative-comparison`, 25). A grid of method-by-example outputs or overlays shows that ours looks better, or that the methods differ.
  Use if: There are rows or columns of methods on the same inputs, with arrows, boxes or crops highlighting differences. Not if: Use exemplify-illustration when only one method or the input data is shown.
  - [InfoTok: Adaptive Discrete Video Tokenizer via Information-Theoretic Compression](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=iclr26-1692#f2bottom grid) (ICLR 2026): InfoTok-Flex frames look close to the originals. Its BPP16 (0.40-0.52) is about half of Cosmos-DV's, and its PSNR is about equal to or higher than ElasticTok's at similar BPP16. The best values are in red.
  - [SoftJAX & SoftTorch: Empowering Automatic Differentiation Libraries with Informative Gradients](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-2860#f11left) (ICML 2026): The τ=0.1 quadrilateral nearly coincides with the MJX black dashed one. Larger τ values (0.5, 5.0) shrink toward the polygon interior.

**Illustrative example / schematic** (`exemplify-illustration`, 25). Representative inputs, outputs, environment renders, method pipelines or conceptual sketches orient the reader.
  Use if: It is a single-method example strip, a conceptual diagram, a case list, or a pipeline overview. Not if: Use exemplify-qualitative-comparison when two or more methods are contrasted.
  - [Orthogonal Concept Erasure for Diffusion Models](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3292#f4a) (ICML 2026): Mickey becomes a different cartoon animal, while Pikachu and Snoopy are nearly unchanged.
  - [Orthogonal Concept Erasure for Diffusion Models](https://pengzhangzhi.github.io/PlotAtlas/plot.html?id=icml26-3292#f4b) (ICML 2026): Van Gogh-style images lose the swirling style, while the non-Van-Gogh landscape and portrait stay almost identical.

Labels outside the taxonomy ("other"): compare-failure-placeholder (1)

## Qualifier (`modifier`)

How does the message qualify the comparison? Pick any that apply.

**Ours better** (`ours-better`, 431). the proposed method or condition comes out ahead

**Parity** (`parity`, 62). no meaningful difference, often a cheaper method matching a costly one

**Holds across settings** (`holds-across`, 223). the same result repeats across datasets, models, metrics or seeds

**Negative** (`negative`, 127). the plot shows something failing or not helping

**Against a reference** (`vs-reference`, 156). compared with ground truth, an oracle, theory or humans

## Chart form (`chart`)

Chart form

**line plot** (`line`, 433). 

**scatter plot** (`scatter`, 196). 

**bar chart** (`bar`, 68). 

**grouped or stacked bars** (`grouped-bar`, 61). 

**heatmap or matrix** (`heatmap`, 70). 

**histogram or density** (`histogram`, 27). 

**box or violin plot** (`box-violin`, 15). 

**area or stacked area** (`area`, 12). 

**radar chart** (`radar`, 14). 

**2-D embedding / t-SNE / UMAP** (`embedding`, 11). 

**grid of images or samples** (`image-grid`, 69). 

**table rendered as a figure** (`table-like`, 27). 

**schematic, not data** (`diagram`, 18). 

**other** (`other`, 27). 

## Devices (`devices`)

Visual devices the panel uses

**ours highlighted** (`ours-highlighted`, 318). 

**log x** (`log-x`, 88). 

**log y** (`log-y`, 100). 

**error bars** (`error-bars`, 34). 

**confidence band** (`confidence-band`, 146). 

**reference line** (`reference-line`, 217). 

**annotation arrow** (`annotation-arrow`, 174). 

**better direction marker** (`better-direction-marker`, 72). 

**shared axes** (`shared-axes`, 204). 

**small multiples** (`small-multiples`, 479). 

**inset** (`inset`, 21). 

**dual axis** (`dual-axis`, 26). 

**sorted** (`sorted`, 45). 

Labels outside the taxonomy ("other"): shaded-regions (1)
