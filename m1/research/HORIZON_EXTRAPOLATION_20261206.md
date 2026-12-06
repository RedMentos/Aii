# M1 recurrent horizon extrapolation — 2026-12-06

## Question
Does a shared event-driven GRUCell trained on 16-step trajectories remain useful when the same learned recurrent state is rolled forward for much longer sequences?

## Method
- Reused the M1 synthetic 13-position ring task and event vocabulary (KEEP / SET_FORWARD / SET_BACKWARD).
- Fixed training unroll: 16 steps; AdamW, 500 updates, batch 128, learning rate 0.003.
- Three independent initialization/data seeds: 23, 37, 53.
- Evaluated 512 generated trajectories at each horizon: 16, 32, 64, 128, 256, 512.
- Exact experiment code is the new `test_horizon_generalization.py`; it imports the existing `state_transplant_probe.py` implementation from the parent branch.

## Result (LOCAL_LINUX scratch; CPython 3.13.5, PyTorch 2.10.0+cpu, CPU)
| Seed | 16 | 32 | 64 | 128 | 256 | 512 |
|---:|---:|---:|---:|---:|---:|---:|
| 23 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 0.9984 | 1.0000 |
| 37 | 1.0000 | 0.9998 | 0.9983 | 0.9903 | 0.9912 | 0.9789 |
| 53 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |

- Targeted pytest: 1/1 PASS (15.64 s).
- Python compile: PASS.
- No fixed maximum depth was imposed; 512 recurrent steps were evaluated after training only to depth 16.

## Interpretation
This toy recurrence does not show catastrophic drift over a 32x longer horizon on these seeds. It is evidence only for this highly structured finite-state ring task. It does **not** show general long-horizon reasoning, real-world transfer, robust state dynamics under changing goals, or utility in the production runtime. One seed's accuracy falls to 97.89% at 512 steps; that residual error matters and must not be hidden by the aggregate.

## Next experiment
Use source-disjoint transition families and non-periodic event-conditioned tasks; compare event-conditioned state retention with explicit context re-injection, and report per-seed/per-horizon calibration plus reset-state controls. Do not lock M1 architecture or add halting/compute penalties from this result.

## Evidence boundary
No Android/Termux/Redmi test, no production consumer, no model deployment, no real-world data, no official V14 master/ledger edit. The 23-November V14 consolidation PDF/chat source remains unavailable in this checkout context; no missing decisions are reconstructed here.
