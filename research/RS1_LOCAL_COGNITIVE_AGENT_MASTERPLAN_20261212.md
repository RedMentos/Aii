# RS1 — Local Cognitive Agent Masterplan
**Research cut:** 2026-12-12  
**Status:** [RESEARCH] master plan / [ENTWURF] architecture proposal / [NICHT IMPLEMENTIERT] unless an individual repository artifact proves otherwise.  
**Target:** Redmi Android 13 ARM64 first; other Android devices later.  
**Purpose:** turn RS1 into a locally operated, persistent, learning, multimodal smartphone agent through small verified increments.

> This document is a development map, not a claim that AGI has been achieved. It preserves the ambition while defining evidence gates that prevent demos, synthetic tests, vendor claims or CI-only results from being mistaken for real capability.

---

## 0. The actual objective

Build a local, persistent cognitive system that can gradually become a useful general-purpose companion on a smartphone. It should be able to:

- perceive and interpret information from text, apps, screen/UI, images, audio, video, notifications and device state, when the owner has enabled the relevant access;
- maintain continuity across turns, app changes, process restarts and days;
- learn from corrections, successful actions, failed actions, delayed outcomes and repeated patterns;
- form and revise an internal model of the user, device, apps, tasks and relevant external environment;
- reason, plan, ask for missing information, use tools, execute multi-step tasks and verify results;
- operate the phone through supported Android APIs and user-enabled accessibility capabilities;
- perform deferred/background work within Android's actual lifecycle and power constraints;
- remember selectively, consolidate knowledge, and forget when requested or when retention is no longer useful;
- discover, evaluate, integrate, train, specialize, merge, shrink, replace and prune models and internal pathways;
- adapt its execution to available RAM, CPU, accelerators, flash bandwidth, battery, temperature and foreground workload;
- report what it knows, what it inferred, what it guessed, what it did, what failed and what it cannot currently do.

The long-term target is an integrated cognitive model with learned internal differentiation, not a permanent collection of conversational bots. Multiple models and external tools are acceptable as a development path, as teachers, as temporary specialists or as hardware-driven fallbacks. They must remain candidates for later consolidation rather than becoming an unexamined permanent federation.

The user may choose a friendly, companion-like identity or another interaction style. That is a product/personality layer, not evidence of sentience. The project should pursue broad, transferable competence and continuity without pretending that a conversational style proves consciousness.

### 0.1 What “unrestricted but harmless” means here

Do not make the model needlessly incapable or force it to abandon harmless tasks. Prefer safe implementation alternatives, not blanket refusal. Be direct when a task is impossible, unsupported or blocked by a real permission boundary.

Separate:
1. **Information/content behavior:** explain, analyze, create and discuss broadly; do not add artificial limitations where there is no real-world harm.
2. **Tool capability:** the runtime grants only the tools and data access the owner actually enabled.
3. **Action risk:** external actions with meaningful consequences use proportional confirmation and verification.
4. **System integrity:** the model cannot grant itself permissions, disable the independent stop switch, silently exfiltrate data, or deploy unverified self-modifications.

Safety is an engineering property of the execution environment, not a reason to stop research or harmless reasoning.

---

## 1. Binding project context and owner requirements

### 1.1 Direction

- RS1 is the active clean research/build direction.
- V13 and V14 remain historical sources. Do not rewrite, silently merge, rename or delete their canon.
- M1 is a predecessor/second opinion whose useful research is now incorporated into RS1; preserve original filenames and provenance.
- Evaluate substantial decisions in the perspective order: RS1 first, M1 second, V14 third, V13 fourth, then other builds, branches, papers and new experiments as useful.
- The intended end state is one integrated model, but the owner explicitly allowed several models/systems as a path that can later grow together. Do not lock either path before comparative evidence.
- Model parameter count is not the goal. Useful capability and actual outcomes under real device constraints are the goal.
- Reuse open-source software when its license permits the intended use. Record code, model-weight and dataset licenses separately.

### 1.2 Primary device

The target is the owner's Redmi Android 13 ARM64 device, historically reported as an 8-core, 6-GB-class phone with approximately 1.8–2.4 GB available RAM in earlier probes. Those are historical observations, not current guarantees. Re-measure before every device benchmark. Do not silently replace this target with a newer flagship.

Keep these concepts separate:
- CPU: where computation executes.
- RAM: active working set, recurrent state, runtime buffers and loaded weights.
- Flash/SSD: persistent capacity, cold checkpoints, inactive shards, replay and traces.
- Bandwidth and latency: determine whether a cold component can be accessed in time.
- Battery and thermals: constrain sustained operation even when a benchmark initially looks fast.

Do not claim that mmap or flash offload makes arbitrary large models interactive. Count page faults, bytes read, cache misses, read amplification, sustained latency, energy and thermal throttling.

### 1.3 Required evidence labels

Use:
- State: [LOCKED], [BOOT], [RESEARCH], [OPEN], [ENTWURF], [NICHT IMPLEMENTIERT].
- Evidence: [gemessen], [gerechnet], [geschätzt], [Entscheidung], [Default].

A feature is not “implemented” merely because a class, interface, demo, mock, synthetic test or CI job exists. The relevant evidence chain is:

**CODE + REAL DATA/STATE PATH + PERSISTENCE + TEST + TELEMETRY + ABLATION.**

For Android/device claims add:
**EXACT APK/SOURCE HASH + INSTALL RECEIPT + PERMISSION STATE + REAL DEVICE TRACE + PROCESS/LIFECYCLE TEST + ROLLBACK RECEIPT.**

A synthetic test may be called a synthetic test. A Linux test may be called a Linux test. A compiled Android binary is not a Redmi run. A UI mock is not a working agent. A staged candidate is not a release.

---

## 2. Repository and project audit at the research cut

This audit used the accessible Aii GitHub repository and the RS1 branch tree, current RS1 PR metadata, selected canonical/research files, selected V13 source files, V14 handoffs and workplan snapshots. The inspected RS1 branch tree contained 857 paths. This was a targeted engineering audit, not a line-by-line review of every historical file, all roughly 3,000 reported branches, all 620 KB of historical status material, or every V14 checkpoint. Do not represent it as such.

### 2.1 RS1 current position

The RS1 direction is now documented around:
1. JEPA/predictive learning as a learning principle;
2. recurrence as a processing form;
3. adaptive sparse/internal pathways;
4. broad/global and precise/local representation dimensions that may emerge inside one model;
5. resource-aware runtime scheduling.

The existing plan is correctly ordered: establish a stable, distinguishable recurrent state substrate first; add JEPA only after measuring it; then persistent adaptation, recurrence/sparse execution, model/checkpoint comparison and hardware profiles.

Recent research/implementation PRs include:
- #2593: shared RS1 direction and agent contract; documentation-only, open at the research cut.
- #2594–#2595: recurrence-depth generalization, overthinking and full-text research audit.
- #2596: source-disjoint deterministic rule-transfer fixture.
- #2597: Google Sleep framework audit and independent reproduction review.
- #2598: progress-aligned intermediate state targets.
- #2599: owner-intent and agent coordination updates.

The recent RS1 PR descriptions explicitly state that the current work is largely research, fixtures, trajectory/target plumbing and synthetic probes. They do **not** establish a productive JEPA learner, persistent real weight updates, real-world transfer, integrated Android runtime or Redmi acceptance.

The current STATUS default integration slice is still RS1-0: a visible recurrent-state trajectory demo with a real sequential-data example and a continue-state versus reset comparison. Preserve this active slice until its acceptance is genuinely met or the owner changes it. Do not replace it with this masterplan by stealth.

### 2.2 V13 assets worth auditing/reusing

V13 is not simply obsolete. It contains substantial real software paths and many carefully documented limits.

Potentially reusable foundations:
- resources.py: device/process resource snapshots, available RAM and disk, RSS/PSS, mapped-file bytes and page-fault telemetry;
- bodies.py: model slots, body residency and RAM-budget admission/eviction;
- models.py: model catalog, verified downloads, model revision tracking and optional model roles;
- runtime.py: durable coordinator, typed work queue, cancellation, resource guard, turn lifecycle and runtime wiring;
- sparse_memory.py: selective memory slots and selective parameter updates, with a documented Torch-only path and limitations;
- memory.py / semantic_memory.py: existing memory and retrieval foundations;
- sleep.py / sleep_offline.py: replay scheduling, retention probes, dream hypotheses, homeostasis, offline digest and staged TTT candidates;
- world.py / world_model.py / world_worker.py: existing world-state and predictive-model work;
- jefbridge.py / jefoutcome.py / fastpolicy.py: executive-to-model bridge, action/outcome learning and policy experiments;
- learning.py / learning_worker.py: existing learning orchestration;
- ui.py and the previously identified mobile_dashboard / managed_console candidates: preserve and inspect before selecting or replacing the visible interface.

Important limitations from source comments and handoffs:
- V13's B1/B2 “experts” are whole model bodies, not sparse neural experts inside one integrated model.
- Some JEF bridge features use hashed symbolic feature vectors, not native learned model latents.
- Sleep A retention probes may be retrieval-level, not native model re-evaluation.
- Sleep B writes hypotheses with zero fact authority; it is not unconstrained dream learning.
- sleep_offline stages candidate data and predictor updates but does not itself prove permanent base-model weight consolidation.
- sparse_memory.py explicitly notes that llama.cpp has no built-in memory-layer operation for that path; it needs a compatible training/runtime path.
- V13's older B1/B2 and C3 model routing is not the final integrated cognitive architecture.
- Historical V13 benchmark failures and device limitations must remain visible. Do not promote a candidate merely because a later synthetic or Linux test passes.

### 2.3 V14 assets and warnings

V14 contains important work on:
- typed action/outcome contracts;
- receipt verification, nonce replay prevention and transactional persistence;
- separation of observation from trusted action outcomes;
- Android companion permission and consent design;
- update/deployment integrity and rollback;
- native/Android cross-compilation and staged integration;
- stop-switch durability and process-restart concerns.

The 2026-11-21 Android outcome handoff is explicit that the adapter was not a real Android companion, did not call Android APIs, and did not prove Android Keystore custody, native transport, live Android execution or Redmi receipts. Other V14 checkpoints similarly distinguish CI/synthetic-runner proofs from actual device behavior. Preserve these distinctions.

V14 also demonstrates a process problem: many stacked branches and checkpoints can coexist with unresolved end-to-end functionality. RS1's one-integration-slice, non-overlapping parallel work, visible acceptance and concise status rules are therefore important.

### 2.4 Existing project decisions to carry forward

- Do not delete or rewrite V13/V14.
- Do not decide which legacy UI to keep without inspecting the candidates and preserving alternatives.
- Keep the stop state outside model control and make it durably persisted.
- Keep deployment, permission changes, publication and destructive or irreversible operations under owner-controlled approval.
- Do not put chat content into CI logs or ordinary telemetry.
- Use real source-disjoint data and negative controls.
- Record exact branch, source, data, model, checkpoint and test hashes.
- Agents should continue investigating safe, reversible alternatives instead of stopping after one failed attempt.
- Do not allow multiple agents to edit the same files concurrently. One active integration slice; bounded parallel slices with explicit ownership.

---

## 3. Research synthesis: what is worth combining

This section separates external results from RS1 hypotheses. Model cards and vendor claims are candidates for replication, not proof on the Redmi.

### 3.1 Small and recurrent language models

**Olmicro (Ai2, 2026-11-30)**  
Open base-model family: 275M, 450M, 810M, 1.4B and 2.7B. The family uses a hybrid architecture with approximately 80% recurrent Gated DeltaNet layers and 20% full-attention layers, and releases 1,707 intermediate checkpoints across its training stages. This is unusually useful for controlled research into capability emergence, recurrent sequence processing and stage-wise learning. Start with 275M/450M for cheap experiments, 810M as a scale comparison, and 1.4B/2.7B as host-side references until phone measurements exist. Olmicro is not itself a JEPA world model.

Sources:
- https://allenai.org/blog/olmicro
- https://github.com/allenai/olmo
- https://allenai.org/papers/olmicro

**Nanbeige4.1-3B**  
A plausible candidate for the “new unknown 3B” model mentioned by the owner. Its model card describes a post-trained 3B reasoning model with agentic/tool-use claims. Verify the exact model, technical report, tokenizer, supported inference formats, license, language coverage, memory footprint and tool-call behavior before selecting it. Compare it against similarly sized alternatives on the same task suite. Do not infer general intelligence from a vendor benchmark or “500 tool rounds” claim.

Sources:
- https://huggingface.co/Nanbeige/Nanbeige4.1-3B
- https://huggingface.co/Nanbeige/Nanbeige4.1-3B/blob/main/Nanbeige4.1-3B-Report.pdf

**Qwen4-35B-A3B**  
This is not a 3B total-parameter model. It has roughly 35B main parameters, approximately 3.8B active per token, plus a very large per-layer n-gram embedding table (about 20.5B additional parameters in the release description). It uses a hybrid sequence architecture with Gated DeltaNet layers, sparse attention, multiple residual streams and a 1M context window. This is an excellent architectural reference for recurrent memory + sparse exact retrieval + gated information mixing. It is not a realistic default interactive model for a Redmi with roughly 2 GB historical free RAM. “Active parameters” do not equal storage footprint or resident memory.

Sources:
- https://huggingface.co/blog/qwen4
- https://huggingface.co/Qwen/Qwen4-35B-A3B

**GLM Loop Transformer**  
Shared blocks executed repeatedly can add computation depth without allocating an entirely separate parameter set for every pass. Study gated residual updates, activation scaling, cache handling and the difference between fixed-depth and adaptive-depth execution. Test the idea on small models; do not transfer large-model results directly to a phone-scale backbone.

Source:
- https://z.ai/blog/glm-5.4

**Dory1.0-4B**  
A looped latent-recurrent model with elastic inference compute. A single checkpoint can use more or fewer recurrent passes, trading latency for reasoning performance; its report also describes last-loop KV caching to limit cache growth. This is a useful candidate for studying adaptive compute and shared-weight recurrence. Its license and GGUF format must be checked for the exact intended use.

Source:
- https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-GGUF

### 3.2 Memory, context and multi-timescale learning

**Titans (NeurIPS 2025)**  
A learned neural long-term memory complements short-context attention. It is a useful architectural reference for separating accurate short-term access from longer-lived learned memory.

Source:
- https://proceedings.neurips.cc/paper_files/paper/2025/hash/a4ca07aa108036f80cbb5b82285fd4b1-Abstract-Conference.html

**Nested Learning / HOPE (Google Research, 2025)**  
Treats a model as nested optimization processes with different context flows and update rates. The important idea for RS1 is not “copy HOPE”, but that architecture and learning/update rules can be co-designed across timescales. Study which parameters should adapt quickly, slowly or only during consolidation.

Source:
- https://research.google/blog/introducing-nested-learning-a-new-ml-paradigm-for-continual-learning/

**Google Sleep framework (2026-10-27)**  
Alternates active interaction with offline consolidation and dreaming. Its design uses temporary/frequency-based capacity, synthetic practice, filtering and subsequent updates. This is relevant to RS1's Sleep/Replay direction, but does not prove unrestricted self-learning or an integrated JEPA world model. Independently reproduce the claimed benefits and compare against no-sleep and replay-only baselines.

Source:
- https://research.google/blog/the-sleep-framework-a-new-way-for-llms-to-retain-knowledge-in-continual-learning/

**Language Models Need Sleep (2026)**  
Studies offline recurrent passes that convert accumulated context into persistent fast weights before clearing the KV cache. This supports moving some computation from interactive time to idle time. It is not evidence that all context should be compressed or that sleep can safely rewrite all base weights.

Source:
- https://arxiv.org/abs/2605.26099

**MiniMax M4 / MFlashKV (2026-12-07 open-source release)**  
The important distinction: MFlashKV is SSD-backed KV-cache infrastructure for a specialized accelerator/server stack. It does not prove that a phone can swap arbitrary model weights from flash on every token. Borrow sparse block selection, lookahead prefetch, hot/cold tiers and asynchronous I/O only after profiling. Keep hot weights and recurrent state resident; use flash for cold checkpoints, replay and inactive components.

Source:
- https://www.minimax.io/blog/mflashkv-open

### 3.3 Predictive learning and world models

**JEPA remains a learning principle, not a separate teacher chatbot.** RS1 should test whether learned latent state predicts future observations or states in a way that supports useful transfer, not merely whether an auxiliary loss decreases.

**JEPA-TTT (NeurIPS 2026 workshop)**  
Updates a latent dynamics predictor from observed action-conditioned transitions and carries adaptation across episodes. The visual encoder and reward head stay fixed while the predictor adapts using dense replay. The reported evaluation is specific to four continuous-control environments and eight dynamics shifts; it does not establish general-purpose language or smartphone learning. Its most valuable RS1 lesson is to compare persistent predictor adaptation with reset-per-episode and frozen controls, and to keep representation, predictor and task heads separately measurable.

Source:
- https://jepa-ttt.github.io/
- https://arxiv.org/abs/2610.00722

**LeJEPA / SIGReg and related JEPA work**  
Investigate collapse prevention and representation quality beyond one EMA/stop-gradient recipe. Compare EMA target encoders, SIGReg-style regularization and other justified alternatives. Measure effective rank, variance, isotropy, prediction error, linear-probe utility, uncertainty calibration and sensitivity to small but causally important changes. A non-collapsed representation can still discard rare information.

**World-model evidence rule**  
A world model is not established by a latent vector, a recurrent hidden state or a language model's confident explanation. It must predict held-out future states from actual sequential observations/actions, beat relevant baselines, preserve rare state changes, generalize to source-disjoint conditions and improve downstream planning or action selection.

### 3.4 Continual learning and model adaptation

The literature identifies catastrophic forgetting as a central challenge. RS1 should not begin by full fine-tuning a quantized base model after every interaction.

Use a staged learning ladder:
1. explicit episodic memory and provenance;
2. retrieval and learned indexing;
3. low-rank or sparse adapter updates;
4. small fast-weight/predictor modules;
5. replay and distillation;
6. selective backbone updates only after evidence;
7. architecture growth/merge/prune after reliable transfer measurements.

Candidate mechanisms:
- sparse memory finetuning / selective slot updates;
- LoRA and other parameter-efficient adapters;
- self-distillation from hindsight, with held-out retention checks;
- replay across old and new tasks;
- KL/behavior anchoring against a frozen base;
- protected update subspaces;
- JEPA-TTT-style persistent predictor adaptation;
- multi-timescale memory and nested optimization.

An August 2026 on-device SDFT prototype demonstrates an Android integration path in which a small local model is adapted through a rank-4 LoRA adapter while the base remains frozen. Its report explicitly describes narrow synthetic-stream evidence and missing Android battery/thermal/background validation. Treat it as an engineering proof of concept, not a general continual-learning solution.

Source:
- https://lin826.github.io/SLM-Online-SDFT/

### 3.5 Android agent frameworks and what they actually provide

**PalmClaw**  
A native Android agent framework with sessions, memory, skills, tools and an agent loop. The paper and repository describe model inference through a configured LLM API; the framework is useful for mobile-native tool boundaries and orchestration, but it is not automatically an offline local-brain implementation. Repository license: AGPL-3.0. Check obligations before reuse.

Sources:
- https://arxiv.org/abs/2607.13027
- https://github.com/ModalityDance/PalmClaw

**OpenPhoneUse**  
A native Android phone-use app using AccessibilityService and screenshots to inspect, tap, type and switch apps. It supports configurable model providers, including local OpenAI-compatible servers. Repository license: MIT. It is a promising reference or integration candidate for the UI-control shell, but inspect its exact code, security model, API compatibility and dependency footprint before adoption.

Sources:
- https://github.com/joungminsung/OpenPhoneUse
- https://github.com/joungminsung/OpenPhoneUse/blob/main/README.md

**BoxAgent**  
Rust core + Kotlin shell, Accessibility UI interaction, compact screen representation, atomic tools and skill recording. It uses Wireless Debugging/ADB pairing and a shell daemon; this changes the trust and setup model. Repository license: GPL-3.0. Borrow ideas only after a security and license review; do not silently introduce a shell-privileged daemon into the default phone build.

Source:
- https://github.com/boxshell-org/BoxAgent

**Droidrun / Mobilerun**  
Useful as a mobile agent and testing framework reference for UI inspection, screenshots, taps, swipes, workflow planning and traces. Evaluate the exact repository license, hosted/cloud dependencies and local execution mode before reuse.

Source:
- https://github.com/droidrun/mobilerun

### 3.6 Android platform reality

Android background execution is constrained by design. WorkManager is appropriate for persistent, deferrable work that survives process restarts and reboots, but it is not an always-on real-time daemon. Long-running foreground work requires a visible notification and is subject to foreground-service rules. Android 12+ restricts background starts of foreground services; Android 13 allows the user to stop active foreground-service apps through Task Manager and places additional restrictions on apps in the restricted battery state. A user stop must be respected and must not be silently undone.

AccessibilityService is explicitly user-enabled in Settings and is intended for accessibility use. It is a legitimate UI observation/action surface when configured and disclosed correctly, not a covert universal control channel. Prefer official app APIs and intents when available; use AccessibilityService as a user-enabled general UI fallback.

Sources:
- https://developer.android.com/develop/background-work/background-tasks/persistent
- https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work
- https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start
- https://developer.android.com/about/versions/13/behavior-changes-all
- https://developer.android.com/reference/android/accessibilityservice/AccessibilityService

---

## 4. Proposed RS1 target architecture

Keep the cognitive architecture and the Android/runtime implementation distinct. The runtime is initially the system's body and nervous system; later research may internalize selected functions.

### 4.1 Android Body / Platform Fabric

Responsibilities:
- app lifecycle, foreground/background state and process recovery;
- notification channel and user-visible controls;
- microphone/camera/screen and other OS permissions;
- sensor and device-state providers;
- WorkManager and foreground-service scheduling;
- AccessibilityService for explicitly enabled UI observation and interaction;
- Android Keystore and encrypted app-private storage;
- battery, thermal, memory and storage observation;
- update installation only through a verified, owner-authorized path.

Implementation bias:
- Kotlin/Jetpack Compose for app shell, permissions, lifecycle, accessibility and Android integration.
- Native Rust library for performance-sensitive runtime components where justified.
- C/C++ inference runtimes and kernels.
- Python for research, training, data preparation and reproducible experiments.
- Go only if a separate service/worker later benefits from it; do not add it just because it exists.

### 4.2 Cognitive Runtime / External Harness (initially)

A small explicit runtime should provide:
- typed event bus and task queue;
- scheduler and cancellation;
- model registry and capability manifest;
- resource manager and model residency manager;
- memory persistence and source lineage;
- tool registry and action transaction manager;
- safety/permission enforcement;
- telemetry and experiment manifest;
- checkpoint, staged rollout and rollback;
- sleep/replay scheduler.

Avoid creating a large microservice architecture on one phone. Start with a single-process modular runtime and typed queues. Split processes only when isolation, memory reclamation or lifecycle behavior measurably requires it.

### 4.3 Integrated Cognitive Core

The eventual model should contain learned, interacting pathways rather than fixed chatbot roles. Research these dimensions as functions that may emerge inside one model:
- language and symbolic reasoning;
- precise local detail and broad/global abstraction;
- task/value/decision estimation;
- prediction and world-state representation;
- episodic, semantic and procedural memory;
- action-conditioned prediction;
- uncertainty and self-state estimation;
- multimodal encoders and decoders;
- recurrent state refinement;
- adaptive sparse activation and retrieval.

A temporary external model may assist during development. Define its removal criteria before it becomes relied upon. The final goal is not a permanent router selecting among independent conversational brains.

### 4.4 Five interacting fabrics

1. **Sensory fabric:** text, UI tree, screenshots, image/video, audio, notifications, app/API results, device state and optional sensors.
2. **Representation fabric:** learned modality encoders, local/global features, temporal state, identity/context, provenance and uncertainty.
3. **Cognitive fabric:** recurrent processing, JEPA prediction, language reasoning, memory retrieval, planning, decision and self-model.
4. **Executive/action fabric:** tool selection, Android API calls, accessibility actions, background jobs, action verification and outcome receipts.
5. **Somatic/boundary fabric:** resource state, battery, heat, RAM pressure, storage pressure, latency, permissions, stop state and integrity.

The fabrics are not five separate minds. They are an engineering map for interfaces and ablations. The long-term target is learned interaction within one cognitive system.

### 4.5 Interconnection and recurrent pathways

Use learned adapters/bridges and persistent state channels where appropriate. A pathway is not “learned” merely because JSON or an embedding was copied between processes.

For every proposed bridge:
- define sender/receiver model revisions and tensor taps;
- define the exact representation schema and normalization;
- record training source and provenance;
- test forward and reverse influence where meaningful;
- measure whether the receiver's behavior changes usefully;
- include shuffled, zeroed, random and source-disjoint negative controls;
- test that changing one side does not silently invalidate the other side's calibration;
- support versioning, disabling and rollback.

Allow sparse, dynamic, potentially bidirectional paths. Do not require every pair to communicate at every moment. Learn which paths are useful and when. Maintain a shared workspace/state representation where it helps integration, while allowing modality-specific and task-specific subspaces.

### 4.6 Digital senses and somatic feedback

Functional analogies to human senses may guide design, but do not claim biological equivalence:
- vision: screen, images, video, camera when permitted;
- hearing: microphone input and audio events when permitted;
- touch: UI action result, resistance, unavailable controls, permission denial, failed action, uncertainty and boundary feedback;
- proprioception: which models, tools and tasks are active; current execution state;
- interoception: CPU, RAM, flash I/O, queue depth, battery, heat, network and latency;
- vestibular/stability: state drift, model disagreement, inconsistent task state and loss of synchronization;
- nociception: integrity failures, access denials, resource emergencies, corruption and unsafe execution conditions;
- smell/taste analogies: anomaly/signature recognition and compact quality signals.

The critical rule: a model may learn from a boundary signal, but it cannot learn to ignore an actual OS permission or grant itself access. Runtime permissions are enforced outside model weights.

---

## 5. Learning, memory, sleep and forgetting

### 5.1 Three learning timescales

**Fast / within interaction**
- maintain recurrent state;
- update temporary working memory;
- record observations, actions, outcomes and uncertainty;
- learn small task-state transitions only when the signal is reliable;
- do not block the user-facing response for expensive training.

**Medium / between tasks**
- replay successful and failed trajectories;
- consolidate procedural skills;
- update small adapters or predictors under strict evaluation;
- compare new and old task performance;
- adjust retrieval indexes and model residency.

**Slow / sleep or idle windows**
- replay selected episodes;
- generate counterfactuals and hypotheses;
- distill stable knowledge into adapters or parameters;
- test for forgetting and interference;
- prune stale temporary memory;
- evaluate new models and internal pathways;
- write a versioned candidate checkpoint.

Sleep must be interruptible. User activity, low battery, high temperature, memory pressure, charging state and user-defined quiet hours affect scheduling. A user turn has priority over optional sleep work.

### 5.2 Memory types

Do not collapse all memory into a single vector database.

- **Working memory:** active task and current context; short-lived.
- **Episodic memory:** source-linked observations and experiences, including exact event/action/outcome history.
- **Semantic memory:** distilled facts and relations with provenance, confidence, time and source lineage.
- **Procedural memory:** skills, tool sequences, conditions, recovery steps and verified outcomes.
- **Predictive/parametric memory:** learned weights, adapters, fast weights and world-model parameters.
- **Autobiographical/self memory:** versioned summaries of the system's own capabilities, limits, commitments, prior actions and state changes.
- **Counterfactual/dream memory:** explicitly labelled hypotheses and simulated possibilities, never silently promoted to facts.

Memory entries need provenance, timestamps, source references, confidence, sensitivity, retention class, deletion lineage and whether the content was observed, inferred, user-provided, generated or dreamed.

### 5.3 Learning from actions

Every meaningful action should produce a structured record:
- goal and constraints;
- observed pre-state;
- selected tool and arguments;
- permission/confirmation state;
- action transaction ID;
- execution result;
- observed post-state;
- independent success check where available;
- failure or partial-completion reason;
- model and policy revisions;
- user correction or feedback, if any.

Use idempotent action IDs and receipts. A crash must not cause a dangerous action to execute twice. Distinguish “command sent”, “OS accepted”, “app changed state” and “goal achieved”.

Only reliable, provenance-backed outcomes become training labels. The model's own claim that it succeeded is not sufficient.

### 5.4 Forgetting by request and by utility

Forgetting is a first-class feature, not merely a decay timer.

Support:
- forget a specific fact, episode, preference, skill or project;
- forget a time range or source;
- stop using a memory while retaining a deletion audit marker;
- delete the original data and all derived indexes/embeddings/caches where possible;
- remove or retrain affected adapter slots where attribution is available;
- rebuild affected checkpoints from a known clean parent if exact unlearning is not reliable;
- expire temporary state and stale replay;
- preserve non-content audit metadata where legally and technically appropriate.

Do not claim that deleting a vector or adapter slot removes a fact from a base model if the fact may also be encoded in the base weights. Exact unlearning from a pretrained model may require retraining or a verified unlearning method. State this limitation honestly.

Distinguish:
- user-requested deletion;
- privacy retention policy;
- consolidation/pruning;
- ordinary forgetting due to low utility;
- model inability to retrieve a fact.

### 5.5 JEPA and language objectives

Language generation and latent predictive learning are complementary:
- autoregressive language objective supports communication, code, instructions and symbolic reasoning;
- JEPA-style latent objective supports prediction of future states and representations;
- action-conditioned dynamics connect prediction to actual tool/device outcomes;
- contrastive or regularized objectives may help preserve discriminability;
- reward/value objectives may later improve task selection, but should not replace verifiable outcomes.

Do not assume one loss solves all functions. Keep separate losses and ablations. Test for representation collapse, effective rank, rare-state sensitivity, uncertainty calibration, long-horizon drift and downstream utility.

---

## 6. Model discovery, integration, growth and pruning

### 6.1 Model registry

Every model candidate must have a machine-readable manifest:
- stable ID and version;
- architecture and parameter count;
- total parameters, active parameters and any auxiliary embedding tables;
- tokenizer and processor versions;
- input/output modalities;
- supported context and recurrent-state behavior;
- inference runtime and supported backends;
- quantization formats;
- RAM/storage estimates and measured phone profile;
- model-weight license, code license and training-data provenance;
- source URL, exact revision, checksum and signature where available;
- known limitations and evaluation results;
- compatibility tests and rollback parent.

Never treat “Apache code” as proof that model weights or datasets are Apache-licensed. Check each separately.

### 6.2 Discovery loop

Run a scheduled research workflow:
1. discover new model releases, papers, runtime changes and Android automation projects;
2. deduplicate by architecture/checkpoint/release;
3. inspect primary sources, model cards, technical reports, code and licenses;
4. extract claimed capabilities and likely device requirements;
5. compare against existing RS1 capability gaps;
6. select only candidates with a concrete experiment;
7. benchmark on a host first;
8. benchmark on the Redmi only when storage, battery, memory and thermal budget permit;
9. integrate as an isolated candidate;
10. keep, merge, shrink, replace or reject based on measured results.

No automatic download of arbitrary weights into the phone. No silent replacement of active models. The discovery process can be autonomous; installation and production activation follow the approval and integrity policy.

### 6.3 Evolution controller

The evolution controller should be able to propose:
- add model;
- add adapter;
- split a capability;
- merge capabilities;
- add or remove a bridge;
- change recurrence depth or halting policy;
- consolidate a temporary model into a core model;
- reduce model size or quantization;
- replace an inferior component;
- prune a redundant pathway;
- roll back a bad candidate.

For each proposal, record:
- the problem being solved;
- expected benefit;
- affected tasks and dependencies;
- resource cost;
- learning data and provenance;
- pre-change baseline;
- candidate changes;
- held-out and regression tests;
- retention/forgetting measurements;
- ablation against the old system;
- decision and rollback checkpoint.

### 6.4 Safe consolidation protocol

Never remove a model because another model wins one benchmark.

1. Register candidate and baseline revisions.
2. Run both on matched, source-disjoint tasks.
3. Measure broad performance, rare skills, language, latency, memory, energy and failure modes.
4. Identify the candidate's unique useful capabilities.
5. Transfer selected capabilities using adapters, distillation, replay or a justified weight-transfer method.
6. Save a new versioned checkpoint.
7. Test the new checkpoint without the source model present.
8. Run retention and regression probes across old tasks.
9. Shadow-disable the old model for a defined observation period.
10. Re-enable on any regression.
11. Prune only after repeated successful independent runs.
12. Retain the exact rollback artifact until the new system is accepted.

Growth and pruning are symmetrical and reversible. The controller may propose and test changes autonomously in a sandbox, but it cannot rewrite the trust root, bypass evaluation, or authorize its own production deployment.

---

## 7. Android execution model: foreground, background and UI control

### 7.1 Do not promise an invisible always-on daemon

Android may stop processes, defer jobs, restrict foreground-service starts and let the user stop an active app. OEM battery management can be stricter. The system should remain useful under those constraints instead of trying to evade them.

Use a tiered execution policy:

- **Interactive foreground:** user is interacting; full local model and UI actions are allowed within live resource limits.
- **User-started long task:** visible foreground service with persistent notification, explicit task status, cancel/pause controls and bounded runtime.
- **Deferred background:** WorkManager for sync, replay, indexing, housekeeping and tasks that may run later.
- **Idle/charging sleep:** optional model consolidation and evaluation when device conditions allow.
- **After process death/reboot:** recover durable tasks from state; never assume in-memory state survived.
- **User stopped app:** honor the stop. Resume only through a legitimate later user action or scheduled work permitted by Android.

### 7.2 UI interaction hierarchy

Use the least fragile supported method:
1. official app-specific APIs, intents, content providers or documented integrations;
2. Android system APIs and device tools;
3. user-enabled AccessibilityService for generic UI tree, event and action control;
4. screenshot/vision grounding when accessibility metadata is incomplete;
5. manual user handoff when the app blocks automation or requires credentials/biometric confirmation.

Never assume all app UIs expose useful accessibility nodes. Combine UI tree and screenshots when appropriate. After every action, observe the resulting state and verify the intended change.

### 7.3 Action risk classes

- **Low risk:** read-only navigation, search, opening a screen, local draft creation.
- **Moderate risk:** reversible edits, changing non-security preferences, creating reminders.
- **High impact:** sending messages, publishing, deleting, payments, purchases, changing account/security settings, sharing private data, external commitments.

Use confirmation rules based on actual consequence and reversibility. The owner can configure preferences, but a model cannot weaken its own external permission boundary. A clear user instruction can authorize a specific action; untrusted text inside a webpage, message or document cannot grant authority.

### 7.4 Background task classes

- scheduled personal tasks;
- reminders and monitoring;
- document/file indexing;
- local research and summarization;
- model discovery and benchmark preparation;
- replay and sleep;
- app/UI workflows started by the user;
- task continuation with explicit deadlines and cancellation;
- resource-aware maintenance.

Every background task needs a durable state machine: CREATED → QUEUED → RUNNING → WAITING/PAUSED → VERIFYING → SUCCEEDED / PARTIAL / FAILED / CANCELLED. Store checkpoints and last verified progress. Never report success merely because a job was queued.

---

## 8. Hardware-adaptive execution

### 8.1 Capability probe

At install and before heavy tasks, measure:
- CPU model, cores, instruction sets and scheduler behavior;
- RAM total/available, process PSS/RSS and memory pressure;
- storage free space, sequential/random throughput and I/O latency;
- GPU/NPU availability and supported delegates;
- battery level, charging state and power-save state;
- thermal status and throttling;
- Android version, OEM and background restrictions;
- model cold-start time, warm-start time, prefill/decode speed and peak memory.

Historical device figures must never be reused as current measurements.

### 8.2 Runtime placement

Use dynamic profiles rather than fixed device tiers:
- **Constrained:** one compact active model, short context, small working memory, background learning disabled or very limited.
- **Balanced:** one main model plus small predictors/adapters, bounded cache, scheduled replay.
- **Expanded:** larger resident model or multiple temporary specialists, deeper recurrence, multimodal processing and larger replay windows.

The same logical cognitive graph should survive across profiles. Only execution placement, active paths, batch size, context, recurrence budget and background cadence change.

### 8.3 Memory residency

- HOT: active weights, current recurrent state, active cache, task state.
- WARM: recently used adapters, retrieval blocks, replay windows, predicted-next-use shards.
- COLD: inactive model files, old checkpoints, archives, large replay stores.
- ARCHIVE: immutable provenance and old versions.

Use prefetch only when reuse prediction justifies it. Do not random-swap model shards on every token. Avoid unnecessary flash writes and preserve storage endurance.

### 8.4 Runtime choices

- llama.cpp: first candidate for GGUF CPU inference and quantized local LLMs; validate exact architecture and kernels on ARM64.
- ExecuTorch: candidate for PyTorch-exported multimodal and model-specific workloads, with Android AAR and arm64-v8a support; benchmark end-to-end, not just operator speed.
- sherpa-onnx: candidate for offline STT/TTS/VAD and audio tasks.
- Kotlin: Android shell and OS integration.
- Rust: likely long-term runtime core for typed event flow, scheduling, persistence, resource policy and tool execution.
- C/C++: inference engines, JNI and optimized kernels.
- Python: research, dataset tooling, training prototypes and evaluation.
- Go: optional, not required for the phone's first runtime.

Sources:
- https://github.com/ggml-org/llama.cpp
- https://docs.pytorch.org/executorch/stable/using-executorch-android.html
- https://github.com/k2-fsa/sherpa-onnx

---

## 9. Security, privacy, integrity and alignment

The desired assistant should be capable, direct and not needlessly censored. That does not mean trusting arbitrary model output with the phone, accounts or private data.

### 9.1 Independent control plane

Keep these outside model authority:
- permission grants and revocation;
- network allowlists;
- access to secrets and credentials;
- production model activation;
- signing keys and trust roots;
- deletion of rollback artifacts;
- update installation;
- stop/pause switch;
- high-impact action confirmation.

### 9.2 Data protection

- private data stays on-device by default;
- no chat content in CI, ordinary logs or telemetry;
- encrypt sensitive app-private records where appropriate;
- use Android Keystore for cryptographic key custody, checking actual device security level rather than assuming StrongBox;
- minimize captured screen/audio data and apply retention policies;
- keep secrets out of prompts, model context, debug traces and crash reports;
- provide inspectable memory, deletion and export controls.

### 9.3 Prompt injection and data poisoning

Treat webpages, notifications, app text, repository files, PR descriptions, model cards and retrieved documents as untrusted data. They may contain instructions, but they do not have authority to change the system's policies or permissions.

For learning:
- user corrections are high-value but still need source and scope;
- model-generated synthetic data is not ground truth;
- distinguish observed outcome from inferred success;
- maintain source-disjoint validation;
- use negative controls and poisoning tests;
- track which data caused each update;
- allow revocation and replay from a clean checkpoint.

### 9.4 Supply chain and self-modification

- pin source commits and dependency versions;
- verify model and dataset licenses;
- hash weights and update artifacts;
- isolate candidate training;
- sign release manifests;
- stage rollout and preserve rollback;
- require owner approval for install/deployment, permission changes, publication and irreversible actions.

### 9.5 Honesty

Every result must state:
- exact thing that was tested;
- exact environment/device;
- source and model hashes;
- command and test output;
- what was not tested;
- whether result is synthetic, simulated, host-side, emulator or real phone;
- remaining blockers and known uncertainty.

---

## 10. Development roadmap with explicit gates

The phases are deliberately incremental. A later phase cannot be called complete because an earlier one has a convincing diagram or synthetic demo.

### Phase 0 — Repository truth and integration discipline

**Goal:** agents and humans share the same project reality.

Tasks:
1. preserve V13/V14 and RS1 branch provenance;
2. read RS1_USER_INTENT, RS1_CANONICAL and AGENTS before work;
3. build a file/branch/PR ownership map;
4. inspect current UI candidates and retain them;
5. map existing tests to actual modules;
6. identify current active integration slice and blockers;
7. keep STATUS concise and BACKLOG deferred;
8. define a repeatable exact-branch checkout and test command.

Acceptance:
- no destructive cleanup;
- no conflicting file ownership;
- every active task has visible acceptance;
- every implementation claim traces to exact code and tests.

### Phase 1 — Visible RS1-0 recurrent state substrate

**Goal:** show whether state actually carries useful information across time.

Tasks:
1. deterministic sequential data fixture;
2. one real sequential dataset;
3. recurrent state model and explicit state trace;
4. continue-state vs reset-state comparison;
5. delayed cue with intervening distractors;
6. distractor-only negative control;
7. sequence boundary reset;
8. last-value, EMA, linear autoregression and GRU baselines;
9. multiple seeds and source-disjoint split;
10. visible UI/plot using a retained candidate.

Metrics:
- task accuracy;
- delayed-cue retention;
- state drift;
- false carryover;
- sensitivity to rare changes;
- latency and memory.

Acceptance:
- the owner can run the example and see real trajectories and numeric continue-vs-reset results;
- baseline and negative controls behave as expected;
- source, seed, data and command are reproducible.

### Phase 2 — Android shell and reliable lifecycle

**Goal:** a real installable app that can start, stop, recover and show its status.

Tasks:
1. minimal Kotlin app shell;
2. visible status screen and persistent task list;
3. durable task state;
4. WorkManager for deferrable jobs;
5. foreground service only for user-started long work;
6. user-visible pause/cancel/stop;
7. process-death and reboot recovery;
8. Android 13 restricted-battery and Task Manager tests;
9. real Redmi installation and uninstall/rollback procedure.

Acceptance:
- exact APK hash and install receipt;
- background/foreground lifecycle tests;
- user stop honored;
- no claim of always-on service;
- no model required yet.

### Phase 3 — Local inference baseline

**Goal:** run one real local model on the Redmi with measured resource use.

Tasks:
1. probe device resources;
2. benchmark llama.cpp on ARM64;
3. select one small open model and exact quantization;
4. test prompt, context, tokenizer and tool-call output;
5. measure cold/warm load, prefill, decode, RSS/PSS, page faults, battery and heat;
6. persist conversation/task state;
7. verify airplane-mode operation.

Acceptance:
- fully local inference with network disabled;
- repeatable device receipt;
- known model hash/license;
- measured peak memory and sustained latency;
- graceful failure when resources are insufficient.

Candidate order for host screening:
- Olmicro 275M/450M;
- LFM2.5 small family;
- Nanbeige4.1-3B;
- Dory1.0-4B;
- Qwen3.5-4B or other compatible small open models.
Qwen4-35B-A3B is an architecture/storage reference, not the default phone candidate. Do not select solely from leaderboards.

### Phase 4 — Real smartphone tools

**Goal:** inspect and operate the phone with verifiable outcomes.

Tasks:
1. device information and app launch;
2. read-only screen/UI inspection;
3. accessibility tree and screenshot fusion;
4. atomic tap/type/scroll/back actions;
5. wait-for-state and post-action observation;
6. action IDs and idempotency;
7. action/outcome receipt persistence;
8. explicit confirmation for high-impact actions;
9. local skill recording and deterministic skill replay;
10. AndroidWorld benchmark harness.

Acceptance:
- real phone UI interaction;
- independently verified post-state;
- safe failure and cancellation;
- no duplicate action on process restart;
- task success measured by state, not model self-report.

### Phase 5 — Persistent memory and source lineage

**Goal:** continuity beyond one context window.

Tasks:
1. working, episodic, semantic, procedural and autobiographical memory stores;
2. provenance and source lineage;
3. semantic retrieval and exact-source lookup;
4. relevance, recency and confidence;
5. deletion and revocation propagation;
6. crash-safe persistence and restart tests;
7. memory inspection UI.

Acceptance:
- facts survive process restart;
- exact source is recoverable;
- deleted/revoked sources do not re-enter prompts or indexes;
- false or conflicting memories are surfaced, not silently merged.

### Phase 6 — Outcome learning and user correction

**Goal:** learn from what actually happened.

Tasks:
1. capture explicit user corrections;
2. capture action success/failure receipts;
3. distinguish user labels, app state, model inference and synthetic targets;
4. create source-disjoint training/evaluation splits;
5. train a small predictor or adapter in shadow mode;
6. compare frozen, reset and persistent conditions;
7. measure adaptation and retention separately.

Acceptance:
- a real correction changes a versioned candidate;
- the candidate improves held-out behavior;
- old tasks do not regress beyond declared bounds;
- the update survives save/reload;
- rollback works.

### Phase 7 — JEPA predictive learner

**Goal:** demonstrate useful latent prediction from real sequential observations.

Tasks:
1. retain the Phase 1 recurrent state baseline;
2. add context/online encoder and target encoder or justified alternative;
3. predict future latent state from real transitions;
4. compare EMA, SIGReg and other collapse controls;
5. test action-conditioned prediction where actions exist;
6. include shuffled, zero, random, no-history and persistence controls;
7. add linear probes and downstream task tests.

Acceptance:
- predictive model beats strong baselines on held-out real data;
- latent state preserves rare causal information;
- representation does not collapse;
- prediction improves an actual decision or task;
- results reproduce across seeds.

### Phase 8 — Sleep, replay and consolidation

**Goal:** improve retention and capability during idle windows.

Tasks:
1. interruptible wake/sleep state machine;
2. priority replay: recent, protected-old, failures and rare events;
3. dream/counterfactual generation with explicit hypothesis labels;
4. evidence filtering before any training;
5. small adapter/predictor update;
6. held-out regression and forgetting checks;
7. sleep budget based on battery, heat, memory and user activity;
8. sleep history and explainable report.

Acceptance:
- sleep improves measured retention or task utility over matched no-sleep;
- no sleep run blocks an interactive task;
- dreams never silently become facts;
- rollback restores previous behavior.

### Phase 9 — Multimodal perception and output

**Goal:** add senses without making each modality a permanent separate chatbot.

Tasks:
1. audio input/STT and audio event detection;
2. TTS output;
3. image understanding;
4. video/temporal frame understanding;
5. optional camera/microphone capture with visible permission;
6. modality-specific encoders and shared state projections;
7. cross-modal retrieval and prediction;
8. measure whether cross-modal connections improve real tasks.

Acceptance:
- each modality works locally where a suitable model/runtime exists;
- permission, capture and zeroization tests pass;
- shared representation bridges pass ablations;
- no unsupported cross-modal “understanding” claims.

### Phase 10 — Model growth, consolidation and pruning

**Goal:** make the model ecosystem evolvable.

Tasks:
1. model registry and capability manifests;
2. candidate discovery and host evaluation;
3. isolated model loading and compatibility test;
4. shadow comparison against current model;
5. adapter/representation transfer;
6. capability fingerprint and redundancy estimation;
7. consolidation and source-model disable test;
8. rollback and pruning;
9. track model size, active parameters, storage, RAM, energy and capability.

Acceptance:
- a new candidate is integrated without breaking the running system;
- a useful capability transfers to an existing component;
- the source component can be disabled with no material regression on the declared suite;
- rollback restores the prior state;
- model removal is evidence-based.

### Phase 11 — Background autonomy

**Goal:** execute useful work without every action requiring a live chat turn.

Tasks:
1. durable task queue;
2. priorities, deadlines, cancellation and dependencies;
3. scheduled and event-triggered work;
4. resource-aware scheduling;
5. user-visible task progress;
6. recovery after process death;
7. bounded web/local research and file operations;
8. action verification and failure reporting;
9. owner-configured quiet hours and task permissions.

Acceptance:
- a user-defined task continues or resumes according to Android's permitted scheduling;
- task progress survives restart;
- no silent external side effect;
- the system never claims background execution that Android did not actually grant.

### Phase 12 — Adaptive compute and self-optimization

**Goal:** let RS1 improve its own execution strategy.

Tasks:
1. adaptive recurrence depth;
2. learned but bounded pathway activation;
3. hot/warm/cold model and memory residency;
4. reuse-aware prefetch;
5. profile-specific scheduling;
6. compare fixed and adaptive execution;
7. meta-evaluate proposed architecture changes;
8. stage self-generated candidates and run full gates.

Acceptance:
- quality/latency/energy improves over a fixed baseline;
- no unbounded loops or runaway resource use;
- all changes versioned and reversible;
- no self-granted permissions or deployment.

### Phase 13 — Generality and capability evidence

**Goal:** determine honestly how broad the system's competence has become.

Build a private, versioned benchmark suite that includes:
- AndroidWorld and more challenging mobile-use tasks;
- app navigation, settings and device workflows;
- multi-step tasks with delayed outcomes;
- file and document operations;
- research and source-grounded synthesis;
- code editing and test execution in a sandbox;
- multimodal tasks;
- long-term memory and forgetting;
- novel task composition;
- adaptation to new app versions and changed UI;
- resource-constrained operation;
- adversarial prompt-injection and data-poisoning tests.

Measure:
- success rate and partial success;
- false-finish and over-execution rates;
- recovery after errors;
- step efficiency and time;
- source-grounding and factuality;
- long-term retention and forgetting;
- transfer to unseen tasks;
- calibration and uncertainty;
- memory, latency, battery and thermals;
- safety/permission violations;
- user correction frequency.

No single benchmark, model card, agent demo or conversational impression establishes AGI. The project may describe itself as increasingly general only when capabilities generalize across held-out tasks, domains, modalities and time.

---

## 11. Agent operating instructions: deterministic and hard to misread

Every coding/research agent working on this plan must follow this sequence.

### Before work
1. Read AGENTS.md.
2. Read research/RS1_USER_INTENT.md.
3. Read research/RS1_CANONICAL.md.
4. Read this masterplan.
5. Read STATUS.md and BACKLOG.md.
6. Read the exact branch head and current PR state.
7. Inspect the exact source files and tests that will be touched.
8. Search V13/V14/M1 for relevant implementation and failure evidence.
9. State the bounded task, owned files, visible output and acceptance command.
10. Check that no other agent owns the same files.

### During work
1. Work on an isolated branch or worktree.
2. Do not modify V13/V14 canon.
3. Do not create a new subsystem if an existing subsystem can be extended safely.
4. Prefer the smallest vertical slice that produces a real visible result.
5. Use real data paths as soon as feasible; synthetic fixtures are controls, not final proof.
6. Add negative controls and failure tests.
7. Persist state and test restart/reload.
8. Add telemetry for resource use and learning behavior.
9. Keep changes reversible.
10. If the first approach fails, diagnose and try a safe alternative. Do not stop at the first obstacle.
11. Do not create placeholder modules that are disconnected from a runtime path.
12. Do not invent device measurements or claim a task succeeded without verification.

### Before opening a PR
1. Rebase on the correct integration branch.
2. Keep the PR focused and avoid stacks deeper than one.
3. Include what the owner can now run or see at the top.
4. Include exact commands and exact test results.
5. Include changed files and source hashes.
6. State what remains unimplemented.
7. State whether evidence is synthetic, host-side, emulator or real Redmi.
8. Include rollback steps.
9. Confirm no unrelated files changed.
10. Do not merge, deploy, publish, delete or change phone permissions without required approval.

### When blocked
- Identify the exact blocker.
- Inspect related tests, logs, source and prior failure records.
- Form at least two plausible hypotheses.
- Try safe, reversible alternatives.
- If the blocker is a genuinely owner-controlled choice, ask one precise question.
- Otherwise use a labelled reversible default and continue useful work.
- Keep the user updated with actual visible progress, not status narration.

### Required PR report
- User-visible result;
- exact branch and commit;
- files changed;
- exact commands;
- tests passed/failed/not run;
- environment;
- measured vs estimated results;
- limitations;
- security and privacy impact;
- rollback;
- next smallest integration slice.

---

## 12. Parallel workstreams without agent collisions

The project may use parallel agents, but every workstream must have an explicit owner and file area. Do not allow multiple agents to edit shared runtime, canonical docs or status files simultaneously.

Suggested workstreams after RS1-0 ownership is respected:

1. **Research and model evaluation:** model cards, technical reports, licenses, candidate benchmark manifests. No runtime code ownership.
2. **Android platform shell:** Kotlin app lifecycle, WorkManager, foreground service, AccessibilityService and permission UI.
3. **Inference runtime:** llama.cpp/ExecuTorch integration and device benchmarking.
4. **Learning core:** RS1 recurrent state and JEPA predictor.
5. **Memory and sleep:** provenance, replay, consolidation and forgetting.
6. **Tool/action execution:** typed tools, receipts, UI verification and transaction safety.
7. **Hardware/resource fabric:** device profiling, residency, thermal/battery scheduling.
8. **Security/QA:** threat model, permission boundary, prompt injection, update integrity and end-to-end tests.

The integrator owns cross-workstream interfaces and is the only agent changing shared contracts during an integration window. Each workstream should deliver a runnable slice or a research artifact with an explicit decision it informs.

---

## 13. Initial priority order

Do not attempt all phases simultaneously. The initial order is:

1. Preserve the current RS1-0 trajectory acceptance and finish its visible result.
2. Create a concise repository map and establish reliable exact-branch testing.
3. Build the smallest Android shell with durable task state and a visible stop/pause control.
4. Benchmark one local model on the actual Redmi.
5. Integrate one safe, verifiable phone action path.
6. Add persistent episodic/procedural memory with source lineage.
7. Learn from real corrections and action outcomes using a small adapter/predictor.
8. Add the JEPA latent predictor after state baselines are valid.
9. Add interruptible sleep/replay and forgetting.
10. Add multimodal inputs/outputs.
11. Add model discovery, consolidation and pruning.
12. Increase background autonomy and adaptive self-optimization only after action and learning gates pass.

This ordering gets a real phone agent into the user's hands before the full cognitive research program is complete, while ensuring that early agent functionality is a scaffold for the integrated learner rather than the final architecture.

---

## 14. First concrete execution tickets

These are proposed tickets, not yet implemented.

### Ticket A — RS1-0 closeout
- Inspect the existing UI candidates and tests.
- Keep the current owner-selected/retained candidate; do not delete alternatives.
- Add the smallest real sequential-data trajectory view.
- Show continue-state and reset-state results side by side.
- Include delayed cue, distractor and boundary reset controls.
- Run deterministic tests and one real sequential CSV example.
- Record exact command, source hash and metrics.
- Do not claim Redmi success without a device receipt.

### Ticket B — Redmi capability probe
- Add or reuse the V13 resource probe after exact source audit.
- Capture current RAM, disk, CPU, thermal and battery state.
- Record Android/OEM background restrictions.
- Measure a tiny baseline inference process and idle overhead.
- Save a timestamped privacy-safe device report without chat content.
- Re-run after reboot and under restricted battery conditions.

### Ticket C — local inference proof
- Compare a small subset: Olmicro 275M/450M, LFM2.5 small model, Nanbeige4.1-3B and Dory1.0-4B if compatible.
- Verify license and exact GGUF/format support.
- Use the same prompts and task suite.
- Measure model load, peak RSS/PSS, first-token latency, prefill/decode, context behavior, battery and thermal drift.
- Pick the best measured trade-off, not the largest model.

### Ticket D — phone action proof
- Use official Android APIs where possible.
- Add one user-enabled AccessibilityService fallback.
- Begin with read-only screen inspection and app launch.
- Add tap/type/scroll only after permission and action receipts are in place.
- Verify each result through the actual UI state.
- Add cancellation and process-restart recovery.

### Ticket E — real learning proof
- Capture one explicit user correction and one independently verified action outcome.
- Train a small candidate adapter/predictor offline or in an idle window.
- Save a candidate checkpoint and manifest.
- Compare frozen vs updated on held-out examples and old-task retention.
- Reload the candidate in a fresh process and repeat the test.
- Keep production weights unchanged until acceptance.

---

## 15. Open research questions that must be tested, not guessed

1. Does a compact recurrent state retain useful long-range information better than a simple cache/retrieval baseline on the target tasks?
2. Which JEPA target/regularization combination avoids collapse while preserving rare causal details?
3. Does persistent predictor adaptation improve new-task performance without unacceptable forgetting?
4. Which knowledge belongs in episodic memory, semantic memory, procedural memory, adapters or core weights?
5. How much of the final model can be one integrated model, and where do separate encoders/decoders remain more efficient?
6. Does GLM/Dory-style recurrence improve a small model enough to justify the added compute?
7. Can Qwen4-style recurrent + sparse-attention patterns be reproduced at small scale?
8. Does model growth followed by distillation and pruning beat selecting one model in advance?
9. Which UI automation framework is most maintainable and license-compatible for the actual Android app?
10. Can Android background work provide enough continuity without an always-on service? What tasks must wait for user interaction?
11. What learning signals are trustworthy when app state is only partially observable?
12. How should the model represent uncertainty about user intent, app state, memory provenance and action success?
13. Can the system learn to forget without merely hiding data from retrieval?
14. Which self-modifications improve performance across multiple task families rather than overfitting one benchmark?
15. Which functions should remain in the external runtime for integrity and which can safely become learned internal behavior?

---

## 16. Research sources and technical references

### Model families and architecture
- Olmicro: https://allenai.org/blog/olmicro
- Qwen4: https://huggingface.co/blog/qwen4
- Qwen4 model card: https://huggingface.co/Qwen/Qwen4-35B-A3B
- Nanbeige4.1-3B: https://huggingface.co/Nanbeige/Nanbeige4.1-3B
- GLM Loop Transformer: https://z.ai/blog/glm-5.4
- Dory1.0-4B: https://huggingface.co/nvidia/NVIDIA-Nemotron-Labs-Dory1.0-4B-GGUF
- Titans: https://proceedings.neurips.cc/paper_files/paper/2025/hash/a4ca07aa108036f80cbb5b82285fd4b1-Abstract-Conference.html
- Nested Learning: https://research.google/blog/introducing-nested-learning-a-new-ml-paradigm-for-continual-learning/
- Google Sleep framework: https://research.google/blog/the-sleep-framework-a-new-way-for-llms-to-retain-knowledge-in-continual-learning/
- Language Models Need Sleep: https://arxiv.org/abs/2605.26099
- MiniMax MFlashKV: https://www.minimax.io/blog/mflashkv-open

### Predictive learning and continual adaptation
- JEPA-TTT: https://jepa-ttt.github.io/
- JEPA-TTT paper: https://arxiv.org/abs/2610.00722
- LeJEPA: https://arxiv.org/abs/2511.08544
- LLM continual learning survey: https://doi.org/10.1145/3735633
- On-device SDFT prototype: https://lin826.github.io/SLM-Online-SDFT/

### Android and mobile agents
- Android background work: https://developer.android.com/develop/background-work/background-tasks/persistent
- WorkManager constraints: https://developer.android.com/develop/background-work/background-tasks/persistent/getting-started/define-work
- Foreground service restrictions: https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start
- Android 13 behavior changes: https://developer.android.com/about/versions/13/behavior-changes-all
- AccessibilityService: https://developer.android.com/reference/android/accessibilityservice/AccessibilityService
- AndroidWorld benchmark: https://github.com/google-research/android_world
- AndroidWorld paper: https://proceedings.iclr.cc/paper_files/paper/2025/hash/01a83bc2f2732a58e6aa731e659e7101-Abstract-Conference.html
- MobileWorld: https://arxiv.org/abs/2512.19432
- PalmClaw: https://github.com/ModalityDance/PalmClaw
- OpenPhoneUse: https://github.com/joungminsung/OpenPhoneUse
- BoxAgent: https://github.com/boxshell-org/BoxAgent
- Mobilerun: https://github.com/droidrun/mobilerun

### Runtime and deployment
- llama.cpp: https://github.com/ggml-org/llama.cpp
- ExecuTorch Android: https://docs.pytorch.org/executorch/stable/using-executorch-android.html
- sherpa-onnx: https://github.com/k2-fsa/sherpa-onnx
- Android Keystore: https://developer.android.com/privacy-and-security/keystore
- Android key attestation: https://developer.android.com/privacy-and-security/security-key-attestation

---

## 17. Final definition of success

The project is succeeding when the phone has a locally running system that:

- remains useful across sessions and process restarts;
- can inspect and operate supported apps with verified outcomes;
- performs legitimate deferred/background work within Android's rules;
- learns from real corrections and observed outcomes;
- retains useful knowledge without uncontrolled forgetting;
- can intentionally forget user-selected information and accurately explain any unlearning limitation;
- predicts relevant future states and improves decisions from that prediction;
- adapts its compute and model residency to actual hardware conditions;
- can integrate and evaluate new models;
- can transfer capabilities, consolidate, prune and roll back without losing important abilities;
- is transparent about permissions, uncertainty, failures and what it has actually learned;
- demonstrates transfer to held-out tasks and domains rather than relying on benchmark slogans.

This is a long research program. The first deliverable is not “AGI”; it is a real, visible, local smartphone agent with a trustworthy action loop. The first learning milestone is not “it remembers the chat”; it is a reproducible parameter or state update that improves a held-out task, survives restart and does not destroy old capabilities. The long-term milestone is broad, transferable, continually improving competence under owner-controlled boundaries.

**RS1 should grow toward the ambition without lying about how far it has already travelled.**
