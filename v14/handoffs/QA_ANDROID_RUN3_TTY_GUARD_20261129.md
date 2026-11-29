# QA Android run 3 — local TTY gate for companion actions

Date: 2026-11-29

## Finding

The current Core open_url branch (18e1c20d309b633f3a0e3a637000456480844130) has the Android companion action path but does not include the direct controller-level interactive-TTY guard from the sibling #2571 ancestry. The Operator.run origin parameter is a caller assertion and has a trusted default; it is not a substitute for checking the actual Termux file descriptors at the capability boundary.

Without a controller-level gate, direct calls to trust, launch or open_url can pass the local broker approval path from a non-interactive process. The Android companion still has its separate visible consent dialog; this finding concerns the missing first local-Termux boundary, not a bypass of the Android dialog.

## Change in this QA branch

- Fail closed unless both stdin (fd 0) and stdout (fd 1) are interactive TTYs.
- Apply the gate before trust persistence and before every action submission, covering both launch_app and open_url.
- Add a regression test for non-TTY direct controller calls; assert no trust record, ActionIntent packet or transport submission is produced.
- Keep ordinary unit tests deterministic by explicitly stubbing the local TTY predicate.
- Refresh the exact source → UI builder → recovery → stage → RuntimeDeploy hash chain bottom-up.

## Verification boundary

- Full local repository test suite: NOT_RUN; no local Aii checkout is mounted in this execution environment.
- Targeted hosted CI: pending after PR creation.
- Parent Core branch #2576 already has unrelated failing frame-ingress and staged/integrated checks; those remain separate blockers and are not represented as fixed here.
- Actual Android companion UI, installed Redmi runtime and physical device action: REDMI_UNVERIFIED.
- Release status: NOT_RELEASED.

## Next action

Run the focused companion runtime tests and exact staged/source-pin workflows on this branch, then have Boss/Integrator port this QA guard into the selected converged Core ancestry. Do not merge or deploy while parent integration gates remain red.