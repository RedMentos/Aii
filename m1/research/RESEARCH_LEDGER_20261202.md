# M1 research checkpoint — 2026-12-02

**Status:** [RESEARCH] / [ENTWURF]. This work does not select an M1 model family or lock a production architecture.

## Source and decision boundary

- Read the active M1 branch's `AGENTS.md`, root `README.md`, `m1/ARCHITECTURE_CONTRACT.md`, `m1/OPEN_QUESTIONS.md` and `m1/QA_ACCEPTANCE.md` at parent commit `8fbbf02dfb8997cb83cf38a0f359d2bcec19bc58`.
- The binding contract is one integrated knowledge system with distributed recurrent dynamics, state-dependent shared-weight reuse, observable trajectories before halting/compute optimization, genuine plasticity/growth as goals, context-conditioned processing, attributable learning signals and externally controlled safety.
- The requested 23-November file `V14_Gesamtkonzept_Arbeitsstand_2026-11-23.pdf` and complete associated conversation were not accessible as file bytes in the current Library or checked M1 branch. Prior conversation retrieval indicates that the PDF was an assistant-generated consolidated reconstruction, not a verbatim user transcript. I did not treat it as authoritative or reconstruct missing sections. The available M1 contract and direct current user instructions were used instead.
- M1 remains a clean-room project, not a continuation of V13/V14. This experiment does not import V13/V14 organs, routes, runtime, models or acceptance assumptions.

## New primary research reviewed

### R-006 — Computing, retaining and reusing recurrent states are distinct

- **Source:** Peilong Zhou, Hongtao Zhang, Yulong Huang, Cangyuan Li, Mingyu Chen, Ying Wang, *Learning to Compute Is Not Learning to Retain or Reuse in Looped Transformers*, arXiv:2610.19768v1, submitted 2026-10-14. [arXiv](https://arxiv.org/abs/2610.19768)
- **Evidence:** in an in-context Mealy-machine setting, models trained to answer at loop 32 reached 100% endpoint accuracy there but retained only about 22% at loop 64 under final-only supervision. Sampling a supervised position per example retained about 99.8% in the reported three-seed cohort. Randomized training exits also improved late retention at matched expected loop budgets. A separate intervention showed that freezing a hidden state as soon as its answer became readable could break later computation even when caching the answer preserved it.
- **M1 implication:** measure at least three separate quantities in later recurrence work: whether a transition was computed, whether its result remains available at later depth, and whether the state can be reused to continue a different valid trajectory. Accuracy at one readout is not enough to justify halting or freezing.
- **Limit / reuse:** the evidence is a controlled synthetic Mealy-machine benchmark with small model cohorts; it does not establish natural-language cognition or general state-reuse rules. The arXiv page identifies CC BY 4.0. No source code or model weights were imported.

### R-007 — Continual learning needs multi-axis representation diagnostics

- **Source:** Songhan Li, Jiaxin Qi, Chunguo Wu, Bo Yang, *The geometry of forgetting and plasticity in continual learning: A boundary-anchored three-protocol analysis framework*, arXiv:2611.38487, submitted 2026-11-28. [arXiv](https://arxiv.org/abs/2611.38487)
- **Full-text method/result review:** the paper compares independent, continual and joint training as lower/upper empirical reference protocols. It reports Permuted-MNIST with 30 sequential tasks and a three-layer 2,000-unit MLP; a ResNet-18/TinyImageNet experiment uses 30 five-class tasks. Compared methods include BP, L2, CBP, EWC and PredKD. Reported diagnostics include NC1, NC3, equiangularity (EA) and equinormality (EN).
- **Evidence:** EWC reduced forgetting in its task-IL setup but showed worse within-class compactness (NC1); CBP and L2 attenuated classifier-feature misalignment (NC3) in the reported sequences. EA was relatively stable while feature-norm regularity (EN) was more sensitive.
- **M1 implication:** when a real multi-task representation exists, retain task utility/retention metrics but add geometric/representation drift diagnostics. Do not directly transplant Neural Collapse metrics into the current toy recurrence probe: it has no meaningful class-mean geometry or continual task sequence.
- **Limit / reuse:** arXiv preprint; the experiments assume known task identity and are classification-centric. No code repository or code license was identified in the checked paper page; no code was reused. The paper's own claims are not evidence of M1 performance.

## Executable experiment: context delivery × training-horizon sampling

**Question:** with one shared recurrent cell, do two context-delivery mechanisms and a fixed vs randomized training horizon change the learned trajectory's ability to continue beyond the training depth?

**Design:**
- One shared `GRUCell`, reused for every recurrent application; hidden size 48.
- Two distinct 9-state permutation families: ordinary ring ±1 and a separate permuted cycle plus its inverse.
- Four discrete contexts choose family and direction. The same external start vector is used across paired contexts.
- Context delivery arms: added once to the initial hidden state, or re-injected into the cell input at every step.
- Horizon arms: fixed depth 8, or a uniformly sampled depth 4–8 per optimizer step.
- Four arms; 400 AdamW/BPTT steps each; batch 64; same seed and data RNG. Full trajectories are evaluated through depth 16. No halting loss or architecture-level loop cap.
- Controls: context-ablation (all contexts forced to the same embedding), per-step hidden-state traces, nonzero-gradient count, numeric parameter delta, checkpoint round-trip and inference immutability.

**LOCAL_LINUX result:** CPython 3.13.5, PyTorch 2.10.0+cpu, CPU-only scratch workspace. `py_compile` PASS; `pytest -q m1/research/test_context_delivery_probe.py` **5/5 PASS**; full four-arm experiment completed.

| Arm | Accuracy depth 8 | Depth 12 | Depth 16 | Parameter Δ L2 |
|---|---:|---:|---:|---:|
| Initial-only context, fixed depth | 100.0% | 76.16% | 59.38% | 31.0678 |
| Initial-only context, jitter 4–8 | 100.0% | 76.62% | 60.59% | 31.1339 |
| Per-step context, fixed depth | 100.0% | 97.22% | 90.97% | 30.3522 |
| Per-step context, jitter 4–8 | 100.0% | 91.20% | 82.47% | 31.0646 |

- All four arms had nonzero gradients on 400/400 updates and changed 9 parameter tensors.
- Context ablation made paired trajectories identical; the normal condition produced nonzero hidden-state distances for ring direction, permuted direction and family contrasts.
- Checkpoint reload reproduced outputs exactly; inference did not alter the trained parameters.
- Jittering the training depth did not improve the per-step-context arm in this run. It gave only a small extrapolation change in the initial-only arm. This is a negative/weak result, not support for adopting randomized horizon training.
- Per-step context injection performed better beyond depth 8 in this toy. This does not prove it is the right M1 mechanism: it may simply act as repeated external forcing. Initial-only context still produced distinct internal trajectories, but extrapolated less well.

Machine-readable summary: `m1/research/results/context_delivery_experiment_20261202.json`.

## Decision and next falsifiable work

- **No architecture decision.** Keep both context-delivery mechanisms as experimental alternatives.
- Do not introduce halting, fixed-point penalties, early exits or a depth cap based on this result.
- Next: add a counterfactual state-swap/reuse test and a sequential second-task retention test. Distinguish “answer can be decoded” from “state remains usable for further processing”; include wrong-context/shuffled-context controls and previous-task utility.
- Structural growth, persistent long-lived learning, multimodal input, resource targets, target platform and first user-facing capability remain OPEN. This probe is not a runtime, Android test, real-data result or whole-system acceptance.


## Repository checkpoint

- **Branch:** `research-perception/m1-context-delivery-20261202`
- **PR:** [#2590 — M1 research: compare context delivery and recurrent trajectory retention](https://github.com/RedMentos/Aii/pull/2590), OPEN / DRAFT, stacked on parent PR #2589. No merge or deployment performed.
- **Checkpoint SHA before this ledger handoff update:** `8e7c89fab09ded93fee3af7c6f4c9f9f6dafb3a4`.
- **GitHub Actions:** run `46812258988`, completed SUCCESS on hosted Linux; Python 3.13.18, PyTorch 2.10.0+cpu; compile PASS; pytest 5/5 PASS in 4.16 s. Non-fatal warning: NumPy is not installed in that workflow environment.
- **Local scratch:** CPython 3.13.5 / PyTorch 2.10.0+cpu; compile PASS; pytest 5/5 PASS; four-arm experiment completed. This is not a Redmi or Android measurement.
- **Device / deployment:** REDMI_UNVERIFIED. M1 currently has no product runtime, updater or release path; no model, weights, permissions or user data were changed.
- **Next owner action:** implement a sequential second-task retention experiment with source-bound delayed learning signals, a no-update baseline, shuffled/wrong-source controls and previous-task utility.


## Follow-up: counterfactual state transplant

A further probe was added after the first checkpoint, following R-006's distinction between a readable answer and a state that remains reusable.

- Prefix depth 4; suffix depth 4; 9 start states; all 12 ordered source/target context pairs per start; **108 interventions per delivery mode**.
- A source context's hidden state is transplanted into a different target-context continuation for the same external start. Continuation is first run with no repeated context cue. A wrong-start hidden state is the negative control. For the per-step arm, a second control re-injects the source context at every continuation step.
- **Initial-only context:** state-transplant continuation exact on the source future **100%**; target-state continuation exact **100%**; wrong-start state control **0%**; transplant redirects away from the target context's expected future **100%**.
- **Per-step context:** without re-injection, state-transplant and target-state continuation exact are both **2.78%**; wrong-start control **0%**. Re-injecting the source context at every continuation step restores **100%** exact source continuation.
- Interpretation: in this toy, initial-state conditioning leaves a reusable context-bearing recurrent state; per-step conditioning gives better ordinary extrapolation while the cue is present, but the prefix state alone is not sufficient to continue the source trajectory after the cue is removed. This is a mechanistic trade-off, not a general cognitive result or an M1 design decision.
- Local scratch regression after adding this test: compile PASS; pytest **6/6 PASS**. The updated exact repository source passed hosted CI run 46812722415: compile PASS; pytest **6/6 PASS in 8.58 s** on Python 3.13.18 / PyTorch 2.10.0+cpu. One non-fatal warning notes NumPy is not installed in that workflow environment.

The next experiment is now sequential second-task learning/retention, not another context-delivery variant.


## Final checkpoint after state-swap follow-up

- **PR:** [#2590](https://github.com/RedMentos/Aii/pull/2590), OPEN / DRAFT, mergeable, stacked on parent [#2589](https://github.com/RedMentos/Aii/pull/2589). No merge or deployment.
- **Latest code/test/workflow checkpoint:** `0c5e9cd84bb4c0bc82109814b8e26a051e7d4082` (code update `69544964720313b46fce31fc7591f4a7daac1b57`; test update `73ad301533fc4b59303e896d0e2541055a5b700a`). A later documentation-only handoff commit is `37c80a2996df7db3b44093cb7d9fcd83ff2db83d`.
- **Exact-repository CI:** run `46812873015` SUCCESS on documentation handoff commit `37c80a2996df7db3b44093cb7d9fcd83ff2db83d`; compile PASS; pytest **6/6 PASS in 7.59 s**. Hosted Linux, Python 3.13.18, CPU PyTorch 2.10.0+cpu. Earlier code checkpoint run `46812722415` also passed 6/6.
- **Local scratch:** CPython 3.13.5 / PyTorch 2.10.0+cpu; compile PASS; pytest **6/6 PASS**; four-arm experiment and 216 state-transplant comparisons completed. This remains LOCAL_LINUX synthetic evidence.
- **Related existing branch:** `research-perception/m1-context-switch-recurrence-20261201` is also unmerged and contains an event-token vs direct-context recurrent experiment (three event-mode seeds, dense supervision, length-128 tests). It is a related but different dynamic-context task. Do not create another isolated context-delivery PR; consolidate the state-swap/reuse method with that event-driven line after review.
- **Device / product:** REDMI_UNVERIFIED; M1 still has no accepted runtime, updater or deployment path. No product model, installed weights, permissions or user data were changed.
- **Next action:** sequential second-task learning/retention with source-bound delayed signals, no-update and shuffled/wrong-source controls, previous-task utility, exact checkpoint reload and rollback. Reuse the existing event-driven context-switch branch as the task sequence base rather than starting another context toy.
