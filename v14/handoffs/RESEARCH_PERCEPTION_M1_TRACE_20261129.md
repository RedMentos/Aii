# Research & Perception — V14 M1 handoff (2026-11-29)

## Scope and ownership

- PR: https://github.com/RedMentos/Aii/pull/2582 — DRAFT, stacked on Boss PR #2452; do not merge independently.
- Branch: `research-perception/v14-m1-variable-depth-primary-metric-20261129`.
- Code checkpoint: `6cd4e12a6fae76bde34614829ca0c4c8e1977d0e`.
- Latest documentation handoff head before final readback: `4f8845bdc3775b95e88c417f721a8b062c4feebe`; final branch head after this update is recorded below.
- Release/deployment: NOT_RELEASED / NOT_DEPLOYED.

## Concrete changes

1. `v14/m1/base.py`
   - Fixed the T-dependent unshared parameter formula (`depth` was undefined; use the already validated `steps` value).
   - Added opt-in `PredictorF.forward_with_trace()`, shared/unshared predictor trace paths, and `M1JEPA.forward_with_trace()`.
   - Captured per-step normalized input, pre/post hidden activations, residual update and latent output. Summary telemetry reports RMS, relative update RMS and cosine to the prior state.
   - Normal `forward()` and training remain unchanged. Trace tensors are in-memory and retain autograd; this is not an eligibility trace, persistent telemetry or learning update.
   - File update commit: `24a835a031a31e69362e840ffefec842335990e5`.

2. Tests and workflow
   - `v14/m1/test_base.py`: traced/untraced parity, shared/unshared gradient flow, JEPA consumer parity, finite summaries and T=12 trace. Commit `99f110554c63aa37c374e3979c0302ca3677cd37`.
   - `v14/m1/test_evaluation.py`: fixture increased from 1,200 to 2,000 rows to leave a validation range after the declared 180-row split gap; float32 aggregation tolerance set to measured (rtol=1e-6, atol=3e-6). Commits `044294afb2dba6678999337f0ba6e6c15a0687af` and `d750fee6a30389555265d50f1a4a970c0c8271a4`.
   - `.github/workflows/v14-m1-data.yml`: keep Python 3.14 data-only tests independent of PyTorch-dependent evaluation. Commit `6cd4e12a6fae76bde34614829ca0c4c8e1977d0e`.

3. Research/handoff
   - README trace contract: `c07b200234bdaaa89d3cc80afd724cf3f7b2c245`.
   - Research ledger supplement: `ffa260cf9cd3f2f7669d60faea1e4ca1df7b3e4a`.
   - User next-action supplement: `4f8845bdc3775b95e88c417f721a8b062c4feebe`.

## Exact test evidence

- GitHub Actions run `46226245832`: PASS.
  - Python 3.13 full `v14/m1` suite: 67 tests, PASS.
  - Python 3.13 DATA suite: 36 tests, PASS.
  - Python 3.14 DATA suite: 36 tests, PASS.
- Legacy workflow run `46226245805`: PASS.
  - Python 3.13 DATA: 36 tests, PASS.
  - Python 3.13 BASE/training/baseline: 25 tests, PASS.
  - Python 3.14 DATA: 36 tests, PASS.
- LOCAL_LINUX scratch harness (CPython 3.13.5, PyTorch 2.10.0+cpu, NumPy 2.3.5): PASS for shared/unshared trace parity, T=12 trace, finite summary metrics, gradient flow and T=4/T=8 budget formula. This is a scratch harness, not the exact repository suite.
- Exact local repository checkout/full test: BLOCKED; no checkout was mounted and `git ls-remote` failed because GitHub DNS did not resolve. Exact repository tests were executed in CI, not claimed as LOCAL_LINUX.
- Historical earlier CI failures at pre-fix commits are superseded by the exact-head PASS runs above.

## Research notes

- Wu, Hu & Zhang, arXiv:2609.39892v1 (30 Sep 2026): state-dependent steering can route a frozen shared loop to different graph transitions; successful short compositions decay sharply over eight repeated calls. MIT reproduction archive; no code/weights imported.
- Pethick, arXiv:2611.31513 (23 Nov 2026): Halpern/input-injection and Lipschitz/TBPTT theory; Sparrow code repository lacks a discoverable license, so no code reused. Current M1 F block does not satisfy the paper's assumptions automatically.
- Popescu et al., arXiv:2607.20519 (8 Jul 2026): fixed-prior trajectory shaping and post-hoc readout can outperform jointly trained halting gates on tested MANO tasks; supports trajectory-first ordering, not a universal halting policy.
- Licakova et al., arXiv:2611.19446 (14 Nov 2026): abstract-level lead only on KV replay/cache memory; full text not claimed as read.

## User impact, Canon and boundaries

- E2E user effect: no installed runtime change. The M1 experiment now has an opt-in internal-state trace for analysis; no user-facing Android function is delivered.
- Canon path: M1 recurrent trajectory instrumentation / variable-depth experiment only. It does not implement the full distributed cognitive system, cross-organ learning, world/self integration, local eligibility learning or adaptive halting.
- M1a/M1b acceptance: no accepted real UCI multi-seed result; the separate clean-room pilot still did not beat Persistence. No M1c parameter-specific update, persistent trace store, checkpoint/restart or retention proof.
- Redmi/Termux: REDMI_UNVERIFIED. No device was connected or tested. No model, weights, permissions, user data or updater state changed.
- The exact 23-November M1a–M1c source PDF was not found in the active branch, Library or repository-tree search. The full project-chat transcript is not available, but the 2026-11-28 architecture-alignment handoff comment on issue #1984 was read; it records the recovered 2026-11-23 “KI Ziele verstehen (4)” decisions: one shared knowledge system rather than separate Human/World knowledge domains, state-dependent distributed recurrence without a fixed loop cap, JEPA as part of weight learning with external and internal/self-state directions, structural growth and real weight changes, context-conditioned internal dynamics, attributable learning from retrieval/forgetting/contradiction/user-correction signals, and external human-controlled OS/safety boundaries. This recovered summary is used as the binding direction; no missing PDF or transcript content was reconstructed.
- `V14_WORK_BOARD.json` and `V14_LIVE_WORKPLAN.md` are absent from this isolated branch. This dated handoff/ledger/next-action is a supplement, not a replacement board or workplan.

## Next concrete actions

1. Boss/Integrator: stabilize/merge parent #2452 first, then rebase #2582 onto its exact integrated SHA and rerun the full matrix.
2. Research/Perception: add actual-yielded-batch and encoder-call manifest telemetry; then run the preregistered five-seed M1a validation with Global_active_power primary MAE, per-origin paired temporal-block intervals, secondary channels separate, and checkpoint reload equivalence.
3. After M1a/M1b trajectory evidence only, prototype M1c parameter-specific eligibility versus BPTT with delayed/shuffled-signal negatives, persistent parameter diffs, restart, retention and regression evidence.
4. Restore the authoritative 23-Nov source file/project-chat record and operational board/workplan before changing any [LOCKED] architecture detail.

No user action is required.


## Final docs-head and device readback

- Final branch head before this handoff update: `9da3ce4c552cbefdde7e515cf215df024311451c`.
- Exact docs-head CI run `46226668397`: PASS — Python 3.13 full M1 suite 67/67; DATA 36/36 on Python 3.13 and 3.14.
- Legacy workflow run `46226668421`: PASS — DATA 36/36 on Python 3.13 and 3.14; BASE/training/baselines 25/25 on Python 3.13.
- Latest private V13OBS #115 is still the historical 2026-11-24 `STOPPED_BY_USER` snapshot. #1904's 2026-11-28 updates report no fresh authenticated device receipt; updater UNKNOWN. Historical UP_TO_DATE metadata is not current installation proof. REDMI_UNVERIFIED; no device action was attempted.
- The 2026-11-28 architecture-alignment handoff comment on #1984 was read and used as the recovered summary of the 23-Nov project conversation. The exact M1a–M1c PDF and full transcript remain unavailable.
- The current shared workboard/workplan are not present on this isolated M1 branch. The older continuity-branch copies at 8d93236 end at Nov-23 run-11/12 and do not incorporate the new M1 architecture correction. Boss/Integrator must restore/synchronize the authoritative shared records after an immutable backup.
