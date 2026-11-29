# V14 — isolated rebuild

**Active implementation:** \`v14/m1/\`  
**Status:** [ENTWURF] — no M1a/M1b/M1c gate is claimed as passed.

## Separation and preservation

The complete pre-rebuild repository root — including the previous V14 project, V13 source, documentation, CI workflows, experiments and supporting files — is preserved as one tree-level archive under \`archive/LEGACY_PRE_REBUILD_20261123/\`. See \`archive/ARCHIVE_MANIFEST.md\` for the recovery map.

The previous full V14 master is preserved at \`archive/LEGACY_PRE_REBUILD_20261123/v14/V14_MASTER_BLUEPRINT_AND_RESEARCH_20261119.md\`. The unchanged historical V13 Canon is preserved at \`archive/LEGACY_PRE_REBUILD_20261123/v13/blueprint/V13_v10.16.1_WORK_HANDOFF_SINGLE_SOURCE_B3_HARDENED.md\`.

Immutable snapshot: branch \`backup/pre-v14-data-rebuild-20261123\`, commit \`32373358983a16560af60f4283e9ad0dc448b5a4\`, original repository-root tree \`5b8e8842331ed45f006fcfd8f265f5fd739bcf6a\`.

This branch is an isolated V14 M1 experiment workspace. \`v14/m1/\` does not replace the complete V14 architecture or the old runtime. The full V14 project remains preserved in the archive until a separate, explicit integration plan is reviewed.

## Current M1 implementation

- \`m1/data.py\` and \`m1/array_data.py\`: strict UCI parser, chronological split, bounded-memory ingestion, common X/S/calendar input bundle, lazy windows and hash-gated test access.
- \`m1/base.py\`: shared token encoder, EMA target encoder, JEPA predictor G(F^T(z)), Direct-MAE control, frozen probe, VICReg control and shared/unshared predictor budget helpers.
- \`m1/training.py\`: bounded JEPA, VICReg, Direct-MAE and frozen-probe train/validation loops; test split remains locked.
- \`m1/baselines.py\`: persistence, seasonal persistence, train mean/median, L1/Ridge, raw-window, random-encoder and raw-GRU controls.
- \`m1/evaluation.py\`: streaming per-origin primary-channel errors and paired temporal-block bootstrap. The primary channel is selected from DataConfig; secondary channels are reported separately.
- \`m1/test_*.py\`: synthetic structural, gradient, baseline, data and evaluation tests. These are not a real UCI run and do not prove general cognitive behavior.
- \`m1/README.md\`: detailed M1a/M1b protocol, open M1c research boundary and evidence requirements.

The recurrent predictor now accepts any positive T. The initial M1b sweep T=1/2/4 is an experiment design, not an architectural maximum. T>4 is structurally supported but not yet empirically accepted. Adaptive halting remains deferred until useful trajectories are demonstrated.

## Next sequence

1. Run the exact V14 M1 test suite on Python 3.13; run DATA tests on both Python 3.13 and 3.14. Record exact environment and results.
2. Finish the primary-channel metric and variable-depth review, then complete the full BASE/PROBE capacity and validation-budget audit.
3. Add explicit M1b activity-trace instrumentation and compare shared recurrence against compute-/parameter-matched unshared controls.
4. Lock M1a preregistration before the validation pilot: five seeds, Global_active_power primary MAE over 15–60 minutes, secondary channels reported separately, temporal-block paired CIs, and checkpoint reload equivalence.
5. Only after M1a/M1b trajectories and retention are demonstrated, begin M1c local eligibility-rule experiments against BPTT with delayed-signal negative controls.

## Evidence and integration boundaries

A separate clean-room experiment under \`experiments/m1/\` produced a GitHub Actions UCI validation-only artifact on 24 November 2026. It is external exploratory evidence, not a run of this active \`v14/m1/\` implementation and not an M1 acceptance result. Its protocol and metric deviations are documented in \`V14_RESEARCH_LEDGER.md\`.

No active M1 code is deployed to Android. Termux/Redmi runtime, local microphone/screen perception, model update, and device-control integration remain REDMI_UNVERIFIED. No production model or installed weights were changed.

## Missing source material

The full 23-November M1a–M1c source document and associated project-chat transcript were not located in the active branch or Library during this run. The 19-November archived master and the active M1 README are available, but neither substitutes for the missing 23-November source. The new research/user-action files are explicitly limited, dated supplements; they do not reconstruct missing historical documents.

The older operational files \`V14_LIVE_WORKPLAN.md\`, \`V14_TEAM_OPERATING_SYSTEM.md\`, \`V14_WORK_BOARD.json\` and \`V14_CANON_COVERAGE_INDEX.md\` are also absent from the active branch. Their archived predecessors remain immutable. Restore the actual current files rather than synthesizing replacements.

No code in this directory is described as implemented-and-validated until code, real state/data path, persistence, tests, telemetry and ablation evidence exist.
