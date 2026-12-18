# RS1 persistent predictor: local reproduction follow-up — 2026-12-18

Status: [RESEARCH] / [NICHT IMPLEMENTIERT] product integration.

## Repository state inspected
- PR #2606 remains open and Draft: https://github.com/RedMentos/Aii/pull/2606
- Branch: `research-perception/rs1-jepa-persistent-adaptation-review-20261217`
- Code-bearing implementation is the persistent GRU/replay/checkpoint learner described in the PR.
- Current branch readback included `AGENTS.md`, `research/RS1_CANONICAL.md`, the learner, its six-test pytest module, and the 2026-12-17 research review.
- RS1 remains the active new build direction. The older V14 files on the default branch are stale/incomplete relative to the current RS1 work; no V14 master was changed.

## Local focused reproduction
Environment: LOCAL_LINUX, CPython 3.13, PyTorch available in the execution environment.

Because a Git checkout could not be established in this run, the learner and test module were reconstructed from the exact GitHub readback into an isolated temporary directory. This is a source-equivalent reproduction, **not** an exact checkout test.

- `python -m py_compile rs1_persistent_predictor.py test_rs1_persistent_predictor.py`: PASS (exit 0).
- `python -m pytest -q test_rs1_persistent_predictor.py`: PASS, 6 passed in 3.29s.
- Startup emitted an unrelated spreadsheet-runtime warmup traceback after the successful commands; it did not change either command's zero exit status.

## Sequential recurring-regime probe
Synthetic controlled transition stream; 3 seeds (3, 11, 23), each with two opposite linear transition regimes A/B. One shared recurrent predictor; 4 sequential episodes A→B→A→B; 12 optimizer updates per episode; replay capacity 8, replay batch 4; held-out evaluation batches fixed per seed.

| Seed | A MSE before → after | B MSE before → after | Updates |
|---:|---:|---:|---:|
| 3 | 1.108 → 0.551 | 1.126 → 0.752 | 48 |
| 11 | 1.173 → 0.665 | 1.180 → 0.809 | 48 |
| 23 | 1.075 → 0.681 | 1.079 → 0.834 | 48 |

This is evidence that a shared predictor can reduce error on both simple synthetic regimes after interleaved exposure. It is **not** a causal attribution of replay benefit: there was no matched frozen/reset/no-replay ablation in this probe. It also does not establish robust retention, generalization, JEPA, or real-world learning. Replay contains only the latest 8 batches, so the experiment does not preserve balanced regime coverage by design.

## Findings / next experiment
1. The six focused persistence/negative tests reproduce successfully in a source-equivalent local harness.
2. The current learner's replay policy is FIFO-last-N, not regime-balanced. A recurring A/B stream can still improve both held-out losses here, but this small run cannot show that it prevents forgetting.
3. Next discriminating test: identical seeded streams and initialization across frozen, reset-per-episode, persistent FIFO replay, persistent balanced replay, and persistent no-replay. Evaluate both regimes after every episode, report per-regime transfer/forgetting, parameter delta, gradient norm, replay bytes and checkpoint bytes over at least 3 seeds.
4. Keep the model research-only until that ablation and a real sequential data path exist. No runtime consumer, JEPA encoder/EMA, product persistence path, CI, Android or Redmi validation is established by this note.

## Device/deployment
- TERMUX/REDMI: REDMI_UNVERIFIED; no device connection or private receipt.
- CI: not run in this follow-up.
- Release/deployment: NOT_RELEASED. No updater request, model download, weight swap or device mutation.
