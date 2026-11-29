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
