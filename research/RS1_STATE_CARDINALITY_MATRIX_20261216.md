# RS1-0: separate state-cardinality and rollout-horizon effects — 2026-12-16

Status: [RESEARCH] reproducible local synthetic factorial diagnostic; [NICHT IMPLEMENTIERT] product runtime.
Parent: PR #2604 / `research-perception/rs1-state-coverage-followup-20261214` at `d94ffbc5dd30184c320ccfd932c0dc288711fbbb`.
This branch adds a vectorized diagnostic and correctness tests; it does not modify the product model or any other agent's branch.

## Why this experiment

The preceding 8-state result changed two things relative to the 4-state result: the number of possible support rules and the amount of recurrent state information the model must encode. That is not a clean test of the unexplored-states hypothesis, which concerns distributions of attainable recurrent hidden states as rollout proceeds. A larger rule family can fail because support encoding is harder, even if query horizon generalization is unchanged.

This diagnostic holds the training recipe, hidden width, optimizer, support completeness, batch, training unroll and seed fixed while crossing:
- rule cardinality: 4 vs 8 states;
- evaluation query horizon: 8 vs 64 steps.

The sampler is vectorized for the expensive support construction and deterministic per seed. Query generation remains sequential because each event depends on the preceding state.

## Exact LOCAL_LINUX result

Environment: CPython 3.13.5, PyTorch 2.10.0+cpu, NumPy not required, CPU, one Torch thread.

Command:
`python rs1_state_coverage_matrix.py --steps 1800 --seed 71 --hidden 128`

| States | Final loss | Parameter Δ L2 | Horizon 8 accuracy | Horizon 64 accuracy | Train seconds |
|---:|---:|---:|---:|---:|---:|
| 4 | 0.002518 | 53.3478 | 1.0000 | 0.9565 | 12.50 |
| 8 | 0.855262 | 66.7615 | 0.6865 | 0.5163 | 15.52 |

The result reproduces the qualitative state-cardinality failure under a faster, matched diagnostic. Both cells changed parameters substantially; the 8-state failure is not simply a missing optimizer update.

Tests on the exact source subsequently committed:
- `python -m py_compile rs1_state_coverage_matrix.py test_rs1_state_coverage_matrix.py` — PASS.
- `pytest -q` — 2/2 PASS (1.02 s).
- Sampler determinism, complete bijective support, query target replay, 8-state forward shape and finite logits are asserted.

## Interpretation and limits

The 4→8 drop is strong evidence that the current small GRU recipe does not scale to the larger *rule-storage/cardinality* task. It is not yet evidence that hidden-state coverage is the cause. The 64-step drop within the 4-state cell is a distinct rollout-horizon signal, but one seed and one trained checkpoint are insufficient for a generalization claim. No state-passing, Gaussian initialization, TBTT or state-distribution intervention was tested here.

Buitrago Ruiz & Gu, *Understanding and Improving Length Generalization in Recurrent Models*, ICML 2025 / PMLR 267, pp. 5856–5874, proposes interventions that expose recurrence to attainable-state distributions (random/fitted Gaussian initialization, state passing, TBTT). Its main evidence concerns length generalization in evaluated SSM/linear-attention language models; it does not establish that those interventions fix support-rule induction in this GRU task. The next experiment must therefore separately measure:
1. support-rule cardinality at fixed short horizon;
2. query horizon at fixed cardinality;
3. state-passing/TBTT intervention versus zero-init baseline;
4. zero/reset-state negative control;
5. multiple seeds and matched optimizer/update budgets.

Primary source: https://proceedings.mlr.press/v267/buitrago25a.html
Paper status: peer-reviewed ICML 2025 proceedings. No code, weights, data or dependencies imported from the paper.

## Next

Implement a state-passing / truncated-query training ablation only after a matched multi-seed baseline is in place. Preserve the zero-initialized path as a control. Do not interpret this research probe as JEPA, continual between-episode weight learning, natural-world generalization, runtime integration, Android, or Redmi proof.


## Additional seed check — 2026-12-16

A shorter matched run was completed for seed 11 at 1,200 updates (same 128-unit model, batch 64, train horizon 8, evaluation horizons 8/64):

| States | Final loss | Parameter Δ L2 | Horizon 8 accuracy | Horizon 64 accuracy | Train seconds |
|---:|---:|---:|---:|---:|---:|
| 4 | 0.015919 | 51.4421 | 1.0000 | 0.9782 | 8.31 |
| 8 | 1.145598 | 56.0675 | 0.5483 | 0.5741 | 10.23 |

This independently reproduces the cardinality gap at a second seed and lower matched update budget. A subsequent shell loop attempted seed 23 but the outer 60-second execution window ended before it returned metrics; seed 23 is BLOCKED, not a result. These two seed observations remain exploratory and do not establish statistical robustness.
