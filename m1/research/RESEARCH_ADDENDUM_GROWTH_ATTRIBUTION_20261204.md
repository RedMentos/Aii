# M1 research addendum — structural plasticity and update attribution — 2026-12-04

Status: [RESEARCH] / [OPEN]. No architecture or learning rule is selected.

## R-008 — Growth and elastic pruning can preserve online plasticity

**Source:** Jeong Min Kong and Richard S. Sutton, *Plasticity of Growing and Elastic Neural Networks in Online Continual Learning*, arXiv:2608.01475, submitted 2026-08-02. Preprint; no peer-review venue was identified in the source reviewed. [Paper](https://arxiv.org/abs/2608.01475) · [author-hosted PDF](https://jeongminkong.github.io/Plasticity_Growing_Elastic_Preprint_2026.pdf).

**Full-text evidence reviewed:** experiments use online permuted-MNIST and permuted-FashionMNIST, with samples presented sequentially and an SGD update after each sample. Adaptive Growing Networks (AGN) add randomly initialized units while keeping all connections adaptive. Adaptive Elastic Networks (AEN) additionally estimate dead units on a random 5% sample at task boundaries and prune them. The paper reports high accuracy/plasticity for AGN despite increasing dormancy, and high accuracy/plasticity with near-constant compact size for AEN. The converged size depends on the number of units added and differs across datasets/task sample counts.

**M1 implication:** structural growth is not just a capacity knob; it can replenish learning capacity. But the paper's AEN pruning assumes task boundaries and a supervised classification stream. M1 has not selected task boundaries, a classifier objective, or a fixed architecture. Do not transplant task-boundary pruning. A useful follow-up hypothesis is a *continuous, delayed, reversible* candidate-unit lifecycle: propose a unit after sustained measured residual/gradient demand; retain it through a holdout interval; prune only after multi-window evidence of low activity AND low causal utility, with rollback and previous-task retention checks. This is a proposal, not a design decision.

**Limits / reuse:** the evidence is on synthetic task sequences built from MNIST/FashionMNIST permutations, not naturalistic open-ended experience. No code repository was identified in the paper page; no code or weights were imported. The paper is a preprint; its experimental claims are not proof of M1 growth.

## R-009 — Update attribution, interference and future plasticity share a measurable interaction

**Source:** Yi Ren, Wenlong Deng, Guanzhe Hong, Clare Lyle and Yarin Gal, *Learning Dynamics of Continual Learning: A Unified View of Data Attribution, Forgetting, and Plasticity Loss*, arXiv:2609.33620, submitted 2026-09-27. Preprint / under review. [Paper](https://arxiv.org/abs/2609.33620) · [project page](https://joshua-ren.github.io/learning-dynamics-cl/) · [official research code](https://github.com/Joshua-Ren/learning-dynamics-cl).

**Full-text evidence reviewed:** the paper derives a first-order token-level update/observation interaction and separates direct token-force alignment (CH1) from a broader channel mediated by shared readout geometry and residual representations (CH2). It studies positive influence for selecting experience, negative interactions as concentrated collision or accumulated erosion, and declining readout transmission as a diagnostic of future learnability. Reported model experiments include Qwen2.5-1.5B, Qwen3-4B and Llama-3.2-3B; the paper reports improvements in selected-example fine-tuning and observes format-dependent erosion.

**M1 implication:** a correction or experience should not be admitted solely because it is plausible or user-approved. Before any parameter update, estimate its effect on a small, explicitly chosen set of relevant and unrelated probe behaviours; after the update, measure signed changes again. Preserve both immediate interference and longer-term learnability diagnostics. This suggests a future M1 experiment that compares source-bound update attribution against random and shuffled-source selection, then measures prior-task retention and the learner's ability to fit a fresh task. The current recurrent state-transplant probe does not yet implement this.

**Limits / reuse:** the theory begins with a local first-order approximation; its forward-computable Transformer form further uses local linearization and a leading residual identity-path approximation. The authors explicitly state that their empirical scope is limited and the current decomposition does not resolve MoE, QKV or circuit-level structure. It is not a universal truth score and does not directly apply to the current GRU toy. The official repository is public, but GitHub's repository metadata reports no declared license and the checked root has no LICENSE file; do not copy or vendor code until licensing is clarified. No code, data or weights were imported.

## Combined testable direction

The two papers point to complementary, not interchangeable, controls:

1. **When to grow:** sustained residual demand / loss of future learnability, not one surprising example.
2. **What to protect:** source-bound prior behaviours and their measured update interactions, not all old weights indiscriminately.
3. **When to prune:** repeated low activity plus low measured causal utility over multiple windows, not one 5% task-boundary snapshot.
4. **How to prove:** compare no-update, random growth, growth-only, reversible elastic growth, shuffled attribution and source-grounded attribution; report parameter/structure deltas, bytes, latency, current-task utility, prior-task retention, fresh-task plasticity, reload and rollback.

Next useful experiment after the current state-reuse checkpoint: source-disjoint sequential tasks with delayed feedback, where an update is applied only after a provenance-matched event; compare correct, shuffled and wrong-source updates, and measure both prior-task retention and next-task learnability. Do not add growth/pruning until that baseline and its negative controls are reproducible.
