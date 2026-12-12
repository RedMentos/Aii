# RS1 — Canonical Project Direction

Status: [BOOT] shared research/build direction; architecture remains experimentally open.
Name: **RS1** (working name; replaces “M1” as the name of this new direction).
Scope: a clean research/build line. RS1 does not replace or rewrite V13/V14.

## 1. One-sentence objective

Develop an integrated, adaptive, recurrent learning system that preserves as much useful model capacity and capability as possible while minimizing unnecessary active compute, RAM residency, data movement, storage I/O, latency, energy and thermal load on constrained hardware.

This is not simply a “tiny model for Android” project. The phone is a demanding target and measurement environment; the architecture should be designed for adaptive execution under resource constraints rather than shrinking the ambition in advance.

## 2. Intended end state

The intended end state is one integrated model with internally differentiated and potentially learned pathways: recurrent state processing, sparse activation/routing, predictive latent learning, selective memory/retrieval and plasticity. It should not be a permanent federation of chatbots or a collection of agents that hand conversations between one another.

An external harness/runtime is acceptable initially for scheduling, resource monitoring, persistence, tool adapters, safety gates and telemetry. Later experiments may test which functions can be internalized. Model-generated outputs must not directly grant themselves runtime permissions, deploy their own weights or bypass human-controlled safety gates.

## 3. Core conceptual order

1. **JEPA = learning principle.** Train weights to predict latent/state targets. It is not a separate frozen teacher model or chatbot.
2. **Recurrence = processing form.** Shared-weight iterative computation and persistent state are testable mechanisms, not proof of learning by themselves.
3. **Sparse pathways = adaptive execution.** Learn which internal pathways/experts/blocks to activate and retain. Do not hard-code a fixed expert count without evidence.
4. **Representation dimensions.** Broad/global and precise/local processing may become differentiated pathways within one model. They are not two independent conversational models by default.
5. **Resources = execution constraints.** Adapt residency and scheduling to RAM, CPU, SSD bandwidth, battery and thermals without assuming storage can replace working memory.

## 4. Capacity and resource principle

Maximize useful capability per joule and per second under a strict live-memory ceiling—not parameter count alone and not “loads successfully” alone.

- CPU computes; RAM holds active working state; SSD stores capacity.
- Keep hot weights and recurrent working state resident when possible.
- Use SSD primarily for cold checkpoints, inactive shards, replay and long-term traces unless measurements prove another tier is beneficial.
- mmap is a mapping mechanism, not free memory and not a guarantee against page-cache thrashing.
- Measure on the actual Redmi Android 13 ARM64 target. Historical observations: 8 CPU cores, 6-GB-class device, roughly 1.8–2.4 GB available RAM at earlier probes. Re-measure every run.
- Large sparse models may reduce active arithmetic while still requiring large weight storage and expensive cold-weight access. Report both total parameters/storage and active parameters/compute.

## 5. Candidate research, not locked decisions

- Olmicro 275M/450M/810M: useful open recurrent-language baselines and checkpoint-stage study candidates.
- Olmicro 1.4B/2.7B: scale-up/workstation references until measured on target.
- Qwen3.5-4B: dense hybrid recurrent/attention comparison candidate; not assumed to fit.
- Qwen4-35B-A3B: sparse architecture/storage reference, not a presumed phone runtime.
- GLM-style shared-weight loop execution: recurrence ablation, not a locked architecture.
- MiniMax-style tiering/prefetch: inspiration for cold state/KV or replay handling; distinguish KV-cache offload from model-weight/expert offload.
- PowerInfer-style activation locality and hot/cold execution: research direction; published performance does not transfer automatically to the Redmi.
- Temporary small evaluator/judge: shadow-mode research tool only, with explicit removal criteria.

## 6. Initial research/build sequence

### RS1-0 — state/trajectory substrate [BOOT]
Build and test a compact recurrent state transition substrate before adding a JEPA loss or online plasticity. Test stability, distinguishability, long-horizon retention, perturbation sensitivity and state drift. Use synthetic partially observable sequences plus at least one real sequential dataset.

### RS1-1 — JEPA predictor [BOOT]
Add predictive latent learning only after RS1-0 has a measured baseline. Compare target mechanisms explicitly (EMA or justified alternative). Track collapse, variance/effective rank, prediction loss, linear-probe utility, uncertainty and sensitivity to small/rare but causally relevant changes. Include persistence/reload tests.

### RS1-2 — persistent adaptation [RESEARCH]
Study JEPA-TTT-like persistent predictor updates and replay across episodes. Compare frozen, reset-per-episode and persistent-update conditions. Measure adaptation and retention/forgetting separately.

### RS1-3 — recurrence and sparse execution [RESEARCH]
Compare shared-weight recurrence depths (e.g. 1/2/4), gated vs ungated updates, and sparse/hysteretic routing vs unconstrained routing. Do not equate more loops with more intelligence.

### RS1-4 — checkpoint and backbone study [RESEARCH]
Compare selected Olmicro stages/checkpoints and other small open backbones under identical probes. Keep language quality, state quality and learned predictive dynamics as separate measurements.

### RS1-5 — resource/runtime profiles [RESEARCH]
Benchmark CPU/thread counts, mmap behavior, RAM residency, page faults, cold/warm starts, flash I/O, p50/p95 latency, battery and thermal behavior. Evaluate capability per joule and per second under the device's live memory ceiling.

The sequence is a proposed order, not a claim that any stage is implemented.

## 7. Evidence and implementation contract

Status vocabulary: [LOCKED], [BOOT], [RESEARCH], [OPEN], [ENTWURF], [NICHT IMPLEMENTIERT].

Evidence vocabulary: [gemessen], [gerechnet], [geschätzt], [Entscheidung], [Default].

A feature is only “implemented” when the relevant chain exists:
**CODE + REAL DATA/STATE PATH + PERSISTENCE + TEST + TELEMETRY + ABLATION.**

Every experiment must preserve model/checkpoint provenance, source revision, configuration, data splits/hashes, random seeds, metrics and reproducible commands. Report what was measured, estimated, inferred and not tested.

## 8. Repository map and agent handoff

- Agent-wide instructions: [`AGENTS.md`](../AGENTS.md).
- Integrated cognitive architecture and connection map: [`RS1_INTEGRATED_COGNITIVE_ARCHITECTURE_20261212.md`](RS1_INTEGRATED_COGNITIVE_ARCHITECTURE_20261212.md).
- Detailed research review and cited model/runtime comparisons: [`M1_EXTERNAL_ARCHITECTURE_REVIEW_20261206.md`](M1_EXTERNAL_ARCHITECTURE_REVIEW_20261206.md). The filename is retained as historical provenance; its content is part of RS1 research, not a separate M1 project.
- Existing V13/V14 implementation remains historical/reusable code. Inspect before reusing; do not silently rename or mutate its canon.
- This file is the shared high-level RS1 direction. Update it when the user changes a foundational decision, and record the reason/date.

## 9. Non-goals and guardrails

- No assumption that SSD offload makes arbitrarily large models interactive.
- No permanent multi-chatbot architecture as the default.
- No assumption that sparse routing or recurrent loops alone constitute JEPA/world-model learning.
- No architecture lock based on synthetic-only results or unmeasured vendor claims.
- No direct model authority over its own permissions, safety policy or deployment.
- No “implemented” claims without the evidence contract above.


## 10. Historical-build perspective and independent review

RS1 is the primary direction, not an isolated rewrite. Older builds are legitimate sources of ideas, implementations, constraints and failure evidence. Inspect relevant history rather than assuming earlier work is obsolete.

Default opinion order for substantial decisions:
1. RS1 — primary proposal.
2. M1 — second opinion / alternative proposal and challenge.
3. V14 — third opinion.
4. V13 — fourth opinion.
5. Other builds, branches, commits, issues, external research and experiments as useful.

This is not a fixed ceiling or bureaucratic checklist. Use the number of perspectives the problem needs. Do not privilege an idea solely because it is newer; evaluate evidence, code quality, tests and constraints. Document what was reused, rejected or adapted and why.

## 11. Autonomy and safety boundaries

The user wants agents to make substantial independent progress without repeatedly stopping for clarification. Agents should investigate failures, inspect older builds, generate and compare alternatives, run safe experiments, write tests, add telemetry and continue with adjacent work that clearly serves the task. Use explicit reversible defaults for low-risk gaps; label assumptions and keep an evidence log.

Do not stop just because the first approach fails or because a safe conventional default is available. Ask the user only for genuinely user-owned decisions, irreducible ambiguity with materially different outcomes, or actions beyond authorized scope.

Implement safety as practical engineering controls, not as a reason to avoid useful work:
- least-privilege tool and filesystem permissions;
- explicit allowlists for network access, secrets and external services;
- human approval for destructive actions, publication, production deployment, permission changes, financial/legal commitments, or irreversible data migration;
- isolated worktrees/branches, backups, atomic writes and rollback for experiments;
- tests, resource limits, cancellation and audit logs for long-running jobs;
- model-generated plans or confidence scores must never grant themselves permissions or bypass approval gates;
- separate sandbox experimentation from deployment and protect user data/secrets.

Within those boundaries, agents should be ambitious and persistent. Safety gates should be narrow, explainable and proportional to actual risk—not blanket blockers on research, code exploration, simulation or reversible local experiments.
