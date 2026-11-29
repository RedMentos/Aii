# V14 Research Ledger — recovery supplement

**Created:** 2026-11-29  
**Scope:** verified research and experiment evidence appended to the isolated V14 M1 workspace.  
**Important:** the former current ledger was absent from the active branch. This file is a dated supplement, not a reconstruction of historical entries. The full 23-November M1a–M1c source document and project-chat transcript were not located in the active branch or Library during this run. Only the current user-supplied direction, prior-conversation facts directly available to this run, the archived 19-November master, and the active v14/m1/README.md were used. Unavailable details remain [OPEN].

## 2026-11-29 — M1 recurrence and evaluation audit

### Active V14 code findings

- [gemessen] v14/m1/base.py previously restricted BaseConfig.predictor_steps, SharedWeightPredictor, UnsharedWeightPredictor, MAC helpers and M1b control generation to T in {1,2,4}. This encoded the initial sweep as an architecture whitelist and contradicted the user's 23-November instruction that recurrence has no fixed architecture-level maximum.
- [Änderung] The predictor now accepts any positive integer T; the M1b control helper accepts T>=2. The initial 1/2/4 sweep remains the experiment protocol, not the model limit. New tests cover T=8, a per-call T=12 override, unshared T=3, gradient flow and T=8 control construction. This is structural support only; it does not show that deeper recurrence improves quality.
- [gemessen] v14/m1/evaluation.py previously averaged errors across all channels for the primary endpoint and per-origin bootstrap. That conflicts with the 23-November M1 specification: primary endpoint is Global_active_power over forecast steps 15–60; other channels are secondary reports.
- [Änderung] forecast_metrics() and per_window_primary_mae() now require an explicit primary-channel index. collect_model_errors() resolves the index from dataset.config.primary_channel, stores primary-channel per-origin errors for paired bootstrap, and reports per-channel 15–60 MAE separately. The test suite now checks nonzero primary-channel selection and the streaming dataset consumer.
- [LOCKED from user direction] Trajectory quality before adaptive halting. No early-exit policy or compute penalty is added in this change. The M1a/M1b values T=1/2/4 remain initial experimental conditions only.
- [RESEARCH]/[OPEN] M1c remains unimplemented. Activity traces and parameter-specific eligibility traces are distinct. A generic decaying activity trace is not sufficient evidence of a local learning rule.

### External exploratory UCI evidence — not active V14 M1 acceptance

Source: RedMentos/Aii PR #2468, GitHub Actions run 45413907392, workflow artifact 14941183465, artifact SHA-256 e9c8c48be6b6dbe63157546f5a144134a862f39fce716c91765ea4cc97e3149f. The run was on GitHub-hosted Linux, not Redmi. The exact experiment code commit was e82f910c964935e2777533a96abf5429ec98e4e3.

- [gemessen] Both M1a and M1b outputs explicitly report VALIDATION_ONLY_NOT_PROMOTED, test_split_accessed=false, promotion_status=NOT_ASSESSED. The test year beginning 2009-12-01 was not accessed.
- [gemessen] Dataset: Individual Household Electric Power Consumption, CC BY 4.0; 2,075,259 rows; seven channels. Raw file SHA-256 4259c9d7ece5dbee9ab8d53682baac68d791c864f0f64a52b4043cb3b90894b7; parsed-data SHA-256 f98d933607f9bd075b1f07f275be588bdf6bb7851e186dd14291538ab5614f8d.
- [gemessen] The run used one seed (17), one epoch, CPU, batch size 128, input length 1,440 minutes, horizon 60 minutes, and a 4,096-accepted-window training cap. It is a small exploratory pilot, not the five-seed locked experiment.
- [gemessen] Train windows: 1,009,717 candidates, 950,617 accepted, 59,100 rejected (5.853%). Validation: 515,400 candidates, 478,658 accepted, 36,742 rejected (7.129%).
- [gerechnet] Recovered the specification's primary-channel point estimates from the artifact's per-horizon/per-channel MAE arrays. M1a Global_active_power MAE over steps 15–60:
  - Persistence 0.539042.
  - Seasonal persistence (24-hour lag) 0.755716; (7-day lag) 0.725592.
  - RawWindowProbe 1.155835.
  - Frozen JEPA context probe 0.881272.
  - Random context probe 0.590894.
  - Direct-MAE 0.656527.
  - Raw GRU 0.697632.
  - Matched NLinear 0.641168.
  No learned model beat Persistence. Direct-MAE beat the seasonal and raw-window controls but not Persistence. The frozen JEPA probe did not beat Persistence or either seasonal baseline. The M1a forecast gate therefore did not pass.
- [gerechnet] M1b Global_active_power MAE over steps 15–60:
  - Frozen JEPA probe T=1/2/4: 0.828969 / 0.874832 / 0.861476.
  - Random recurrent probe T=1/2/4: 0.628733 / 0.619225 / 0.635171.
  - Direct-MAE T=1/2/4: 0.656483 / 0.657997 / 0.658162.
  - Persistence: 0.539042.
  The point estimates show no forecast benefit from increasing T in this one-seed/one-epoch run. JEPA latent MSE improves with T, but the frozen-probe forecast does not. This is not evidence that recurrence is generally unhelpful; the run is underpowered and does not implement the active V14 M1 predictor path.
- [gemessen] The clean-room experiments/m1 branch is not the active v14/m1 implementation. Its recurrence experiment iterates a context-encoder block rather than the active V14 G(F^T(z)) predictor. It does not implement the complete 23-November M1b activity-trace condition or the active V14 compute-/parameter-matched unshared predictor controls. Treat it as an adjacent prototype only.
- [gemessen] The artifact's reported primary MAE and paired bootstrap are all-channel aggregates. That is not the M1 specification's single-primary-channel endpoint; the seven channels have different physical units, and Voltage dominates the all-channel raw MAE. The post-hoc primary-channel estimates above are descriptive only: the artifact did not retain per-origin primary-channel errors, so no paired primary-channel confidence interval can be reconstructed. The active V14 evaluation fix prevents this for future runs.
- [gemessen] Training telemetry mismatch: the clean-room manifest reported 32 training steps per epoch, while JEPA history recorded 35. For M1b the manifest reported encoder-block calls 64/128/256 for T=1/2/4; history implies 70/140/280 (35 batches × two online/target passes × T). The manifest formula based on accepted_windows/batch_size undercounts when candidate batches lose windows to strict NaN rejection. This telemetry bug is in the separate clean-room branch; it is not silently patched here. Future V14 runners must count actual yielded batches, not ceil(accepted_windows / nominal_batch_size).
- [OPEN] No checkpoint-reload equivalence was demonstrated on the real UCI validation run. No test-year result, multi-seed result, M1c local-weight update, Android measurement or native Redmi proof exists.

### Research reviewed

1. **Chen, H.-H. (2026), “Thinking Deeper, Not Longer: Memory-Efficient Latent Chain-of-Thought with Depth-Recurrent Transformers for Compositional Generalization,” arXiv:2603.21676v3, revised 25 Nov 2026.**  
   Primary source: https://arxiv.org/abs/2603.21676v3  
   Code: https://github.com/hhchen1105/Depth-Recurrent-Transformer  
   The preprint reports shared-weight depth recurrence over 20+ steps on three small compositional tasks. Stability ingredients: final-step-only (“silent thinking”) supervision, LayerScale initialized at 1e-4, and an identity-biased update gate with bias -2.0. It reports that intermediate per-step supervision harmed OOD graph generalization in its tested settings. The paper keeps T externally specified; it does not solve learned halting. The paper is an arXiv preprint, not a peer-reviewed journal article. Paper license CC BY 4.0; code repository MIT. The repository uses PyTorch, NumPy, Matplotlib and NetworkX; its README says the training experiments need CUDA in practice. No Android/ARM validation. Useful as a stability ablation candidate, not a drop-in V14 architecture or proof of general reasoning.
2. **Bellec et al. (2020), “A solution to the learning dilemma for recurrent networks of spiking neurons,” Nature Communications 11:3625, published 17 Jul 2020.**  
   Paper: https://doi.org/10.1038/s41467-020-17236-y  
   Official code: https://github.com/IGITUGraz/eligibility_propagation  
   e-prop combines a local eligibility trace (the local derivative of neuron activity with respect to a synaptic weight) with a neuron-specific learning signal. It approximates the recurrent loss gradient without backpropagating through time, with reported performance approaching BPTT on the paper's spiking-RNN tasks. This is a principled starting point for M1c, but the derivation is for spiking recurrent neurons, not the M1 Transformer-style F block. Paper license CC BY 4.0; official code license BSD 3-Clause. The code README targets TensorFlow 1.14–1.15 and Python 3.6/3.7, so it is reference material, not a compatible Android/PyTorch dependency.
3. **Bicknell & Latham (2025), “Fast and slow synaptic plasticity enables concurrent control and learning,” eLife Reviewed Preprint v1, 24 Mar 2025.**  
   Paper: https://doi.org/10.7554/eLife.105043.1  
   It proposes fast error-canceling synaptic changes alongside slower statistical learning, with robustness/generalization benefits in a cerebellar microcircuit model. eLife's assessment calls the evidence convincing for the modeled result while noting that the biological basis of the rapid mechanism needs further elaboration. This can motivate a separate fast-control/slow-learning ablation; it is not a second knowledge store and does not establish transfer to M1. License CC BY.
4. **JEPA / mobile continual learning:** no new primary result in this run was strong enough to change the active M1 design. The external UCI pilot is not evidence for JEPA's general value, cross-organ latent coupling, online learning or Android feasibility.

### Next executable work

1. Run the exact new V14 M1 CI workflow and repair any failures.
2. Add activity-trace telemetry to the active M1 recurrent predictor; do not call it eligibility learning.
3. Add a training-run manifest that counts actual yielded batches and encoder-block calls.
4. Implement per-origin Global_active_power primary errors plus paired temporal-block CIs in the real V14 runner, then run the preregistered five-seed M1a validation.
5. Only after M1a/M1b trajectories are measured, prototype M1c eligibility against BPTT with delayed-signal negative controls and persistent weight-diff/restart/retention evidence.

## Environment and device status

- LOCAL_LINUX: artifact audit and post-hoc metric calculation executed locally; this is analysis of a GitHub Actions artifact, not a local training run.
- LOCAL_LINUX exact repository test suite: pending CI. A full local repository checkout was unavailable in this run.
- CI: pending the newly added V14 M1 workflow.
- TERMUX/REDMI: REDMI_UNVERIFIED. No connected handset or native Android run was performed.
- Deployment: NOT_DEPLOYED. No production model, weights, installed models, permissions or user data were changed.


## 2026-11-29 — recurrence trace, CI repair, and new primary-source review

### Executable changes on the Research/Perception branch

- [gemessen] Exact branch CI at `6cd4e12a6fae76bde34614829ca0c4c8e1977d0e`: new `V14 M1 tests` run `46226245832` passed all three jobs. Python 3.13 full M1 suite: 67 tests, PASS; DATA tests: 36 tests on Python 3.13 and 36 on Python 3.14, PASS.
- [gemessen] The inherited `v14-m1-data.yml` workflow also passed after its data-only matrix stopped importing `test_evaluation` on Python 3.14 without installing PyTorch. Legacy workflow run `46226245805`: Python 3.13 DATA 36 PASS and BASE/training/baseline 25 PASS; Python 3.14 DATA 36 PASS.
- [Änderung] Fixed a real `NameError: depth is not defined` in `m1b_predictor_control_configs()` by using the declared recurrence variable `steps` in the unshared parameter formula. The previous CI failure was in the exact code path used by T=4 and T=8 parameter matching.
- [Änderung] Added opt-in `PredictorF.forward_with_trace()`, shared/unshared `forward_with_trace()`, and `M1JEPA.forward_with_trace()`. The trace captures per-step normalized inputs, both hidden-layer pre/post activations, residual updates and latent outputs; the summary reports per-step RMS and cosine telemetry. Default forward/training is unchanged. This is activity observability, not eligibility learning.
- [Änderung] Increased the streaming evaluation fixture from 1,200 to 2,000 rows so its configured 180-row split gap leaves a nonempty validation window. Relaxed only float32 aggregation comparisons to `rtol=1e-6, atol=3e-6` after CI measured a maximum absolute reduction-order difference of (1.91\times10^{-6}).
- [Änderung] Corrected the inherited Python 3.14 workflow so the DATA-only job does not import `test_evaluation`, which depends on PyTorch and was intentionally not installed in that matrix leg. The full evaluation suite remains covered by the Python 3.13 model job.
- [LOCAL_LINUX_SCRATCH] CPython 3.13.5 / PyTorch 2.10.0+cpu / NumPy 2.3.5 scratch equivalence harness PASS: shared/unshared traced outputs equal normal forward outputs; gradients reach all predictor parameters; T=12 traces work; activity summaries are finite; T=4/T=8 parameter matching formula remains within the existing 6% test tolerance. This was a scratch harness, not the full repository suite.
- [BLOCKED] Exact full repository checkout was unavailable locally; `git ls-remote https://github.com/RedMentos/Aii.git` failed because GitHub DNS did not resolve. The exact repository tests therefore ran in CI, not LOCAL_LINUX.
- [OPEN] No UCI M1a multi-seed run, M1b forecast improvement, M1c eligibility update, persistent activity log, or checkpoint/restart proof was produced. REDMI_UNVERIFIED; no deployment or model/weight change.

### Primary-source research reviewed

1. **Wu, Hu & Zhang (2026), “Shared Weights, Selected Computations: How Looped Transformers Route What Each Loop Does,” arXiv:2609.39892v1, 30 Sep 2026, preprint.** Full arXiv HTML source reviewed: https://arxiv.org/abs/2609.39892. Reproduction repository: https://github.com/wjjpku/howloop (repository-authored code is MIT; third-party/manuscript terms are separate). On held-out graph walks, a learned entering-state map steers the same frozen loop to one-hop/two-hop targets at 99.6%/98.2% in the selected D8L6 case. The paper also shows the limit: after eight repeated controlled calls, exact match is about 10%; control order and backbone matter. The experiments are synthetic graph walks and selected backbones, not general cognition. The repository replays archived predictions/figures and does not reproduce every original training run or include the large original checkpoints. **V14 use:** supports measuring state-conditioned trajectories rather than assuming one loop equals one fixed operation; it does not justify a new router or claim of general reasoning. No code or weights were imported.

2. **Pethick (2026), “How to build and train your recurrent-depth model: A fixed-point perspective,” arXiv:2611.31513, 23 Nov 2026, preprint.** Full arXiv HTML source reviewed: https://arxiv.org/abs/2611.31513. It identifies additive input injection with Halpern iteration. Fixed anchor weight permits a depth-independent truncated-BPTT window under a Lipschitz bound but converges to a biased fixed point; a slowly vanishing logarithmic anchor schedule gives closest-fixed-point convergence with a polylogarithmic BPTT window under a nonexpansive-operator assumption. Sparrow applies parameter-group-specific row/spectral constraints; the reported nanoGPT Shakespeare experiment is a four-layer, width-128, one-epoch setup over 10 seeds, and the looped comparison uses three seeds. These are useful stability/theory candidates, not Android-scale evidence. The accompanying repository https://github.com/tmpethick/sparrow has no root LICENSE and no license field in `pyproject.toml`; **do not reuse its code until licensing is clarified**. Current M1 F is a residual MLP without the paper's input-anchor schedule or Lipschitz constraints, so the theorem does not transfer automatically. No optimizer or code was imported.

3. **Popescu, Sáez de Ocáriz Borde & Liò (2026), “Adaptive Depth in Looped Transformers: Diagnosing Learned Halting Gates and Trajectory Readouts,” arXiv:2607.20519, 8 Jul 2026, preprint.** Full arXiv HTML source reviewed: https://arxiv.org/abs/2607.20519. The authors separate trajectory formation from exit readout. On synthetic MANO modular arithmetic (three seeds, T=6), a fixed geometric depth prior (λ=0.3) plus post-hoc confidence readouts reaches 95–99% at roughly 1.38–1.55 average loops; jointly trained linear/MLP gates require more depth and do not reach 99% in the reported comparison. The paper also evaluates released Ouro-1.4B/2.6B checkpoints and measures latency on an RTX 5070 Ti; post-hoc readouts are competitive but not uniformly superior (five of twelve model/benchmark pairs have higher accuracy, seven use fewer loops). This is not evidence for Android speedups or a universal halting rule. No code repository/license was linked in the paper. **V14 use:** reinforces the existing [LOCKED] order “trajectory first, halting second”; after M1a/M1b trajectory quality is established, test fixed-prior depth shaping and post-hoc readouts separately rather than jointly training a gate that also changes the trajectory. No halting code was added.

4. **Licakova et al. (2026), “Architectures and KV Replay for Depth-Recurrent Language Models,” arXiv:2611.19446, first submitted 14 Nov 2026, preprint.** Only the arXiv abstract and secondary metadata were inspected in this run; the full paper was **not** claimed as read. It studies KV-cache growth across recurrence and recurrent KV replay. This is a relevant future memory/Android LLM lead, but the active M1 predictor is an MLP without attention/KV cache, so no current code change follows. No public implementation/license was verified.

### Research-to-code decision

- [LOCKED from user direction] Preserve variable recurrence; do not add a fixed maximum, learned halting, early exit, or compute penalty before useful trajectories are measured.
- [CODE_PRESENT]/[SYNTHETIC_TESTED] Expose the internal F trajectory through an opt-in trace API; no learning semantics are inferred from the trace.
- [RESEARCH]/[OPEN] After the five-seed M1a baseline and matched M1b comparisons, consider a separate fixed-prior trajectory-shaping experiment, a state-conditioned shared-F intervention, and a Halpern/input-anchor stability ablation. Keep quality loss, compute cost and any nuisance/quality penalty as separate measurements.
- [OPEN] The exact 23-November M1a–M1c source PDF remains unavailable in the active branch, Library and repository-tree search. The full project-chat transcript is not available, but the 2026-11-28 architecture-alignment handoff comment on issue #1984 was read; it records the recovered 2026-11-23 “KI Ziele verstehen (4)” decisions: one shared knowledge system (not separate Human/World knowledge domains), distributed recurrent state-dependent processing without a fixed loop cap, JEPA as part of weight learning with external and internal/self-state directions, growth and real weight changes, context-conditioned internal dynamics, attribution of retrieval/forgetting/contradiction/user-correction signals, and externally controlled OS/safety boundaries. These recorded decisions are used as the binding direction; the missing PDF and full transcript are not reconstructed. The active branch also lacks `V14_WORK_BOARD.json` and `V14_LIVE_WORKPLAN.md`; do not synthesize replacements.


### Final docs-head verification — 2026-11-29

- [gemessen] Final branch head after README, research-ledger, next-action and handoff readback: `9da3ce4c552cbefdde7e515cf215df024311451c`.
- [gemessen] Exact docs-head CI rerun PASS: workflow run `46226668397` — Python 3.13 full M1 suite 67/67, Python 3.13 DATA 36/36, Python 3.14 DATA 36/36. Legacy workflow run `46226668421` — Python 3.13 DATA 36/36 plus BASE/training/baselines 25/25, Python 3.14 DATA 36/36.
- [Beobachtung] Latest private V13OBS #115 remains the historical 2026-11-24 `STOPPED_BY_USER` snapshot. #1904's 2026-11-28 updates report no fresh authenticated device receipt; updater is therefore UNKNOWN, not inferred from the historical 24-Nov UP_TO_DATE snapshot. REDMI_UNVERIFIED; no UPDATE_REQUEST, CHAT_SEND, shell, restart or device mutation was attempted.
- [OPEN] The 23-Nov source PDF remains missing. The recovered project-chat summary is available in the 2026-11-28 architecture-alignment handoff comment on issue #1984; it was read and applied. The isolated M1 branch still lacks the current shared board/workplan; the continuity-branch copies at 8d93236 are the older Nov-23 run-11/12 records and are not treated as a current M1 board.
