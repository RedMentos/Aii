# RS1 research note — progress-aligned recurrence (2026-12-10)

Status: [RESEARCH] full-text review; candidate supervision design, not an architecture lock.

## Primary source

Pan Wang et al., *PAR: Progress-Aligned Recurrence for Length Generalization in State Tracking*, arXiv:2610.27628, submitted 2026-10-20 (arXiv record; paper text dated 2026-10-23). Preprint; no peer-reviewed venue was established in this audit. Full HTML sections on task formulation, results, ablations and limitations were inspected.

The method trains a shared recurrent core so iteration k predicts the task state after the first k operations. It also anchors each token's recurrent-state RMS norm to its first-iteration norm. A learned completion readout determines when to stop. When intermediate labels are unavailable, it uses shorter valid input prefixes as self-distillation targets.

Reported results are striking but task-specific:
- Qwen2.5-0.5B, trained on at most 32 swaps: 95.5% mean full-state accuracy at 512 swaps (16x), over 6 seeds; RLT is reported at 55.7% on the same protocol.
- On S5/A5 state tracking trained to depth 16, PAR reaches the maximum measurable extrapolation factor (16x) in the reported tests.
- Ablations show both progress-aligned targets and state-norm anchoring matter: removing norm anchoring drops extrapolation below 2.2x in the highlighted swap-S5 setting.
- Learned halting is close to oracle depth in the same synthetic setting; continued recurrence after completion can quickly damage the answer.

## Important limits

- This is sequential state-tracking with a canonical intermediate state at every operation. The paper explicitly reports weaker transfer to graph reachability, where the computation is frontier-parallel and has no unique state-per-iteration correspondence. Do not generalize the result to arbitrary reasoning, multimodal perception or world models.
- Large-backbone results have high seed variance; e.g. Qwen2.5 1.5B/3B/7B mean results at 16x are accompanied by large standard deviations. Best-seed figures are not expected performance.
- The paper's own evidence supports trajectory supervision before halting optimization. It does not prove that unconstrained recurrence learns useful trajectories by itself.
- RMS anchoring is a mechanism worth ablating, not a universal normalization rule for RS1's eventual state dynamics.
- This does not establish continual learning, persistent weight updates, JEPA, forgetting resistance or mobile efficiency.

## RS1 translation

The existing RS1-0 permutation-rule episode fixture already has a known transition table and event/no-op sequence. The new `progress_targets` helper emits the exact post-event state for each slot, including no-op slots. This gives a clean data target for comparing:
1. final-state-only supervision;
2. per-step progress-aligned supervision;
3. per-step supervision plus recurrent-state scale anchoring.

The helper deliberately derives targets from the known rule, not noisy observations. It is data plumbing only; no learner, state norm, recurrence, optimizer or halting head has been implemented. Next experiment should compare matched initializations, training tokens/steps and seeds, and report trajectory error at every depth, state norm/drift, final accuracy, post-completion degradation, and parameter/compute cost. Only after the trajectory baseline is useful should a learned halting head be evaluated.

## Sources

- Paper: https://arxiv.org/abs/2610.27628
- Full text: https://arxiv.org/html/2610.27628
- Reported code and dataset/licensing must be separately audited before reuse; this note does not import code, weights or dependencies.
