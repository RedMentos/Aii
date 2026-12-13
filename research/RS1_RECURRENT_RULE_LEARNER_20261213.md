# RS1-0 learned recurrent rule induction — 2026-12-13

Status: [RESEARCH] runnable learned-mechanism probe; [NICHT IMPLEMENTIERT] in product runtime.

## Question

Can a small shared-weight recurrent core retain a rule supplied in an episode's support observations and use it over a query trajectory, rather than succeeding from the current input alone?

## Method

- One 64-unit GRUCell reused for all support and query tokens; categorical readout over four states.
- Each episode samples a random permutation transition rule and presents all four source→destination pairs in a randomized support order. With four states there are only 24 possible rules, so train/evaluation are **not rule-source-disjoint**; this probe tests support-conditioned execution and trajectory retention, not rule-OOD generalization.
- Query tokens encode current state plus an event/no-op bit. The target is the exact post-event state at every step.
- Training: 1,800 AdamW updates, batch 64, unroll 8, learning rate 0.002; seeds 11, 23, 37.
- Evaluation: 256 fresh episodes per horizon (1, 4, 8, 16, 32, 64), generated from separate deterministic seed streams. Because the rule family has only 24 permutations, rule instances can recur across training and evaluation; only episode draws are fresh.
- Negative control resets recurrent state before every query token, removing the support-conditioned state.
- Numeric parameter delta and a serialized state-dict roundtrip are checked.

## LOCAL_LINUX result

Environment: CPython 3.13.5, PyTorch 2.10.0+cpu, NumPy installed, CPU; torch threads set to 1 during training.

- `py_compile`: PASS.
- `pytest -q test_rs1_recurrent_rule_learner.py`: 1/1 PASS in 29.83 s.
- All three seeds passed: final training loss <0.25; learned parameter delta >0.1; accuracy at horizon 1 ≥0.95, horizon 8 ≥0.98 and horizon 64 ≥0.90.
- Reset-state negative control <0.45 accuracy; recurrent condition >0.85 on the same held-out query episodes.
- Exact state-dict save/load reproduces output tensors bit-for-bit.

The test's aggregate assertions are recorded in code; per-seed values from the preceding diagnostic run were:
- seed 11: loss 0.0080; horizon 1/4/8/16/32/64 = 1.000/1.000/1.000/0.998/0.985/0.942
- seed 23: loss 0.0132; 1.000/1.000/1.000/1.000/0.992/0.970
- seed 37: loss 0.0084; 1.000/1.000/1.000/0.998/0.987/0.930

## Interpretation and limits

This is evidence that a small recurrent network can learn to encode and retain a support-specified transition rule in its hidden state, and that zeroing this state removes most of the measured utility. It is not evidence of source-disjoint rule generalization: the four-state rule family contains only 24 permutations and can be seen repeatedly during training. It is a narrow synthetic algorithmic task with only four states and complete support examples. It does not establish transfer to natural observations, large state spaces, open-world reasoning, JEPA, continual weight updates between episodes, retention across process restarts in a runtime, adaptive halting, multimodal perception or mobile efficiency.

The random-permutation family is deliberately simple; exact support is complete and the small rule family is reused. Next discriminating tests should increase state cardinality, add partial/aliased support, hold out event regimes, compare shuffled/wrong support, and test delayed outcome attribution before adding JEPA or online plasticity. The experiment is not a production runtime consumer and must not be counted as a complete RS1-0 substrate.

No model download, model swap, device permission, persistent user data, Android deployment or Redmi test occurred. REDMI_UNVERIFIED.
