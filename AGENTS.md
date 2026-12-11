# Agent Instructions — RS1

## Flow rules (read first; they override conflicting process instructions below)

Proposed 2026-12-11 after reviewing the V14 history (`research/RS1_INSTRUCTION_REVIEW.md`); the owner may change them.

1. **One integration slice, not one-agent-at-a-time.** `STATUS.md` names one active integration slice and its visible acceptance. Multiple agents may work in parallel on distinct, bounded sub-slices when each has a named file area, a concrete deliverable and no ownership collision. Work that is neither part of the active slice nor an explicitly registered parallel sub-slice goes to `BACKLOG.md`; backlog means deferred, not deleted.
2. **Visible or it did not happen.** Every PR and report starts with what the owner can now see or run, the exact command, and what is still a placeholder. Proof-only, CI-only or documentation-only work is allowed when it unblocks the active slice or a registered parallel sub-slice, and says so.
3. **Placeholders** only when the slice cannot show output without them. They are small, marked `PLACEHOLDER:` in code and visibly in the UI, have a removal condition, and are never reported as done.
4. **No collisions.** One agent per file area (listed in `STATUS.md`), one open PR per agent, no stacks deeper than one, rebase on the integration branch before opening. If someone else holds the area, comment on their PR instead of opening a parallel one. For duplicates the earlier PR wins.
5. **No status sprawl.** `STATUS.md` is overwritten in place and stays under one screen. Do not create dated checkpoint, handoff or "supersedes" files for routine progress.
6. **Infrastructure only as needed.** CI, pins, migration and release-tooling work is limited to what blocks the active slice or a registered parallel sub-slice. If the same infrastructure problem blocks you twice, report it and return to useful slice work.
7. **Honesty stays.** The evidence rules below still apply. A working demo may be called `DEMO`, not `implemented`.

## Current project identity

The current clean-rebuild research direction is **RS1**. Treat RS1 as the active working name; do not call this direction M1 in new work. RS1 is a new research/build line and does not replace, rewrite, or silently merge the historical V13 or V14 canon.

Before doing work, read:
0. `research/RS1_USER_INTENT.md` — the owner's own words; they outrank summaries. The project name and open owner decisions must not be silently settled.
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


## Historical builds and second-opinion protocol

RS1 is the primary direction, but it is not isolated from prior work. Treat earlier builds, branches, experiments, abandoned proposals, bug reports and failed approaches as a searchable engineering knowledge base. Reuse good ideas and code when justified; also preserve why an approach failed so the same mistake is not repeated.

Use this default perspective order when evaluating a substantial design or implementation decision:
1. **RS1 — primary proposal and decision baseline.**
2. **M1 — second opinion:** alternative interpretation, counterproposal and challenge to RS1.
3. **V14 — third opinion:** additional architecture, implementation and testing experience.
4. **V13 — fourth opinion:** older foundations, prototypes, constraints and reusable components.
5. **Other builds, branches, issues, commits, external research and fresh experiments** as needed.

This is a default review order, not a cap or a mandatory ceremony. Use only as many perspectives as the problem warrants; use more when the stakes, uncertainty or complexity justify it. Do not force a comparison when an older build has no relevant evidence. Do not assume the newest design is automatically correct or the oldest code is automatically obsolete. Record what was reused, rejected or adapted and why.

When a relevant older build may contain an implementation, decision or failure analysis, inspect it before reinventing the solution. Search history, branches and source files as appropriate. A failed approach can be valuable evidence.

## Autonomy: keep progressing without unnecessary user handoffs

The user expects agents to work proactively and thoroughly, not to stop at the first obstacle or repeatedly ask for instructions already covered by the repository and project history.

When a task encounters a problem:
- investigate the failure and its surrounding code/tests/logs;
- form multiple plausible hypotheses;
- inspect relevant older builds and external primary sources;
- try safe, reversible alternatives;
- add focused tests and telemetry;
- continue through adjacent work that is clearly within the task's intent;
- maintain a concise decision/evidence log and report unresolved blockers precisely.

Do not stop merely because an initial approach fails, a detail is unspecified but has a safe conventional default, or an experiment produces an unexpected result. Use a documented [Default] when reversible and low-risk; label assumptions and keep moving. If a result is ambiguous, design a discriminating test rather than asking the user to guess.

Ask the user only when a genuinely user-owned decision is required, when multiple materially different interpretations cannot be resolved from project context, or when proceeding would cross a permission/safety boundary. Do not ask the user to repeat information already present in the canonical docs, repository history or available project context.

“Go all out” means thorough research, ambitious engineering, independent debugging and persistence within the authorized scope. It does not mean destructive or irreversible actions without approval.
