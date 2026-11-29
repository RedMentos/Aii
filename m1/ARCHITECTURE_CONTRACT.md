# M1 architecture contract

**Source:** user-supplied direction in the 2026-11-28/29 project instructions.  
**Status:** the statements below are binding at the level stated; implementation details remain open.

## Binding direction

1. **One integrated knowledge system.** Human-like and world-related knowledge are not separate knowledge domains or separate systems. One system can process what it knows in different, creative, individually adapted and sometimes conflicting ways.
2. **Distributed recurrent dynamics.** Processing is distributed, recurrent, parallel and state-dependent. It is not a turn-taking sequence of isolated chatbots, a fixed A→B→C pipeline, or one single feedback loop.
3. **State-dependent reuse.** Reused weights can produce different activations and outputs depending on the current internal state.
4. **No architecture-level loop cap.** Loops are normal processing, not a preselected maximum number of passes. Loop depth, continuation and termination must be empirically investigated. Do not add learned halting, early exit or efficiency penalties before useful trajectories are demonstrated.
5. **Observe before optimizing.** Initially expose a broad set of internal states and activity traces. Do not prematurely compress or remove internal dynamics for efficiency.
6. **Plasticity and growth.** Genuine numeric weight changes and the ability to grow or restructure are central research goals. They require measurable parameter changes, persistence, retention, restart/reload, rollback and task-level before/after evidence.
7. **Context changes processing.** Context and world knowledge must influence internal processing and state transitions, not only supply longer text prompts.
8. **Attributable learning signals.** Investigate learning signals or penalties from retrieval errors, forgetting, contradictions and user corrections. Attribute them using source provenance and relevance; test false-positive controls so a mistaken retrieval or correction does not corrupt unrelated knowledge.
9. **External safety authority.** OS permissions, consent, privacy, stop controls and other hard capability boundaries must remain outside the model's self-editing authority.
10. **Biological inspiration only.** Use biological cognition as an organizational inspiration where useful; do not attempt a complete biological simulation and do not introduce biological survival or self-preservation drives.

## Explicit exclusions

- M1 is not an extension, refactor or continuation of V13/V14.
- The V13/V14 organ names, routing, model roles, age gates, runtime and code are not M1 architecture decisions.
- The isolated `v14/m1` and `experiments/m1` time-series forecasting experiments are not the new M1 system.
- Do not treat a symbolic message bus, a longer prompt, a sequence of chatbots or one fixed feedback loop as equivalent to integrated recurrent cognition.
- Do not invent separate Human Model, World Model, Self-State or World-State systems. Different processing perspectives/learning targets do not imply separate knowledge domains.

## Still open

The exact model family, predictive objective, data domains, input modalities, memory representation, local learning rule, training curriculum, resource target, runtime, deployment platform and first user-facing capability are not fixed by this contract. JEPA, eligibility traces and particular recurrent architectures remain research candidates unless confirmed by direct M1 user decisions.

The original user-authored M1 conversation transcript is not available in this workspace. Prior assistant summaries of a DATA→BASE→PROBE sequence or M1a/M1b/M1c schedule are not treated as binding decisions.
