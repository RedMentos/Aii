# RS1 research review: persistent JEPA adaptation and belief-state prediction — 2026-12-17

Status: [RESEARCH] primary-source review; [NICHT IMPLEMENTIERT] RS1 integration. This note does not change the RS1 canonical architecture or claim a product feature.

## Why this review

The current RS1-0 evidence is a tiny support-conditioned GRU on synthetic permutation rules. The 4-state task trains successfully, while the 8-state task remains weak; the current experiments do not yet test persistent between-episode learning, predictive latent targets, partial observability with multiple valid futures, or replay-backed retention. The next step should not be another larger hidden-width sweep in isolation.

Two recent JEPA lines provide directly testable mechanisms for moving from an episode-local recurrent state to a persistent predictive learner:

1. **JEPA-TTT** separates a pretrained representation/reward interface from a dynamics predictor that continues to learn from observed transitions. It retains predictor weights, optimizer state and replay across episode boundaries.
2. **SE-JEPA** separates fast within-episode adaptation from slower cross-episode consolidation. It stores trajectories, groups predictively compatible experience, validates candidate predictors and retrieves a mature predictor when useful.
3. **UWM-JEPA** raises a complementary representation question: when observations are partial and several hidden continuations are compatible, a single point latent may erase uncertainty that a predictor needs during blind rollout.

These are complementary research hypotheses, not a reason to replace RS1's integrated single-knowledge-system direction with a permanent federation of specialist chat models.

## Primary-source findings

### A. JEPA-TTT — persistent predictor updates

- Paper: Zheyuan Zhang et al., *JEPA-TTT: Persistent Test-Time Training of Latent World Models for Planning under Dynamics Shifts*.
- Submitted 2026-09-30; presented as a World Models in Physical AI workshop paper at NeurIPS 2026. Treat as a workshop/preprint result, not a full main-track peer-reviewed result.
- Primary sources: https://arxiv.org/abs/2610.00722 and https://jepa-ttt.github.io/
- Reported protocol: 3,000 pretraining episodes; 8 dynamics shifts across PushT, Two-Room, Reacher and OGBench-Cube; three deployment runs per shift; held-out evaluation every 50 episodes through 500.
- Reported result: average 83% reduction in five-block autoregressive latent prediction MSE; planning best-score average 0.678 vs 0.267 for frozen JEPA (+153% relative); normalized AUC 0.571 vs 0.267.
- Mechanism: each observed action/state transition creates dense temporal prediction windows; replay is accumulated; predictor, optimizer state and replay persist across episodes. Visual encoder and reward head remain frozen. No online environment reward is used for test-time adaptation.
- Important ablation: retaining adaptation across episodes was much stronger than resetting each episode (reported mean best score 0.729 vs 0.289, AUC 0.637 vs 0.273 in a matched episode-local control). Dense temporal windows also outperform sparse action-block windows; replay gives a smaller additional gain over dense streaming.
- Limits: a single persistent dynamics shift per deployment; simultaneous shifts and forgetting across recurring incompatible dynamics are not established. The benchmark is embodied control with known action/state transitions and an offline-trained reward head, not open-domain language learning. It does not show that arbitrary user conversations can safely provide self-supervised targets.
- Code/weight/license: the project website is the primary paper/evidence source; a public official source repository and explicit code license were not confirmed in this review. Do not copy code or weights until that is verified.

**RS1 implication:** persistent predictor/optimizer/replay state is a concrete RS1-2 candidate, but the first experiment should keep a stable encoder and a single shared predictor. This isolates whether predictor adaptation itself survives restart and improves later held-out trajectories. Keep reset-per-episode and frozen controls. Only after transfer/forgetting is measured should context-conditioned predictor branches or domain memories be introduced.

### B. SE-JEPA — fast/slow adaptation and validated predictive domains

- Paper: Chen Lin et al., *SE-JEPA: Self-Evolving Latent World Models*, arXiv:2611.39434, submitted 2026-11-29 (v1). https://arxiv.org/abs/2611.39434
- Official code: https://github.com/Celveen/SE-JEPA
- Code revision inspected: README blob `17ecf402c7bb8f296c3dcda1690dce85869b6634`; `planning/continual.py` blob `fc738608475edbb0cbb7a0327fb5515adbea576c`; `planning/continual_merge.py` blob `1c5583626a1b1a600d75ed318ca132b468c33bae`; `docs/IMPLEMENTATION.md` blob `e35fe7ac12edcc459c38e542a25da0b1207f1d42`; `docs/REPRODUCE.md` blob `ec84b69192ea57aa0b98e72541bbc22cd9b54484`.
- License: repository LICENSE is MIT (copyright 2026 ChenLin; retain notice). The project explicitly builds on DINO-WM, AdaJEPA, PyFleX and LPIPS; those assets/dependencies retain their own licenses and terms. The repo's MIT license does not relicense those dependencies or model checkpoints.
- Reported result: +15.4–17.1 percentage points over AdaJEPA on held-out PushObj shapes and +15.9–18.7 points on PushT visual shifts; repeated-goal stream with 14 shape/visual conditions rises from 65.3% to 75.5% over five rounds; one consolidation pass reduces Chamfer distance 47% on rope instances excluded from learning.
- Inspected implementation details:
  - `ContinualMPCPlanner` tracks per-episode parameter deltas, optimizer/episode metadata, recent replay and state persistence.
  - `CLSMPCPlanner` keeps a frozen base predictor and per-domain slow predictors, validates learners against the base predictor, and can reject writes or delay maturity.
  - `CLSMergeMPCPlanner` merges domains only after reciprocal transfer validation, retaining tombstones for merged keys.
  - state files contain slow parameters, replay, episode counter and associated routing/validation state; read-only evaluation exists.
- Important architecture tension: SE-JEPA's per-domain full predictor copies are useful for preserving distinct dynamics regimes, but importing that arrangement unchanged would create multiple separate knowledge bodies and scale poorly in RAM/SSD. For RS1, test a shared trainable trunk plus small context-conditioned residual/predictor states first. Preserve multiple incompatible hypotheses in state/metadata; do not force them into a single averaged predictor. Only add full per-domain copies if measured transfer failures justify their storage cost.
- Limits: the benchmark has task-specific environments, explicit action-conditioned observations and known held-out splits; it does not demonstrate general-purpose language cognition or smartphone deployment. Weights and datasets are not bundled in the repository. Reproduction needs Python 3.10, PyTorch 2.7.1/torchvision 0.22.1, NumPy 1.26.4, einops, Hydra/OmegaConf and task-specific environment packages; rope/granular require a separately built PyFleX. This is not a viable direct Redmi dependency stack.
- No dependency or checkpoint was downloaded or imported.

**RS1 implication:** borrow the separation of fast within-episode adaptation, slow replay consolidation and validation-gated retrieval as an experiment design, not the whole codebase. Keep one shared model with optional lightweight context-specific predictive traces/adapters. Record whether each trace helps its own stream and harms other streams before allowing it to become a persistent pathway.

### C. UWM-JEPA — uncertainty-preserving latent dynamics

- Paper: Santosh Kumar Radha and Oktay Goktas, *UWM-JEPA: Predictive World Models That Imagine in Belief Space*, arXiv preprint dated 2026-05-25. https://arxiv.org/abs/2605.25313
- Code: https://github.com/santoshkumarradha/uwm-jepa
- License inspected: Apache-2.0 (`LICENSE` blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`). Retain license/NOTICE obligations if code is ever reused.
- Reported task: hidden-velocity indicator requiring five-step blind prediction under action sequences with the target observation masked. UWM-JEPA reports 0.770 ± 0.011 over three seeds; a parameter-matched LSTM-JEPA-CF reports 0.530 ± 0.000 (majority-class baseline). The paper reports action perturbations reducing accuracy in an orderly way.
- Mechanism: a density-matrix latent on a joint system/environment space, with unitary latent evolution. The joint density-matrix spectrum is preserved by construction during blind rollout. The authors explicitly qualify that partial trace/readout can still lose task-relevant information; the exact non-dissipation guarantee applies to the joint state, not every downstream probe.
- Crucial training caveat: teacher-forced targets made the action pathway nearly inert (‖H1‖/‖H0‖ ≈ 0.03); counterfactual simulator targets restored action sensitivity (ratio 1.00 ± 0.15). This is a useful warning that a low JEPA loss can coexist with a predictor that ignores action/context.
- Repository layout contains paper source/PDF and figure regeneration code/data, not a turnkey training implementation. README says figure reproduction needs NumPy and Matplotlib and was tested with Python 3.12. It does not establish mobile viability.
- Limits: one synthetic/controlled hidden-velocity task and short rollout; beyond horizon 10 the paper reports low/negative blind probe scores. Density matrices cost O(d²) storage and matrix operations, so this is a conceptual/controlled comparator, not an obvious 6-GB Android design.

**RS1 implication:** do not adopt density matrices yet. Add a cheap uncertainty-sensitive control to the recurrent benchmark: ambiguous observations should permit multiple candidate latent states; evaluate whether the predictor preserves uncertainty and responds differently to counterfactual action sequences. First use an ensemble or low-rank covariance/state-mixture baseline. A low prediction loss alone is not enough; action sensitivity and held-out future discrimination must be measured.

## Proposed RS1 experiment sequence (not yet implemented)

1. **RS1-0b persistent transition predictor:** build a tiny predictor trained on observed transitions from a sequential stream. Save/load model weights, optimizer state, replay cursor and data provenance atomically. Compare frozen, episode-reset and persistent update variants on identical streams.
2. **Source-disjoint recurring regimes:** alternate two or more transition rules/dynamics regimes. Keep evaluation trajectories held out. Measure each regime's loss before/after every adaptation round, transfer matrix across regimes, forgetting, update norms, replay bytes, checkpoint bytes and wall-clock.
3. **Negative controls:** shuffled actions, corrupted targets, no replay, reset optimizer, reset predictor, replay-only/no-update, and wrong-regime replay. The persistent learner must improve on valid transitions and fail to improve (or degrade detectably) under corrupted causal pairing.
4. **Uncertainty/action binding:** partially mask state variables and compare correct, shuffled, negated and no-action rollouts. Track prediction error and action sensitivity separately. Start with vector latent + small ensemble/variance head; only test density-matrix geometry if the simpler representation demonstrably collapses uncertainty.
5. **Only then** evaluate context-conditioned slow traces or multiple predictor states. Prefer a shared trunk and bounded low-rank deltas; use reciprocal validation and rollback before promoting any trace. Measure SSD/RAM and cold-load cost, not parameter count alone.

### Required measurements and acceptance

- True parameter delta (L2 and per-module), gradient norm, optimizer steps, replay count and source IDs/hashes.
- Held-out next-state and multi-step latent error, action-sensitivity gap, per-regime transfer matrix, calibration/uncertainty, and retention after restart.
- Compare update effects against frozen and reset baselines with at least 3 seeds; report mean and spread, not the best seed.
- Atomic save/load round-trip must preserve predictions and optimizer/replay counters; deliberate corrupt/truncated checkpoint must fail closed without overwriting the last good checkpoint.
- A model update is not accepted from lower training loss alone. It must improve held-out predictive utility without unacceptable regressions on prior regimes.
- Synthetic/local Linux evidence remains separate from any Redmi-native measurement. No Android or product runtime claim follows from this experiment.

## Repository and environment audit for this run

- RS1 active working direction was verified in `research/RS1_CANONICAL.md` on `research-perception/rs1-state-cardinality-matrix-20261216` (blob SHA `7f095819a4563bca310d461fa4bdd3fd0d1b5a63`) and root `AGENTS.md` (blob SHA `ceb874bc609fd94cbbf403e043f93282db427bb9`). These files were not present on the default branch when queried; the current RS1 work is distributed across branches/PRs, not integrated into main.
- The state-cardinality experiment source and report were inspected at blob SHAs `c0b44239004cc4bd155bab39050eca9a23a59420` and `ce2cdf8c2fccbd9eb381b2998421204e3d5806e5`.
- The 8-state benchmark currently has two completed exploratory seeds; a third seed was interrupted before metrics. The 4→8-state gap is not yet isolated to hidden-state coverage.
- A local Git checkout was attempted but blocked because this execution environment could not resolve github.com. Therefore no LOCAL_LINUX code/test run was possible in this run. No CI was started. No Android/Termux/Redmi access or private receipt was available; REDMI_UNVERIFIED.
- Historical V14 paths were partly present on the default branch but did not supply the current RS1 working canon; the active RS1 branch canon was used rather than reviving V14 as the new direction.

## Next concrete action

Implement RS1-0b as a small, standalone PyTorch research module in the existing RS1 research lane, reusing the current deterministic transition sampler where appropriate. Add a persistent checkpoint/replay state object and tests for actual parameter updates, save/load equivalence, corrupted checkpoint rejection, reset-vs-persistent controls and cross-regime retention. Keep it explicitly research-only until it has a real consumer and an ablation. Do not import the robotics stack, its datasets or weights into RS1.


## RS1-0b prototype checkpoint — 2026-12-17

A first standalone prototype has now been added on this branch:
- `research/rs1_persistent_predictor.py`: shared-weight GRU transition predictor; observed sequence batches update actual model weights with MSE gradients; bounded replay; checkpoint stores model, optimizer, replay and update count; writes through a same-directory temporary file followed by fsync and atomic replace; load uses `weights_only=True` and checks schema/config/replay shapes.
- `research/test_rs1_persistent_predictor.py`: tests parameter changes, prediction/optimizer/replay round-trip, reset baseline, corrupt checkpoint rejection without live-model mutation, and replay capacity.

This is a research substrate only: it has no JEPA encoder/EMA target, no production consumer, no real-world dataset, and no online runtime integration. The files were pushed and readback is recorded in PR #2606. **Tests are NOT RUN** because the execution environment cannot resolve github.com and no local checkout is available; do not treat the added test file as passing. CI was not triggered/verified in this run. The immediate next action is to execute the focused test file on a PyTorch-capable runner, repair any failures, then add a sequential multi-regime stream with held-out retention/forgetting controls before connecting this learner to any larger RS1 path.


### Local focused execution follow-up — 2026-12-17

A notebook-side LOCAL_LINUX harness using a direct line-equivalent copy of the committed learner logic ran under CPython 3.13.5 / PyTorch 2.10.0+cpu:
- PASS: actual parameter update and finite loss;
- PASS: checkpoint prediction, optimizer-state and replay round-trip;
- PASS: reset baseline and bounded replay;
- PASS: corrupt binary checkpoint rejected without live-model mutation;
- PASS: after review found a transactional-load gap, restore was changed to stage model/optimizer candidates before swapping; malformed but deserializable replay is now rejected without changing live parameters (manual focused check PASS).

Important distinction: the committed pytest module itself was **not** run, and the notebook used a direct copy of the source logic because no repository checkout could be created. This is useful local implementation evidence, but it is not an exact-file pytest run or CI result. The next runner should execute `python -m py_compile research/rs1_persistent_predictor.py research/test_rs1_persistent_predictor.py` and `pytest -q research/test_rs1_persistent_predictor.py` against the PR head.
