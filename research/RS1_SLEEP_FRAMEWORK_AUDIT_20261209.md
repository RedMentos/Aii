# RS1 research note — Sleep framework audit (2026-12-09)

Status: [RESEARCH] comparative mechanism review; no architecture lock, no code reuse, no weight update.

## Primary source and evidence class

Ali Behrouz, Farnoosh Hashemi, Adel Javanmard, Vahab Mirrokni, *Language Models Need Sleep: Learning to Self-Modify and Consolidate Memories*, arXiv:2606.03979v2, submitted 2026-06-02, revised 2026-07-10. The arXiv record says a version was publicly available on OpenReview since September 2025. This is a preprint/research work; do not describe it as a peer-reviewed conference paper without a verified venue record. The full HTML main text (Sections 1–4) was inspected. Appendices were not exhaustively audited in this run.

The paper proposes:
- a continuum of parameter-update frequencies (CMS), rather than only a frozen pretrained MLP and transient context;
- gradual activation of additional low-rank expert capacity in slower components;
- self-knowledge seeding from a fast/smaller active configuration into a newly unlocked slower/larger configuration;
- generalized distillation combining on-policy token-distribution matching and imitation/reward over teacher continuations;
- a separate dreaming stage with random expert combinations, gradient-informed sample selection and RL-style refinement.

Important distinction: this is periodic offline consolidation of trainable model parameters, not JEPA itself and not evidence that a recurrent state trajectory has learned a world model. It may complement predictive learning, replay and local plasticity; it cannot replace them.

## What is transferable to RS1

1. **Multi-timescale plasticity is a useful experiment.** Separate update rates for fast transient state and slower stable parameters fit RS1's interest in different temporal scales. Treat the hierarchy as a testable parameterization, not a required permanent architecture.
2. **Capacity expansion can reduce destructive interference.** Newly activated parameter capacity is a candidate alternative to forcing every new experience through a fixed adapter. It must be compared against fixed-capacity, replay, regularization and sparse pathway growth under the same storage budget.
3. **Consolidation should be selective and source-bound.** The paper's transfer objective suggests comparing prediction-distribution preservation with outcome/semantic utility. RS1 should additionally retain provenance, time/version traces, causal relevance and user-confirmed correction signals.
4. **Dreaming is a separate hypothesis.** Random expert co-activation may broaden rehearsal coverage, but synthetic self-generated samples can amplify model errors. Candidate dreams need independent evidence checks, held-out utility and negative controls; generation confidence alone is not a truth signal.
5. **Wake/sleep is a scheduling metaphor, not a mandatory global stop.** RS1 can first test asynchronous or budgeted consolidation while ordinary inference remains responsive. A full pause should be justified by resource measurements, not copied from the biological analogy.

## Critical limits from the paper

- Its CMS hierarchy is a designed chain with nested update periods; RS1 explicitly keeps recurrent trajectories and internal pathways experimentally open. Do not hard-code this chain as RS1's final topology.
- The method relies on extra pre-allocated expert capacity. It does not establish unbounded growth or efficient flash-offloaded inference. Total parameter storage, active parameter count, RAM residency, page faults and update/write amplification must all be measured.
- Self-distillation can preserve the model's own pre-update behaviour, including its mistakes. Semantic reward and synthetic rehearsal do not automatically ground truth.
- Reported benchmark wins do not by themselves establish long-run retention, robustness to many sleep cycles, broad language capability preservation or transfer to a small CPU/Android device.
- The paper's claims should be read as a research proposal supported by its reported experiments, not as a general guarantee of forgetting-free learning.

## Independent implementation audit (not official authors' code)

Repository: https://github.com/everrete/llm-sleep

Readback inspected: README, DECISIONS.md, RESULTS.md, pyproject.toml, src/llm_sleep/sleeper.py and cms.py. The project explicitly says it is an independent implementation and that no official code is available. Its top-level README describes a Qwen2.5-0.5B/1.5 GB VRAM smoke test and toy-model checks. Its own results are mixed:

- CLINC150 class-incremental, one seed: no-sleep final average 0.52; paper-mode sleep 0.37; transfer-mode sleep 0.21. More thorough sleep did not improve these results.
- Sequential SQuAD passage results are noisy and near floor for the 0.5B model; sleep appears to retain slightly more in one setting, but the authors themselves say the gaps are within noise.
- The implementation's DECISIONS.md documents consequential choices where the paper is underspecified, including prompt selection, reset behavior, router training and consolidation modes. These choices materially affect outcomes and must not be treated as a faithful canonical implementation.

**License gate:** no root LICENSE file was found by repository-path readback. The repository is public, but public visibility is not a reuse license. Do not copy its code or treat its dependencies/checkpoints as cleared. Recheck for an explicit license before any reuse. Its declared dependencies include PyTorch, Transformers, PEFT, Datasets and RapidFuzz; each dependency and model checkpoint needs separate version/license/ARM compatibility review.

## RS1 experiment proposal — not yet implemented

After RS1-0's source-disjoint transition-rule dataset is available, compare four matched-data arms:

A. persistent recurrent state, frozen parameters (state-only baseline);
B. fast local update with no consolidation;
C. fast update plus replay/slow-timescale consolidation into preallocated capacity;
D. same as C plus curated synthetic rehearsal (“dreaming”).

Keep model, initialization, optimizer budget, examples, support/query episodes and total parameter/storage budget matched. Use multiple seeds. Split whole transition-rule tables by canonical rule hash, then separately hold out compositions, recurrence depths and dynamical regimes. Include an intentionally duplicated-rule negative control that must fail the split validator.

Measure separately:
- query accuracy by source rule, composition, depth and dynamical regime;
- retention on prior rules after each update/sleep cycle and cumulative forgetting;
- state drift, effective rank/variance and collapse diagnostics;
- actual parameter delta, gradient norms, active expert slots and persistence/reload parity;
- number of examples/optimizer steps, wall time, peak RSS, storage growth and write amplification;
- dream quality against a held-out oracle/known simulator, and performance with dreams shuffled or deliberately corrupted.

Ablations must include no expansion, no replay, no self-distillation, no dreaming, and a fixed-capacity baseline. Do not introduce adaptive halting until useful trajectories and their failure modes are understood (trajectory first, halting second). Report per-seed results; do not average away a failed seed.

## Decision

[OPEN] Retain only the ideas of multi-timescale plasticity, selective capacity expansion and evidence-filtered offline rehearsal as candidates for RS1. Do not adopt a global wake/sleep architecture, nested chain, random expert activation, or the paper's reward formulation as a locked design. No model download, dependency addition, code import, Android action or weight update was performed.

## Sources

- Primary paper, arXiv HTML v2: https://arxiv.org/html/2606.03979v2
- arXiv record and version history: https://arxiv.org/abs/2606.03979
- Google Research overview (2026-10-27): https://research.google/blog/the-sleep-framework-a-new-way-for-llms-to-retain-knowledge-in-continual-learning/
- Independent implementation and self-reported results: https://github.com/everrete/llm-sleep
