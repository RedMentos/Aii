# RS1-0 follow-up: state coverage and support-conditioned recurrence — 2026-12-14

Status: [RESEARCH] local synthetic probe; [NICHT IMPLEMENTIERT] product runtime.
Parent evidence: PR #2603, head `f3d1f6fe37096e424e84c38a4b2d2b6b2208513c`.
This is a stacked research note, not a modification of another agent's branch.

## Why this follow-up exists

The #2603 four-state GRU result demonstrates support-conditioned hidden-state use on a narrow task, but its rule family has only 24 permutations and those rules recur between training and evaluation. The experiment's own report correctly says this is not source-disjoint rule generalization. The next question is whether the result survives a larger rule space and longer trajectories, and whether failures track recurrent-state coverage rather than merely insufficient optimization.

## New local probe

Environment: LOCAL_LINUX / CPython 3.13.5 / PyTorch CPU / NumPy / one Torch thread. This is a separate diagnostic script executed in the notebook, not a committed repository test.

- Model: shared-weight GRUCell, hidden width 64, 8-state permutation transition rule.
- Per episode: all eight source→destination support pairs, randomized order; query is an event/no-op trajectory; target is the exact resulting state.
- Training: 1,800 AdamW steps, batch 64, unroll 8, learning rate 0.002, seed 71.
- Evaluation: 4 × 256 fresh episodes at horizons 1, 8, 16, 32, 64, 128, 256.
- Negative control: reset hidden state before every query token.

Results:
- Final training loss: 1.1635.
- Accuracy: horizon 1 0.405; 8 0.566; 16 0.577; 32 0.548; 64 0.506; 128 0.473; 256 0.445.
- Reset-state control: horizon 8 0.349; horizon 64 0.347.

Interpretation: this configuration did **not** learn the 8-state task adequately. Recurrent state adds only a modest margin over the reset control; it is not evidence of useful long-horizon transfer. This is a meaningful negative result: scaling the support-rule family from 4 to 8 states makes the earlier success disappear under the same basic training recipe.

A follow-up attempt with hidden width 128 and 6,000 steps was automatically interrupted at the 60-second execution ceiling during data generation/training. It produced no valid metrics and is recorded as BLOCKED, not as a result.

## Research connection

1. Buitrago & Gu, *Understanding and Improving Length Generalization in Recurrent Models*, ICML 2025 / PMLR 267, pp. 5856–5874. The paper's unexplored-states hypothesis argues that recurrent models fail at longer contexts when training covers too little of the attainable recurrent-state distribution. It reports state-coverage interventions (Gaussian initial states or initial states taken from other sequences) and large context extrapolation after 500 post-training steps in its evaluated recurrent model families. This is a hypothesis to test in RS1, not a guarantee that the same intervention transfers to a GRUCell or rule-induction task. Primary source: https://proceedings.mlr.press/v267/buitrago25a.html
2. Fu et al., *LLMs Learn Better In-Context from Rules than from Examples*, EMNLP 2026, pp. 39279–39313. Across five tasks, rule descriptions generally produced more reliable in-context learning than demonstrations alone; the advantage was smaller for distribution-sensitive or parametric-knowledge tasks. This motivates separating explicit-rule support from example-only support in later probes, but the result concerns LLM prompting and does not prove learned recurrent memory. Primary source: https://aclanthology.org/2026.emnlp-main.1722/
3. Behrouz et al., *Titans: Learning to Memorize at Test Time*, NeurIPS 2025. The work combines a learned neural long-term memory with attention and distinguishes transient recurrent state from learned memory parameters. It is relevant as a later comparator for persistent adaptation, not a drop-in implementation for this tiny GRU experiment. Primary source: https://proceedings.neurips.cc/paper_files/paper/2025/hash/a4ca07aa108036f80cbb5b82285fd4b1-Abstract-Conference.html

## Next discriminating experiment

Do not simply increase hidden width and training steps. Build a factorial comparison on the same 8-state episodes:
- training query horizons: fixed 8 versus a mixture spanning 1–64;
- support: complete versus 50% partial versus 25% partial;
- support integrity: correct versus shuffled destinations versus contradictory duplicate evidence;
- initial-state coverage: zero versus bounded Gaussian perturbation versus detached final state sampled from another episode (only where task semantics permit);
- controls: reset-per-query, no-support, and wrong-support;
- report per-horizon exact accuracy, loss, hidden-state norm/variance/effective rank, parameter delta, seed variance and wall-clock.

The decisive metric is not only longer-sequence accuracy: the model must be sensitive to correct support, reject corrupted support, and retain the rule over query time. If state-coverage augmentation improves horizon but harms support discrimination, it is not a valid win.

## Evidence boundaries

- [gemessen] The 8-state 1,800-step diagnostic above ran locally and failed to reach useful accuracy.
- [BLOCKED] The 6,000-step follow-up was interrupted before producing metrics.
- No formal pytest, committed implementation, data persistence, runtime consumer, JEPA objective, online between-episode weight update, Android/Termux run, or Redmi measurement was performed.
- REDMI_UNVERIFIED; NOT_RELEASED.
