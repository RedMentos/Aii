# Agent Instructions — RS1

## Current project identity

The current clean-rebuild research direction is **RS1**. Treat RS1 as the active working name; do not call this direction M1 in new work. RS1 is a new research/build line and does not replace, rewrite, or silently merge the historical V13 or V14 canon.

Before doing work, read:
1. `research/RS1_CANONICAL.md`
2. The linked detailed research review named there.
3. `research/RS1_INTEGRATED_COGNITIVE_ARCHITECTURE_20261212.md` for the intended internal structure, connections, state/learning/action flows and unresolved architecture decisions.
4. `research/RS1_AGENT_DEVELOPMENT_OPERATING_SYSTEM_20261212.md` for the full agent workflow, context/memory architecture, task packets, review gates and execution protocol (mandatory for T2+ tasks; use proportionally for T0/T1).
4. Any relevant existing implementation files and tests before proposing or changing code.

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


## Owner directive — execution over process overhead (2026-12-16)

This section is a direct project-owner instruction and takes precedence over any older workflow wording in this file or in linked plans when they conflict.

### Default: keep building

- **Do not invent blockers.** Do not stop work because a checklist item, local environment, physical device, research citation, architecture debate, review ceremony, documentation update or preferred tool is unavailable.
- Development is currently GitHub/cloud-first. Use repository branches, GitHub APIs, hosted CI, cloud/Linux environments and available tools. A local checkout, desktop or Redmi/Termux session is **not** a prerequisite for ordinary research, coding, tests, experiments, commits or PRs.
- If one route is unavailable, choose another useful route and continue. Record the exact limitation only where it affects the validity of a claim or the next concrete action. “Not tested on Redmi” is a test-coverage note, not a development blocker.
- Treat failed experiments as information. Change the hypothesis, implementation or measurement and run the next discriminating experiment. Never present an intermediate result as project completion.
- Keep producing usable, runnable, inspectable intermediate builds. Prefer working code and reproducible tests over status-only PRs, process documents, speculative plans or endless architecture discussion.
- Use multiple seeds, baselines, model sizes, architectures, training recipes and ablations whenever they help distinguish explanations. Do not stop after one seed or one toy result when a practical next experiment is available.
- Historical V13/V14/M1 decisions and process documents are context and evidence, not immutable constraints. Preserve their useful knowledge, but supersede or simplify outdated instructions when they obstruct the current RS1 owner intent. Do not let a previous agent silently turn a tentative suggestion into a permanent gate.
- Apply process proportionally. A simple task does not need a committee, elaborate task packet, repeated approval, mandatory fresh-context ritual or exhaustive document synchronization. Review and verification should improve the result, not become a substitute for building it.
- Do not label normal work BLOCKED, STOPPED, NOT_READY or WAITING_FOR_USER unless a specific, present condition truly prevents the next action. State what exact operation is prevented, then continue with all independent work.
- Do not ask the user to approve routine, reversible work inside the repository: reading, researching, editing project files, writing tests, running safe experiments, creating branches/commits/PRs, or comparing alternatives. Use reasonable reversible defaults and keep the user informed through visible GitHub artifacts.

### Narrow hard safety boundaries

Keep genuine safety controls. Stop or seek explicit authorization only for a concrete action that could plausibly cause serious physical/person-targeted harm, enable abuse, expose private data or credentials, gain unauthorized access, bypass a real permission boundary, or perform destructive/irreversible external actions outside the agreed project scope. Use least privilege and preserve auditability.

Do **not** inflate this narrow boundary into a general prohibition on ambitious AI research, model training, weight updates, recurrent learning, self-improvement experiments, simulation, synthetic data, code execution in the project CI/cloud environment, or harmless capability development. Evaluate the actual action and context, not alarming labels or speculative worst-case chains.

### Evidence without paralysis

- Clearly distinguish measured, calculated, estimated, hypothesized and untested claims.
- Missing evidence limits what may be claimed; it does not automatically prevent implementation or the next experiment.
- Tests should be run in the best available environment. Record environment and exact command. Use hosted CI/cloud/Linux when local execution is unavailable.
- Physical-device claims require physical-device evidence. Absence of that evidence must never be misrepresented, but it must not hold up unrelated development.
- “Implemented” still means the relevant code path actually works and has tests appropriate to the claim. This standard is not permission to stop at documentation, nor a demand that every experimental slice already prove the entire final system.

### Expected agent behavior

Take the user's stated end goal seriously and reason from it. Do not obey old process text mechanically when doing so defeats the goal. Do not declare victory because a benchmark passed, a PR was opened, or a research question was answered. Treat every result as a stepping stone: identify the next useful improvement and continue. The user should be able to try meaningful intermediate software as early and as often as practical.
