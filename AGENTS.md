# Agent Instructions — RS1

## Current project identity

The current clean-rebuild research direction is **RS1**. Treat RS1 as the active working name; do not call this direction M1 in new work. RS1 is a new research/build line and does not replace, rewrite, or silently merge the historical V13 or V14 canon.

Before doing work, read:
1. `research/RS1_CANONICAL.md`
2. The linked detailed research review named there.
3. Any relevant existing implementation files and tests before proposing or changing code.

If instructions conflict, preserve existing user decisions and safety constraints; document the conflict instead of silently choosing.

## RS1 intent

RS1 explores a capable, adaptive, recurrent learning system that can eventually behave as one integrated model with internally differentiated pathways. The goal is **not merely the smallest model that fits a phone**. The goal is to preserve as much useful model capacity and capability as possible while controlling active compute, RAM residency, data movement, storage I/O, latency, energy and thermal load.

The long-term target is one integrated model, not a permanent federation of chatbots or a set of agents handing conversations to each other. Early external runtime/harness components are acceptable for scheduling, resource monitoring, persistence, tools, safety and telemetry; investigate later whether some functions can be learned or internalized.

## Conceptual ordering

Keep these concepts distinct and in this order when reasoning about the architecture:

1. **JEPA / predictive learning:** a learning principle implemented through trainable weights and predictive objectives. JEPA is not a separate frozen teacher chatbot.
2. **Recurrence:** an execution/processing form that allows internal state refinement over time or iterations.
3. **Sparse/internal pathways:** adaptive activation, routing and selective retrieval within the integrated model. Do not assume a fixed expert count or permanently separate conversational roles.
4. **Representation structure:** broad/global and precise/local representations may emerge as dimensions or pathways; do not turn them into two separate chat models by default.
5. **Resources/runtime:** adapt execution to RAM, CPU, SSD bandwidth, power and thermal constraints. Hardware limits should shape scheduling, not dictate a prematurely tiny architecture.

## Hardware and runtime constraints

The primary target is the user's Redmi Android 13 ARM64 device, 8 CPU cores, 6-GB-class device, historically around 1.8–2.4 GB available RAM in observed snapshots. These are historical observations, not guaranteed current values; measure live state. Do not substitute a different flagship phone as the target.

Distinguish:
- CPU = compute location.
- RAM = fast working residency.
- SSD/flash = capacity with much higher latency/energy and finite write endurance.

Do not claim that mmap or SSD offload makes arbitrary large models interactive. Keep hot weights and active recurrent state resident where possible; use flash primarily for cold checkpoints, replay, inactive shards and persistent traces. Any expert/weight streaming design must measure page faults, read amplification, energy and p95 latency.

## Routing and internal organization

Investigate sparse activation and routing as part of the primary model. Stable/hysteretic routing, minimum residency, reuse-aware caching and co-activation groups are hypotheses worth testing. They must not prohibit necessary route changes. Compare against unconstrained routing and report quality/latency/energy trade-offs.

A small auxiliary evaluator may be used temporarily in shadow mode, but must not become a permanent second conversational brain by default. Define removal criteria before relying on it.

Keep language-model routing separate from evidence that a JEPA latent world/state model has been learned.

## Implementation and evidence discipline

Use status labels:
- `[LOCKED]`, `[BOOT]`, `[RESEARCH]`, `[OPEN]`
- `[ENTWURF]`, `[NICHT IMPLEMENTIERT]` where relevant.

Use evidence labels:
- `[gemessen]`, `[gerechnet]`, `[geschätzt]`, `[Entscheidung]`, `[Default]`.

Never describe a feature as implemented unless all relevant parts exist:
**CODE + REAL DATA/STATE PATH + PERSISTENCE + TEST + TELEMETRY + ABLATION.**

For every experiment, preserve configuration, source revision, data split/hash, model/checkpoint provenance, random seed, metrics and reproducible command. Separate measured results from estimates and hypotheses. Synthetic-only success is not evidence of general capability.

Do not silently simplify the architecture, delete earlier work, create disconnected duplicate modules, or claim a benchmark ran when it did not. Inspect current code and tests before editing; prefer small, testable, reversible changes. Keep research documentation separate from implementation claims.

## Agent coordination

- Treat this file and `research/RS1_CANONICAL.md` as the shared RS1 coordination contract.
- At the start of a task, state which files/branch you inspected and what scope you intend to change.
- Do not overwrite another agent's work. Check branch/head and current file contents before writes; use separate branches for independent work.
- Commit focused changes with descriptive messages. Do not force-push or rewrite history.
- Before finishing, report: changed files, commit/branch, tests actually run, tests not run, measured vs estimated claims, unresolved questions and any risks.
- If an agent's environment does not automatically load `AGENTS.md`, explicitly load this file and `research/RS1_CANONICAL.md` in that agent's task prompt.
- Do not claim that this Git commit has notified or reconfigured agents that are not connected to this repository. It establishes shared instructions for agents that read the repo.

## User interaction

Preserve the user's informal German/Denglisch terminology where practical. Explain the strongest coherent version of the user's idea before critiquing it. Distinguish uncertainty from contradiction. Do not overstate certainty or make architecture decisions on the user's behalf when the evidence is not yet available.
