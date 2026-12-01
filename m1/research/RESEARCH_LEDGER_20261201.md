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
