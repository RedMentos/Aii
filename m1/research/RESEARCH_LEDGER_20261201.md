# M1 research ledger — 2026-12-01

**Status:** [RESEARCH] / [ENTWURF]; no M1 architecture decision is locked by this entry.

## Source and decision boundary

The active clean-room workspace is m1/clean-room-bootstrap-20261129 at bootstrap commit 339308dd2fe497211da584719798be103a82a9c0. Its AGENTS.md, m1/ARCHITECTURE_CONTRACT.md, m1/OPEN_QUESTIONS.md, and m1/QA_ACCEPTANCE.md were read before this work. M1 remains independent of V13/V14; no legacy code, organ names, routes, runtime or model assumptions were imported.

The user-referenced 23-November V14 overall-concept file was not found in the accessible Library search or in the checked GitHub branches. I did not substitute the older 19-November V14 master or reconstruct the missing file. The full associated project conversation is not available in this workspace. These are source gaps, not permission to reconstruct missing material. This entry therefore relies only on the currently available M1 contract and explicit user direction: one integrated knowledge system; distributed/recurrent processing; state-dependent reuse of shared weights; useful trajectories before halting/efficiency optimization; genuine plasticity and growth as research goals; and external control of permissions and stop authority.

## Research reviewed

### R-001 — Shared weights can perform state-selected computations

- **Source:** Jiaju Wu, Yi Hu, Muhan Zhang, *Shared Weights, Selected Computations: How Looped Transformers Route What Each Loop Does*, arXiv:2609.39892, submitted 2026-09-30. [Paper](https://arxiv.org/abs/2609.39892) · [code/reproduction archive](https://github.com/wjjpku/howloop)
- **Evidence:** controlled synthetic graph-walk tasks. A learned map at the loop boundary steers a frozen shared Transformer block toward different transitions; attention-pattern interventions provide causal evidence for the routing mechanism. Five matched backbone pairs show that intermediate supervision changes which transitions can be selected. Two-step controller composition is useful but order-dependent; at the eighth repeated/mixed controller call, exact match is about 10% in the reported controlled evaluation.
- **Limit:** this is a narrow synthetic graph task, not evidence for general cognition, long-lived memory, continual learning or an integrated knowledge system. It demonstrates state-conditioned selection, not that arbitrary shared weights automatically discover useful cognitive operations.
- **Reuse/license audit:** repository-authored code/docs are MIT. The paper and selected figures are CC BY 4.0; vendor model assets retain their own terms. The archive audits saved outputs and reproduces figures/statistics; it excludes large model weights and does not rerun all original training/GPU forwards. No code was imported.

### R-002 — Trajectory formation must be separated from halting/readout

- **Source:** Andrei Cristian Popescu, Haitz Sáez de Ocáriz Borde, Pietro Liò, *Adaptive Depth in Looped Transformers: Diagnosing Learned Halting Gates and Trajectory Readouts*, arXiv:2607.20519, submitted 2026-07-08. [Paper](https://arxiv.org/abs/2607.20519)
- **Evidence:** controlled synthetic modular-arithmetic and parity tasks plus frozen Ouro-1.4B/2.6B checkpoints. On the reported MANO setting, a fixed-prior trajectory with a top-1-confidence readout retained 100% accuracy at 1.26 average loops versus a six-loop baseline; the jointly trained gate reached about 75% at 1.59 average loops. Post-hoc readouts were competitive on some, not all, Ouro benchmarks.
- **Limit:** the controlled MANO model is a four-layer looped Transformer with six trained recurrent steps; the Ouro checkpoints have four trained recurrent steps and are not retrained in this comparison. The paper shows that learned-gate training can damage the trajectory it is meant to read. It supports separating trajectory training from exit selection, not a claim that halting should never be learned.
- **M1 implication:** keep full-trajectory measurement first. Do not add an early-exit objective to the initial probe. Measure quality and compute separately before any later halting study.

### R-003 — Recurrent-depth training and fixed-point stability

- **Source:** Thomas Pethick, *How to build and train your recurrent-depth model: A fixed-point perspective*, arXiv:2611.31513v1, submitted 2026-11-23. [Paper](https://arxiv.org/abs/2611.31513) · [Sparrow implementation](https://github.com/tmpethick/sparrow)
- **Evidence:** derives additive input injection as a Halpern iteration and gives convergence conditions for truncated backpropagation under Lipschitz constraints. The paper derives row/spectral constraints for common gated blocks and proposes a parameter-group-specific optimizer.
- **Limit:** the fixed-step version is contractive only when (1-beta)L<1 and converges to a biased solution. A slowly vanishing logarithmic schedule removes that bias under a nonexpansive operator with a nonempty fixed-point set, with a polylogarithmic truncated-backpropagation window. These guarantees depend on the stated operator/stepsize/norm assumptions; convergence to a fixed point is not equivalent to useful cognition or unboundedly useful recurrence. This is a training-stability result, not a cognitive architecture result.
- **Reuse/license audit:** the paper is CC BY 4.0. The public code repository has a PyTorch/JAX implementation and a small dependency set, but no root LICENSE file or repository license declaration was visible in the checked tree. Do not copy or vendor its code until code licensing is clarified. No code was imported.

### R-004 — Heterogeneous synaptic update rules as a plasticity candidate

- **Source:** Denis Turcu, Jonathan Cornford, Sven Dorkenwald, Stefan Mihalas, *Synaptic-state-dependent plasticity routes learning signals in recurrent circuits*, bioRxiv preprint, version posted 2026-08-30. [Paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13277828/) · [code](https://github.com/DenisTurcu/psRNN)
- **Evidence:** a plasticity-switching RNN assigns a local Hebbian-like update to one synaptic state and BPTT credit assignment to another, with switching based on weight thresholds. The authors report faster learning on temporal/working-memory cognitive tasks than a fully BPTT-trained RNN in their tested setup, while routing BPTT to fewer recurrent weights.
- **Limit:** this is a computational model, not a biological mechanism demonstration or proof of general continual learning. Its threshold switch and BPTT signal are engineering abstractions. The manuscript is CC BY-NC-ND 4.0; repository code is MIT. Its published environment includes Python below 3.14 and a relatively heavy PyTorch/Lightning/scientific stack; it is not a mobile-ready dependency set.
- **M1 implication:** candidate for a later controlled comparison of local updates versus non-local credit assignment, with numeric parameter deltas, retention and shuffled/wrong-source controls. No implementation was copied.

### R-005 — Protected synaptic groups and context-modulated readouts

- **Source:** Yuan Gao, Stefan Mihalas, Denis Turcu, *Discrete synaptic states and context-modulated readouts support continual learning*, bioRxiv preprint, originally 2026-09-14, version 2 on 2026-10-21. [Paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC13596205/)
- **Evidence:** a recurrent model uses sparse allocation, threshold-defined protected neuron groups and a cue-modulated readout across sequences of cognitive tasks. The paper reports maintained earlier-task validation performance in its tested task orders.
- **Limit:** threshold-defined protection and task-cued readouts are narrow abstractions; the reported task-sequence results do not establish unlimited capacity or one general integrated knowledge system. The manuscript is CC BY-NC-ND 4.0. No associated code repository was identified in the checked paper page.
- **M1 implication:** useful as a hypothesis source for graded/reversible protection and context-dependent expression, not as an adopted M1 design.

## Executable probe: state-conditioned shared recurrence

**Hypothesis tested:** the same recurrent weights can implement different transitions when the initial internal state differs, even when the external task input is identical.

**Probe:** recurrent_state_probe.py uses one GRUCell repeatedly. The same starting position is presented with two different context embeddings, and the context embedding is added only to the initial hidden state. The cell weights are reused at every loop. The synthetic task is a nine-position ring; context selects clockwise or counter-clockwise progression. There is no halting policy and no architecture-level maximum depth. The experiment trains to eight steps and also measures an untrained extrapolation to twelve steps.

**Local result:** Python 3.13.5, PyTorch 2.10.0+cpu, CPU-only local Linux scratch environment.

- pytest -q m1/research/test_recurrent_state_probe.py: **4/4 PASS**.
- Before training, exact accuracy across steps 1–8 ranged from 0% to 27.78%; initial evaluation loss 2.207380295.
- After 200 AdamW/BPTT updates (batch 64), exact accuracy was **100% at each of the eight trained depths**; final evaluation loss 0.003457561.
- Numeric parameter delta L2: **24.08873825**; 9 parameter tensors changed.
- For the same start input, the two initial contexts produced different predicted transitions at every trained step; hidden-state L2 distances remained nonzero. Removing the context embedding made the paired trajectories identical (0% prediction disagreement), a negative control.
- Checkpoint save/reload reproduced the tested outputs exactly. Forward inference did not mutate parameters.
- The model ran to depth 17 in a separate trace test. At depth 12 after training only to depth 8, accuracy fell from 100% on steps 1–8 to 94.44%, 83.33%, 55.56%, 55.56% on steps 9–12. This is an observed extrapolation failure, not a proposed depth limit.
- Machine-readable run: results/recurrent_state_probe_20261201.json.

**Interpretation:** the toy confirms a narrow mechanism—initial state can steer a shared recurrent cell, and the learned trajectory remains useful for a limited range beyond its training horizon. It does not validate an M1 model, integrated cognition, real-world learning, structural growth, continual retention, multimodal perception, Android execution or a user-visible capability. The ring task is deliberately a mechanism probe, not a choice of M1's first product task or data domain.

## Next falsifiable work

1. Keep the full trajectory observable; compare multiple recurrent cell families on the same small controlled task without choosing one as M1's architecture.
2. Add a second independently generated transition family and test whether context changes internal dynamics rather than merely the final readout; include context-shuffle and context-removal controls.
3. Compare initial-state conditioning with explicit per-step context injection, recording whether the latter is doing the work.
4. Add a sequential task-retention experiment comparing BPTT-only, local Hebbian-like, and hybrid update candidates. Require parameter/gradient evidence, held-out task utility, previous-task retention, restart equivalence, rollback and wrong-source/shuffled-signal controls.
5. Do not optimize halting yet. Record accuracy, state drift/stability, trajectory diversity and runtime cost at every tested depth first.

No M1 model family, dataset, predictive objective, platform, modality set, learning rule or production runtime is selected by this entry. No deployment, external download, model swap, permission change or device action occurred.


---

## Source-gap correction — 2026-12-01

- Prior-chat context identifies the 23-November PDF title as `V14_Gesamtkonzept_Arbeitsstand_2026-11-23.pdf`. The earlier assistant explicitly described it as a consolidated reconstruction, **not a verbatim user transcript**.
- The exact PDF was not found by Library title/content search or in the checked GitHub branches. A date-filtered recursive Library PDF listing returned no item but warned that folder traversal was incomplete; therefore this is **not proof that no copy exists anywhere**.
- Retrieval of the 23-November project conversation recovered only partial user constraints: one shared knowledge system rather than separate human/world models; brain-inspired distributed/recurrent organization; active learning/plasticity; no biological survival drive; external permission and stop authority. It did not recover the complete verbatim conversation.
- I did not use the assistant-generated PDF reconstruction or the 19-November V14 master as an architecture authority. This run relies on the current M1 contract and the explicit 23–28 November user directions present in the current task. The source gap remains open.

## R-006 — Operation representation and finite-horizon limits in recurrent state tracking

- **Source:** Yoonsung Jung, Sunghun Jung, Louise Nayeong Koh, Yongjun Choi, *What Makes Recurrence Generalize Across Lengths?*, arXiv:2611.29171v1, submitted 2026-11-22; accepted at the NeurIPS 2026 Workshop on AXIOM. [Primary paper](https://arxiv.org/abs/2611.29171) · [full text](https://arxiv.org/html/2611.29171v1).
- **Full-text review:** five-entity pairwise-swap state tracking; train on 2–10 swaps; evaluate 11–19, 20–40 and 40–80. Atomic operation tokens without absolute positional encoding materially outperformed template serialization/absolute positional encoding. Atomic+NoPE shallow recurrence reached 90.6% exact match at 11–19 but only 4.6% at 20–40 and near chance at 40–80. A wider/deeper recurrent operator reached 35.1% at 20–40; a larger fixed-depth comparison reached 0%.
- **Limits:** synthetic state-tracking only; three seeds; 100k optimizer steps; final-state-only supervision; reported experiments used RTX 3090; recurrence extends but does not remove the extrapolation horizon. This does not demonstrate integrated cognition or persistent memory.
- **Reuse/license:** arXiv page shows the standard perpetual non-exclusive distribution license; no project code repository was identified in the paper text. No code or model assets were reused.

## R-007 — Recurrent update-scale control is a later, not initial, optimization

- **Source:** Boyuan Wang, Chengyao Yu, Jiaxi Ren, Hongxin Wei, Bingyi Jing, Yuxin Tao, *Scheduling Recursive Reasoning in Looped Transformers*, arXiv:2609.36653, submitted 2026-09-29. [Primary paper](https://arxiv.org/abs/2609.36653).
- **Full-text review:** TAPS estimates persistent progress and centered fluctuation from recurrent update trajectories using EMA statistics, then adapts the recurrent update scale. The paper reports gains on Sudoku/Maze and up to 1.56× wall-clock speedup at matched baseline accuracy in its tested settings.
- **Limits:** the theoretical direction guarantee depends on conditional comparability and drift assumptions; results are task/model-specific. Update-scale adaptation is distinct from halting, but it still changes the trajectory. No M1 implementation or code reuse was made.
- **M1 implication:** keep it as a later comparison after a useful baseline trajectory exists. No adaptive scale, halting or early-exit mechanism was added in this run.

## Executable probe: event-driven context retention inside one recurrent state

**Status:** [RESEARCH] / [ENTWURF]. This is a narrow synthetic mechanism test, not a selected M1 architecture.

**Question:** can one shared recurrent update retain an active context internally when context is supplied only at change events, rather than being re-supplied at every step?

**Implementation:** `context_switch_recurrence.py` contains one GRUCell reused at every step. A single hidden state carries both ring position and active direction. In event mode, token 0 means KEEP and tokens 1/2 set the direction; the direction is supplied only when it changes. There is no positional encoding, loop cap, halting policy or early-exit loss. Direct mode is an information-rich control that receives the current direction every step.

**Training and evidence:** LOCAL_LINUX synthetic scratch workspace; CPython 3.13.5, PyTorch 2.10.0+cpu, CPU, one thread.

- Event mode: seeds 3/7/11; 600 AdamW steps; batch 128; hidden width 64; 13 ring positions; training depth 16; switch probability 0.15; cross-entropy at every recurrent step.
- All three event-mode seeds achieved 100% sequence-step accuracy at lengths 16, 32, 64 and 128 under switch probability 0.15.
- At switch probability 0.60 and length 128, event-mode accuracy was 99.46%, 93.62% and 94.68% across the three seeds (mean 95.92%).
- No-update accuracy averaged about 8.0% (13-way chance is 7.69%). Mean parameter-delta L2 was about 30.27; nonzero pre-clip gradient norms were recorded.
- Shuffling context-event order reduced accuracy to about 8.16%; dropping all later change events reduced it to about 15.98%.
- Direct mode (two seeds) reached 100% at length 128 / switch 0.15 and about 98.0% at switch 0.60, but it receives current context at every step and is not an information-matched comparison.
- Final-only supervision (one seed, 2,000 steps) reached 100% final-step accuracy at training length 16 but 0% at lengths 32 and 64, and 0.39% at length 128. This is one task/model/seed result; it does not establish that final-only training generally fails.
- The test suite includes long trace execution (257 steps), state/context differentiation, parameter-change and gradient evidence, context-order/drop-event negative controls, and exact checkpoint save/reload equality.

**Tests:** `python -m py_compile m1/research/context_switch_recurrence.py` — PASS; `pytest -q m1/research/test_context_switch_recurrence.py` — 3/3 PASS in 8.25 s. Tests were run on the exact authored source in a local Linux scratch workspace, not a full repository checkout. GitHub blob readback is a separate verification step.

**Interpretation:** sparse context-change events can be retained and applied by one reused recurrent cell on this toy task, with useful rollout beyond the trained depth. Rapidly changing context and final-only supervision expose different failure modes. This supports further trajectory experiments; it does not prove natural context understanding, real-world perception, JEPA learning, continual multi-task retention, structural growth, rollback in a product runtime, or an M1 user capability.

**Next falsifiable step:** move from the commutative ring task to a non-commutative state-tracking task (e.g. atomic pairwise operations) where context changes the operation semantics mid-trajectory. Compare event-only context retention with per-step context, dense versus final-only trajectory supervision, multiple seeds, and shuffled/wrong-context controls. Keep the complete trajectory observable; do not add halting or efficiency penalties yet.

No model deployment, external download, product weight swap, permission change, Android action or user-data operation occurred.
