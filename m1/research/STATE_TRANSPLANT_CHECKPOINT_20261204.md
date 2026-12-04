# M1 event-state transplant checkpoint — 2026-12-04

**Status:** [RESEARCH] / [ENTWURF]. No architecture choice is locked.

## Question

Does an event-driven recurrent state preserve enough context to continue a trajectory after the external context events stop, and is that behavior distinguishable from a reset-state baseline?

This follows the two existing lines without treating either as an architecture decision: the context-switch probe's KEEP/SET event stream and the context-delivery/state-transplant probe's distinction between computed, retained and reusable state.

## Method

- One shared GRUCell, 48 hidden units, reused at every step.
- 13-position ring; event vocabulary: KEEP, SET_FORWARD, SET_BACKWARD.
- Training: 500 AdamW/BPTT updates, batch 128, 16-step sequences, switch probability 0.15, seed 23.
- After training, two opposite 8-step prefix histories create two hidden states. Both receive the identical 16-step all-KEEP suffix, with no new context event.
- Compare each continuation with its own expected position trajectory, then compare against a reset-state baseline. Record hidden-state distance and numeric parameter delta.
- No halting policy, loop cap, task-specific external state cache, or architecture decision.

## LOCAL_LINUX result

CPython 3.13.5, PyTorch 2.10.0+cpu, CPU; one thread during training.

- `python -m pytest -q m1/research/test_state_transplant_probe.py`: **3/3 PASS**.
- Parameter delta L2: **28.3008616**; final training loss: **0.0162285**.
- Source A continuation accuracy: **100%**; source B: **100%**.
- Same suffix with reset state: **5.08%** accuracy against source A trajectory.
- Mean prefix hidden-state L2 gap: **7.82945**.
- The test includes a 513-step trace and verifies finite states, distinct context trajectories and no inference-time parameter mutation.

## Interpretation and limits

This is a small mechanism result: an event-conditioned hidden state can carry context through a later interval in which no further context token is supplied. It is stronger than measuring only that two prefixes create different states, because each transplanted state is tested on a held suffix and compared with a reset control.

It does **not** show that state transfers across tasks, that a model can infer context from natural inputs, that a delayed learning signal is correctly attributed, or that the system has persistent continual learning. It remains one synthetic ring task and one training seed. The next falsifiable step is source-disjoint task transfer / retention with correct-source, shuffled-source, delayed-source and no-update controls, not another ring variation.

## Coordination

- Built on exact #2590 head `16e6aa4b6edcc3dbdc26a182274f3e7178c487fb`.
- Parent chain remains #2590 → #2589 → M1 bootstrap; this PR is a dependent draft and must not be merged independently of its parent.
- The 23-November V14 concept PDF and full project chat are not available as bytes in the active workspace. No missing material is reconstructed. This experiment follows the checked M1 contract and direct user instructions only.
- No runtime, deployment, model swap, external download, device permission or user data was changed. REDMI_UNVERIFIED.
