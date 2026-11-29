# V14 User Next Action — recovery supplement

**Updated:** 2026-11-29  
**Status:** no user action required.

This file is a dated supplement because the expected current V14_USER_NEXT_ACTION.md was absent from the active branch. It does not reconstruct missing historical handoff content.

## Verified current state

- The active workspace is the isolated V14 M1 experiment under v14/m1. It is not the complete cognitive system and is not deployed to Android.
- The recurrence code no longer imposes T in {1,2,4} as an architecture limit. Those values remain the initial M1b experiment sweep. T>4 is structurally supported but not empirically accepted.
- The primary forecast metric now selects DataConfig.primary_channel and reports other channels separately. Per-origin primary-channel errors feed the paired temporal-block bootstrap.
- M1c local eligibility learning remains [RESEARCH]/[OPEN]; no M1c weight update is implemented.
- A separate clean-room UCI pilot did not pass its primary forecast gate. It is not evidence for the active V14 M1 architecture.
- The full 23-November M1a–M1c source document and project-chat transcript remain unavailable in the active branch/Library. The current user-supplied architecture correction remains authoritative; missing historical details have not been reconstructed.

## Next team action

1. Verify the new V14 M1 CI workflow and repair failures.
2. Add accurate actual-batch/encoder-call telemetry and explicit activity traces.
3. Complete the five-seed M1a validation with Global_active_power as the primary endpoint, secondary channels separate, per-origin paired CIs, and checkpoint reload equivalence.
4. Continue M1b compute-/parameter-matched recurrence tests, then evaluate M1c against BPTT with delayed-signal negative controls.

No production model, weights, installed model, Android permission, device data or deployment state was changed. No model download or device action is requested.


## 2026-11-29 follow-up — verified state

- Research/Perception PR: [#2582](https://github.com/RedMentos/Aii/pull/2582), draft and stacked on Boss PR #2452; it must not be merged independently of its parent.
- Exact head: `6cd4e12a6fae76bde34614829ca0c4c8e1977d0e` at the end of the code/test checkpoint; subsequent documentation commits are on the same branch.
- Code: `v14/m1/base.py` now exposes opt-in shared/unshared/JEPA recurrent activity traces and fixes the T-dependent unshared parameter-count formula. Tests cover output parity, gradient flow, T=12 traces and summary telemetry.
- Regression fixes: the streaming fixture now has a nonempty validation range; float32 comparisons use measured tolerances; the inherited Python 3.14 data workflow no longer imports the PyTorch-dependent evaluation module.
- Exact CI at code checkpoint: run `46226245832` PASS (Python 3.13 full M1 suite: 67 tests; DATA: 36 tests on Python 3.13 and 36 on Python 3.14). Legacy workflow run `46226245805` PASS (Python 3.13 DATA 36 + BASE/training/baselines 25; Python 3.14 DATA 36).
- LOCAL_LINUX scratch equivalence checks PASS, but exact local repository checkout/tests remain BLOCKED because GitHub DNS did not resolve. CI is the exact repository test evidence.
- M1 remains [ENTWURF]: no preregistered five-seed UCI M1a result, no accepted M1b forecast gain, no M1c parameter-specific eligibility update, no persistent trace sink, and no checkpoint/restart or retention proof.
- Redmi/Termux: REDMI_UNVERIFIED. No device is connected to this run; no deployment, installed-model change, weight change, permission change or user-data action occurred.
- The exact 23-November M1a–M1c source PDF remains unavailable in the active branch, Library and repository-tree search. The full project-chat transcript is unavailable, but the 2026-11-28 architecture-alignment handoff comment on issue #1984 records the recovered “KI Ziele verstehen (4)” decisions; it was read and used as the binding summary. It confirms one shared knowledge system, state-dependent distributed recurrence without a fixed loop cap, JEPA as part of real weight learning, internal/self-state learning, structural growth, context-conditioned dynamics and external human-controlled safety boundaries. No missing PDF/transcript content was invented. `V14_WORK_BOARD.json` and `V14_LIVE_WORKPLAN.md` are absent from this isolated branch, so this file is a dated supplement, not a replacement board/workplan.

### Next concrete action

1. Boss/Integrator: merge or otherwise stabilize parent PR #2452 first, then rebase this draft #2582 onto the exact integrated parent SHA and rerun the full matrix.
2. Research/Perception: add actual-yielded-batch and encoder-call manifest telemetry, then execute the preregistered five-seed M1a validation with Global_active_power as the primary channel, per-origin paired temporal-block intervals, secondary channels separate, and checkpoint reload equivalence.
3. Only after M1a/M1b trajectory evidence, prototype M1c parameter-specific eligibility against BPTT with shuffled/delayed-signal negatives, persistent weight diffs, restart, retention and regression evidence.
4. Restore the real 23-Nov source file/project-chat record and current operational board/workplan from their authoritative source before changing any [LOCKED] architecture detail.

No user action is required.


## Final verification update — 2026-11-29

- Final branch head: `9da3ce4c552cbefdde7e515cf215df024311451c`; the handoff/ledger/next-action files were committed and read back.
- Docs-head CI: run `46226668397` PASS (67 full M1 tests on Python 3.13; DATA 36/36 on Python 3.13 and 3.14). Legacy run `46226668421` PASS (DATA 36/36 on both versions; BASE/training/baselines 25/25 on Python 3.13).
- Latest private V13OBS #115 remains the historical 2026-11-24 `STOPPED_BY_USER` snapshot. #1904's 2026-11-28 updates report no fresh authenticated receipt. Updater UNKNOWN; REDMI_UNVERIFIED; NOT_RELEASED. No device action was attempted.
- The recovered 23-Nov project-chat decision summary was read from the 2026-11-28 architecture-alignment handoff comment on #1984. The full M1a–M1c source PDF and full transcript remain unavailable. The old continuity-branch board/workplan at 8d93236 are Nov-23 run-11/12 records, not a current M1 board; Boss/Integrator must restore and synchronize the authoritative shared board/workplan.
