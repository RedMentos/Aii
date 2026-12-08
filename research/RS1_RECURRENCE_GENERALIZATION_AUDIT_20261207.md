# RS1 recurrence depth: independent evidence audit — 2026-12-07

Status: [RESEARCH]. Literature/design handoff only; no architecture lock or implementation claim.

## Primary sources checked

1. **Think Shallow, Solve Deep: Controlling Recurrent Dynamics for Reliable Test-Time Depth** (Viakhirev et al., arXiv:2608.18222, 2026-08-18; preprint). The accessible primary abstract says extra recurrence may help, preserve or damage predictions depending on the operator's finite-time dynamical regime (settling, marginal, drifting). It reports a sufficient depth-safety condition based on per-step displacement relative to decoder margin and selected beyond-horizon Sudoku gains (0.19→0.34). Abstract reviewed; full text not verified in this run. https://arxiv.org/abs/2608.18222
2. **What Makes Recurrence Generalize Across Lengths?** (Jung et al., arXiv:2611.29171, 2026-11-22; preprint). Its primary abstract reports that recurrence alone is insufficient: operation representation, positional encoding and recurrent capacity affect extrapolation. It reports 35.1% exact match for 20–40-operation sequences after training on 2–10 in its controlled state-tracking task. Abstract reviewed; full text not verified. https://arxiv.org/abs/2611.29171
3. **Beyond Memorization: Extending Reasoning Depth with Recurrence, Memory and Test-Time Compute Scaling** (Rodkin et al., Findings of ACL 2026, July 2026; peer-reviewed proceedings). The abstract describes disjoint train/test cellular-automata rules; next-step prediction can be learned while multi-step chaining degrades. Recurrence, memory and test-time compute help but remain bounded. This reinforces that next-step accuracy is not enough. https://aclanthology.org/2026.findings-acl.2103/
4. **Scaling up Test-Time Compute with Latent Reasoning: A Recurrent Depth Approach** (NeurIPS 2025). Shared blocks trained over variable iteration counts can use more recurrent depth at inference, but the reported 3.5B-scale LM results do not establish persistent state learning or low-resource transfer. https://proceedings.neurips.cc/paper_files/paper/2025/file/3b01972cf31e6fa0fe29e4b8b5c2a0a1-Paper-Conference.pdf

## Second opinion on PRs #2591 and #2592

The #2591 event-state continuation result (one synthetic ring task, one seed; continuation 100% vs reset 5.08%) and #2592 horizon result (three seeds; 512-step accuracy 1.0000 / 0.9789 / 1.0000) are useful within-task synthetic evidence. They do not yet establish reusable computation: a compact finite-state ring can be solved by learning one phase/update rule. Longer rollout of that same rule is not equivalent to transfer to unseen transition rules, irregular event timing, noisy observations, or rare causally important events.

Keep both as RS1-0 substrate probes; do not promote them to evidence of general long-horizon cognition.

## Recommended discriminating experiment

Add a source-disjoint rule-transfer evaluation while preserving the existing continuation-vs-reset controls:

- Generate finite-state transition-system families with explicit rule IDs and deterministic source hashes. Split by transition table/rule family, not by random trajectories; no table may cross train/validation/test.
- Vary regular/bursty events, long silent gaps, observation noise, partial observability/state aliasing, rare task-critical transitions; later hold out a state cardinality.
- Compare learned recurrent state, reset-each-window, last-observation, mean/majority, linear estimator, base-unroll-only GRU, and mixed-unroll GRU.
- Score horizons 1/2/4/8/16/32/64/128/256/512 for exact state, rule identification, event recall, perturbation sensitivity, state distinguishability, uncertainty calibration and per-step error accumulation.
- Instrument ||h[t+1]-h[t]||, hidden norm, pairwise state separation and decoder margin. Classify settling/marginal/drifting. Small displacement is not sufficient: a collapsed constant state also has small displacement, so pair it with variance/effective-rank and probe utility.
- Multiple seeds, per-seed thresholds, frozen held-out rules, exact source/config/seed hashes.
- Save/reload must reproduce continuation and predictions. Any parameter/optimizer update needs separate delta, persistence and retention evidence.

This combines the strongest signal from #2591/#2592 with failure modes highlighted by the 2026 recurrence papers. It follows RS1's trajectory-first ordering: no learned halting penalty or architecture-level fixed loop cap yet.

## Redmi implications and boundaries

No model download or Android experiment is justified by these papers. They motivate a stronger small recurrent-state test, not a model swap. Current RAM, flash-I/O, energy and thermal measurements on the Redmi remain unavailable in this run. Keep hot active state resident; shared weights do not make long recurrence free.

Evidence: ACL Findings 2026 and NeurIPS 2025 are peer-reviewed; the two arXiv sources are preprints and only their abstracts were inspected. No code/weights imported, no local experiment executed for this note, and no Android/Redmi evidence is claimed.


## Full-text follow-up — 2026-12-08

The arXiv HTML for Kohli et al., **Loop, Think, & Generalize** (v2, 2026-08-11) was inspected beyond the abstract. This is still a preprint (the authors' repository describes the work as COLM '26; do not silently relabel the arXiv version as a peer-reviewed archival paper). The linked implementation repository is Apache-2.0; no code, checkpoints, datasets or dependencies were imported.

### Findings that change the experiment design

- The paper separates *systematic composition* from *depth extrapolation*. Its knowledge-graph experiment holds out atomic facts from compositions; its multi-hop experiment instead evaluates longer chains. These are distinct OOD axes and should not be collapsed into a single “generalization” score.
- In its multi-hop setup, dynamic recurrence samples a training iteration count (clipped Poisson, configured 2–8). The authors report better learnable depth than fixed iteration in their curriculum. In a matched-data comparison, dynamic training and fixed R=8 both reached 19-hop; the apparent larger gain in the curriculum comparison partly reflected different maximum training hop exposure. Therefore compare dynamic-vs-fixed at identical data exposure and identical maximum training recurrence.
- More test-time iterations eventually hurt. The authors track correct-vs-best-competitor logit margin: it rises to a peak then falls. Their adaptive halting required BOTH low KL change between consecutive output distributions AND low entropy; KL-only stopping often halted prematurely. This is useful evidence for a future halting study, but not permission to introduce early exit into RS1-0 before trajectory quality is understood.
- A subtle limitation: the dynamic recurrence used for training is bounded in the experiment. It is a sampling policy, not evidence for an architecture-level maximum loop count. Preserve the RS1 principle that execution depth remains open; report tested ranges, not hard-coded cognitive caps.
- Their curriculum jointly retains all prior hop levels to mitigate forgetting. This makes retention part of the recurrence-generalization result, not an optional afterthought.

### Updated discriminating RS1-0 experiment

Keep the source-disjoint transition-rule test proposed above, but add a factorial split/report:

1. **Rule OOD:** held-out transition tables/rule IDs; no rule table or deterministic source hash crosses splits.
2. **Composition OOD:** known atomic transitions but held-out compositions/chains, mirroring the knowledge-graph distinction.
3. **Depth OOD:** longer unrolls than training, with train/test rule exposure held fixed.
4. **Regime OOD:** regular vs bursty events, long silent gaps, noisy/aliased observations and rare causal transitions.

For recurrence training compare fixed-depth and sampled-depth schedules on the *same examples, same max training depth, optimizer steps and seeds*. Report the full per-seed depth curve and data-exposure manifest. Keep reset, last-observation and simple statistical baselines. Include the #2591 continuation-vs-reset control.

Instrument at every recurrent step: task accuracy, correct-vs-best-competitor margin (where a categorical decoder exists), entropy, KL-to-previous, hidden norm, update displacement, hidden variance/effective rank and perturbation sensitivity. A small displacement with low effective rank is a collapse warning, not a stopping signal. Do not train a halting policy yet; first establish whether the learned trajectory is useful and stable. Only after that, test KL+entropy halting against fixed-depth and KL-only controls, with quality loss and compute savings reported separately.

### Reuse and compatibility decision

The OSU-NLP-Group implementation is Apache-2.0 at the inspected repository landing page. It is a full Transformers/PyTorch research project with graph datasets and training scripts; this establishes a permissive code license, not that its checkpoints or data have matching terms, nor that the stack is Android/Termux compatible. Reuse is a workstation-side reference only after pinning a commit and auditing dependencies, data and checkpoint terms. No external model or data download is warranted for the current RS1-0 experiment.

### RS1 consequence

[RESEARCH] This strengthens the case for source-disjoint rule and composition transfer before adding JEPA or online plasticity. It does NOT select a recurrent architecture, establish biological plausibility, prove real-world transfer, or validate any Redmi performance. The next implementation should be the minimal source-disjoint transition-system harness with deterministic manifests and a negative control that detects rule leakage; do not spend another cycle only adding more within-ring horizons.
