# RS1-0 source-disjoint rule fixture

Status: [BOOT] research fixture; not a trained model, learner, or runtime consumer.

This small stdlib-only substrate creates deterministic finite-state transition
rules, assigns entire rule tables to disjoint train/validation/test splits,
and emits reproducible episodes with support examples, event gaps and noisy
observations. Rule tables are fingerprinted from canonical bytes. A deliberate
leakage negative control is included in the tests.

Run from this directory:

```sh
PYTHONPATH=. python -m pytest -q tests
```

Limitations:
- The fixture currently uses permutation transition tables and does not yet
  implement partial-observation aliasing, causal rare-event labels, or a neural
  learner.
- It does not compare recurrent vs reset baselines or prove generalization.
- Next step: add a minimal trained shared-state recurrent baseline and
  matched-data fixed-vs-sampled unroll comparison, then run the four OOD axes
  from the RS1 recurrence audit.
