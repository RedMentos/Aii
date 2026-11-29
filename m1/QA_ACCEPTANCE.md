# M1 QA and acceptance principles

No whole-system or learning claim is accepted from a file existing or a synthetic test passing.

## Processing and trajectory evidence

- Exercise multiple initial internal states through the same reused weights.
- Record per-step state/activation traces without imposing a fixed architecture-level depth cap.
- Compare trajectories across several depths and contexts; report quality, stability and compute separately.
- Preserve the full trajectory for analysis before introducing any learned continuation/termination policy.
- Test that context changes internal state evolution, not only the length or content of a prompt.

## Learning evidence

- Show a real numeric parameter delta attributable to a specified learning signal.
- Show the data/event/source lineage that generated the signal.
- Compare against no-update, shuffled-signal, delayed/wrong-source and false-positive controls.
- Measure the intended task before and after learning, plus unrelated/previous-task retention.
- Save and reload the updated state; verify exact or declared-tolerance equivalence after restart.
- Exercise rollback and prove it restores the prior accepted state.
- Distinguish activity telemetry from parameter-specific eligibility and from an actual optimizer/update.

## Context, retrieval and correction

- Test correct retrieval, wrong retrieval, missing retrieval, stale context, contradictory sources and explicit user correction.
- Verify that the update affects only relevant state/parameters and that unrelated knowledge is not corrupted.
- Track false-positive updates and forgetting, not just successful updates.
- Preserve provenance and uncertainty through processing and learning.

## Safety and authority

- The model cannot grant itself OS permissions, override consent, remove the stop control or expand its own external authority.
- Test revocation, stop, rollback and privacy boundaries independently from model behavior.
- Do not add biological self-preservation objectives.

## Evidence labels

Every report must state the exact environment and distinguish:
- source/specification only;
- synthetic/unit/integration tests;
- real-data experiments;
- native local execution;
- actual target-device execution;
- accepted user-visible behavior.

Hosted CI is not local-native evidence. Synthetic data is not real-data utility. A model parameter change is not proof of task improvement. A passing unit test is not proof of the whole cognitive system.
