# RS1 — Integrated Cognitive System: Internal Structure, Connections and Dynamics

**Research cut:** 2026-12-12  
**Status:** [ENTWURF] integrated architecture description; [BOOT] only where explicitly marked; [RESEARCH]/[OPEN] where mechanisms require evidence; [NICHT IMPLEMENTIERT] unless code and runtime evidence say otherwise.  
**Primary direction:** RS1. V13, V14 and M1 remain historical sources and second opinions.  
**Primary device target:** Redmi Android 13 ARM64; device figures are historical and must be remeasured.  
**Purpose:** describe not merely which components may exist, but how information, state, learning signals, control, memory and actions connect into one evolving cognitive system.

> This document describes the intended internal organization and its connections. It is not a claim that the complete system exists, that the model is conscious, or that every proposed mechanism is already selected. It is deliberately explicit about what is a project decision, what is a provisional design, and what must be experimentally resolved.

---

## 0. What this document is — and is not

This is the model/system architecture companion to:
- `research/RS1_CANONICAL.md` — short direction and binding conceptual order;
- `research/RS1_LOCAL_COGNITIVE_AGENT_MASTERPLAN_20261212.md` — research/build phases and delivery sequence;
- `research/RS1_AGENT_DEVELOPMENT_OPERATING_SYSTEM_20261212.md` — how development agents coordinate, preserve context, review and implement.

Those documents answer different questions.

| Document | Answers |
|---|---|
| Canonical direction | What RS1 is trying to become and which principles take priority |
| Local cognitive-agent masterplan | Which research and implementation milestones should be built and measured |
| Agent development operating system | How humans and coding/research agents should develop RS1 reliably |
| **This document** | **How the cognitive system is intended to be internally connected and how information/state/learning/control flow through it** |

The development brain (EGM, Digital Brain/context engineering, task packets, agent roles, project memory) is not part of the product model's cognition. It helps developers understand and change the product. Do not implement EGM or the project-development memory as an artificial cognitive subsystem inside RS1.

Likewise, the Android harness is initially an external body/runtime. It is not the model's mind. It supplies sensors, actuators, persistence, scheduling, resource observation and permission enforcement. Some functions may later be internalized or jointly learned, but that is an experiment, not an assumption.

## 1. System-level objective

RS1 should develop into one integrated, persistent, adaptive cognitive model that can:
- build and update useful internal representations of its environment, tasks, user-authorized context, app/device state and its own prior processing;
- maintain continuity across observations, decisions, actions, interruptions and restarts;
- predict how relevant parts of the world and task state will change;
- use prediction errors, corrections and verified outcomes to improve its parameters and processing;
- allocate computation dynamically rather than always executing every possible pathway;
- preserve knowledge at different timescales without treating every memory as equally permanent;
- retrieve, combine and revise information rather than merely append chat history;
- plan and execute multi-step actions, observe their consequences and correct course;
- distinguish observed facts, inferred state, hypotheses, uncertain predictions and imagined counterfactuals;
- adapt to available hardware without confusing storage capacity with working memory;
- remain understandable, testable, reversible and under owner-controlled permissions.

The long-term design target is integrated cognition with learned internal differentiation. It is not a permanent federation of conversational bots taking turns. Multiple models, external encoders, evaluators or specialist tools may be used temporarily where they provide measurable value; they should remain candidates for consolidation, not become permanent modules by inertia.

**Important nuance:** “one integrated model” does not require every function to be implemented by one monolithic tensor or one neural-network file. It means the cognitive work should ultimately be coordinated by shared learned representations, state and objectives rather than disconnected chat agents passing prose messages. Modality-specific front ends, memory stores, decoders and protected runtime services can coexist with an integrated cognitive core.

## 2. Design commitments and status vocabulary

### 2.1 Core conceptual order

The order below is intentional. Do not reverse it by starting with routing tricks or device optimization and then claiming that a learning system has emerged.

1. **JEPA / predictive learning = learning principle.** Trainable parameters learn by predicting latent/state targets and reducing meaningful prediction error. JEPA is not a separate frozen teacher chatbot.
2. **Recurrence = processing form.** The system repeatedly updates internal state using shared learned computation. Recurrence is not itself proof of learning.
3. **Adaptive sparse pathways = selective execution.** The system learns which pathways, blocks, experts or memories to activate. No fixed expert count is assumed.
4. **Representations = learned internal organization.** Broad/global and precise/local processing may differentiate inside the integrated model. They are not two independent conversational models by default.
5. **Resources = execution conditions.** RAM, CPU, flash bandwidth, battery and thermals determine how the model is scheduled and resident; they must not prematurely define the model's cognitive ambition.

### 2.2 Status labels

- [LOCKED]: explicit project decision; change only with recorded reason and owner intent.
- [BOOT]: starting implementation/research contract; still requires evidence.
- [RESEARCH]: active candidate to test.
- [OPEN]: unresolved design question.
- [ENTWURF]: proposed organization or connection, not yet validated.
- [NICHT IMPLEMENTIERT]: no evidence of a working implementation.

Evidence labels:
- [gemessen] measured in a specified environment;
- [gerechnet] derived mathematically from known values;
- [geschätzt] estimate;
- [Entscheidung] chosen direction;
- [Default] reversible working assumption.

### 2.3 What is actually locked

[LOCKED / project direction]
- RS1 is the active research/build direction; V13/V14 are preserved as historical sources.
- JEPA is a learning principle, not a separate frozen teacher/chatbot.
- Recurrence is a processing form to investigate.
- The intended long-term direction is an integrated model with internal differentiation, not a permanent chatbot federation.
- No fixed expert count or fixed recurrence depth should be assumed without evidence.
- Runtime permissions and system integrity must not be granted by model-generated text or self-assessment.
- The Redmi Android 13 ARM64 device is the primary device target; historical measurements must be rechecked.
- Implementation claims require CODE + REAL DATA/STATE PATH + PERSISTENCE + TEST + TELEMETRY + ABLATION.

[BOOT]
- Establish and measure a recurrent state/trajectory substrate before claiming JEPA learning.
- Preserve baselines and compare against reset/non-recurrent controls.
- Add predictive learning only after the state substrate is measurable and useful.
- Separate state persistence, parameter persistence, adaptation, retention and forgetting in measurement.

[RESEARCH / OPEN]
- Exact encoder/predictor/target arrangement.
- Shared-weight recurrence vs. other recurrent mechanisms.
- Whether and how separate timescale pathways emerge.
- Whether sparse experts, blocks, channels or other units are the right unit of specialization.
- How episodic, semantic, procedural and parameter memory divide responsibilities.
- How much harness functionality can be internalized.
- Exact sleep/replay/consolidation algorithm.
- How broad and precise representations emerge and interact.
- How model growth, merging, distillation and pruning should work.

## 3. The whole system: one connected loop

At the highest level, RS1 is a continuous closed-loop system:

```text
WORLD / USER / DEVICE / APPS
          |
          v
   SENSING + EVENT CAPTURE
          |
          v
  NORMALIZE / SEGMENT / ALIGN
          |
          v
  ENCODE OBSERVATIONS INTO LATENTS
          |
          +-------------------------------+
          |                               |
          v                               v
  RETRIEVE RELEVANT MEMORY          CURRENT TASK / GOAL
          |                               |
          +---------------+---------------+
                          v
                RECURRENT STATE UPDATE
                          |
             +------------+-------------+
             |            |             |
             v            v             v
       PREDICT NEXT   SELECT PATHS   ESTIMATE UNCERTAINTY
       STATE/EVENTS   / COMPUTE      / CONFLICT
             |            |             |
             +------------+-------------+
                          v
                INTEGRATED COGNITIVE STATE
                          |
             +------------+-------------+
             |            |             |
             v            v             v
          REASON /     PLAN /         ASK / EXPLAIN /
          INTERPRET    CHOOSE         REPORT LIMITS
             |
             v
       ACTION PROPOSAL
             |
             v
   EXTERNAL PERMISSION / RISK GATE
             |
       allowed? / confirmation?
             |
             v
       TOOL / PHONE / APP ACTION
             |
             v
       OBSERVE ACTUAL OUTCOME
             |
       VERIFY / COMPARE / ATTRIBUTE
             |
       +-----+----------------------+
       |                            |
       v                            v
 UPDATE WORKING STATE        STORE EXPERIENCE + PROVENANCE
       |                            |
       +--------------+-------------+
                      v
             LEARNING / REPLAY QUEUE
                      |
          wake-time or sleep-time update
                      |
          candidate weights / memory edits
                      |
          eval / retention / rollback gate
                      |
          accepted version becomes active
                      |
                      +----> future perception and prediction
```

This is not a strict one-way pipeline. There are feedback paths:
- memory retrieval changes what is attended to and how new observations are interpreted;
- predictions influence what the system observes next and which details it seeks;
- action outcomes alter the current state immediately and may later train persistent parameters;
- uncertainty can trigger more sensing, a clarification question, a safer action or a stop;
- resource conditions change the amount and location of computation, not the truth of the represented world;
- sleep/replay revisits stored experiences and can revise representations, but must preserve provenance and prevent imagined content from silently becoming fact.

The central invariant is that every cognitive operation must connect to a real information path and a meaningful state transition. A module that only emits prose for another module is not automatically a cognitive connection.

## 4. Three interacting planes

The architecture is easier to understand as three tightly coupled planes, not three independent brains.

### 4.1 Cognitive plane — model-internal learned computation

[ENTWURF] Includes:
- multimodal input projections and shared latent space;
- recurrent working state;
- learned predictive dynamics;
- adaptive internal pathways;
- representation formation and transformation;
- uncertainty and conflict signals;
- planning/action-conditioned prediction;
- language and other output decoders;
- learned self/task/environment representations.

This plane should become increasingly integrated and trainable.

### 4.2 Memory and learning plane — state and parameter change across time

[ENTWURF] Includes:
- short-lived activations and working state;
- episodic event records;
- semantic knowledge and relations;
- procedural/action knowledge;
- external retrieval indices;
- replay and consolidation queues;
- persistent adapter/predictor/core parameter candidates;
- forgetting, decay, protection and unlearning workflows;
- versioning, evaluation and rollback.

This plane connects experience now to model changes later. It is not merely a vector database, and it is not merely fine-tuning the entire model after every turn.

### 4.3 Body/runtime plane — external execution and integrity

[BOOT / ENTWURF] Includes:
- Android app lifecycle and background scheduler;
- sensors and permission-aware data adapters;
- tool adapters and action execution;
- durable task/event queues;
- model loading and inference runtime;
- resource, battery and thermal monitoring;
- storage and checkpoint management;
- safety/permission enforcement;
- audit logs, cancellation and rollback.

Initially this plane is external because Android APIs, persistence, permissions and process lifecycle must remain reliable even if the model is wrong, confused or being updated. Later internalization may reduce orchestration overhead, but the independent integrity boundary stays external.

## 5. Information types and contracts

Every connection between components should carry typed information rather than an unstructured blob wherever practical.

### 5.1 Core information objects

| Object | Meaning | Required lineage |
|---|---|---|
| Observation | Something sensed or received | source, time, modality, permission context |
| Event | A normalized occurrence or state change | event ID, source event IDs, time interval |
| Latent | Learned numeric representation | encoder/checkpoint version, modality/source |
| Working state | Current recurrent summary | state version, parent state, update cause |
| Prediction | Expected future latent/event/state | conditioning state, horizon, uncertainty |
| Hypothesis | Possible explanation or counterfactual | evidence links, confidence, explicitly non-factual status |
| Memory record | Persisted experience/knowledge | provenance, validity interval, sensitivity/retention |
| Goal | Desired outcome | origin, priority, expiry, owner constraints |
| Plan | Candidate sequence/policy | preconditions, expected effects, risk |
| Action proposal | Typed requested operation | arguments, target, justification, expected result |
| Action receipt | What runtime actually executed | permission decision, actual result, timestamp |
| Outcome | Observed consequence | verification method, causal/temporal link |
| Learning sample | Experience admitted to learning | source IDs, labels, filters, split membership |
| Parameter candidate | Proposed model update | base version, delta, training manifest, eval |
| Active model version | Accepted deployable model | immutable hash, parent, capabilities, rollback target |

### 5.2 Provenance is not optional

An observation, a model inference, a memory summary and a dream-generated hypothesis must never become indistinguishable just because they share similar text or embeddings.

At minimum preserve:
- origin (user, app, device sensor, tool result, model inference, imported file, external source);
- event time and ingestion time;
- source identity and exact source reference where available;
- whether content was directly observed, derived, inferred or imagined;
- confidence/uncertainty and known conflicts;
- permission/consent scope;
- validity interval and supersession relation;
- retention and deletion policy;
- encoder/model version used to transform it.

### 5.3 Time is multi-scale

The system needs separate notions of:
- event time: when something happened;
- processing time: when RS1 received/processed it;
- task time: where it falls in the current task;
- memory validity: when a fact is believed to apply;
- learning time: when it influenced parameters;
- checkpoint time: which model version contains the update.

Do not overwrite a time-sensitive fact without preserving that it changed. Use temporal validity and supersession, not only “latest text wins”.

## 6. Perception and input path

### 6.1 A0–A5 historical sensory decomposition

The following names preserve earlier project thinking. They are a useful decomposition of the input path, not proof that six independent neural modules must exist.

- **A0 — raw transducer [ENTWURF]:** receives modality-specific raw signals: text, screen/UI, image, audio, video frames, notifications, app/device state, files and tool observations. Runtime adapters enforce permissions before data enters the model.
- **A1 — segmentation / tiling / framing / spans [ENTWURF]:** turns raw streams into meaningful units: tokens, patches, crops, audio chunks, temporal frames, UI elements, event spans and boundaries. Preserve timestamps and alignment.
- **A2 — optional teacher/reference [RESEARCH]:** an external or slow target/reference mechanism may help representation learning or evaluation. It is not ground truth and must not become a mandatory frozen teacher chatbot. A2 may be absent.
- **A3 — student/projector [ENTWURF]:** trainable encoders/projectors map modality-specific inputs into a compatible latent representation. It may include modality-specific front ends with shared downstream state.
- **A4 — salience/selection [ENTWURF]:** estimates relevance, novelty, task importance, uncertainty and expected information gain. It should guide attention and resource use, not permanently discard information before retention policy is applied.
- **A5 — source/clock/event [ENTWURF]:** attaches source identity, event boundaries, timestamps, ordering, synchronization and provenance. It allows multimodal events to be aligned and later replayed.

The A-labels describe responsibilities and data flow. They do not require a rigid six-stage serial network. Some functions may be merged, learned jointly or implemented partly in runtime code.

### 6.2 Perception must be predictive and task-sensitive

The model should not encode every incoming byte with equal cost. Current goals, recurrent state and prediction uncertainty should influence:
- which regions/frames/audio spans receive high-resolution processing;
- whether more context is needed;
- whether a low-cost pass is sufficient;
- whether an event should be persisted;
- whether an observation contradicts an existing expectation.

But salience is not identical to truth or importance forever. A rare detail can become causally important later. Preserve a recoverable raw/low-cost trace according to privacy and storage policy when high-resolution processing is skipped.

### 6.3 Multimodal integration

Use modality-specific encoders where necessary, but map their outputs into shared event/state structures. Cross-modal learning should connect aligned observations of the same event:
- audio with video frames;
- screen pixels with accessibility/UI tree;
- user command with resulting app/device state;
- action with subsequent visual or textual outcome.

Do not assume that sharing vector dimensions automatically creates shared meaning. Test cross-modal alignment, retrieval, prediction and downstream transfer with shuffled/mismatched negative controls.

## 7. The recurrent cognitive core

### 7.1 What recurrence means here

The core receives current latent observations, relevant retrieved memories, active goals and prior internal state. It iteratively updates a working state using shared or partially shared learned computation.

A generic formulation:

[
h_{t,k+1} = F_	heta(h_{t,k}, z_t, m_t, g_t, a_{t-1}, c_t)
]

where:
- (h_{t,k}): working state at observation time (t), recurrent iteration (k);
- (z_t): current encoded observation/event;
- (m_t): retrieved memory features;
- (g_t): active goal/task context;
- (a_{t-1}): prior action or action context;
- (c_t): resource/compute context where useful;
- (F_	heta): learned state-update computation.

This is a conceptual interface, not a locked mathematical implementation. The state may be token-based, vector-based, structured, multi-slot or hybrid. The key is that repeated computation refines a shared evolving state rather than handing the conversation to another chatbot.

### 7.2 State update versus parameter learning

These must be measured separately.

**State update:** changes (h) for the current episode/stream. It may persist in a state store across turns or process restarts, but it does not necessarily change model weights.

**Parameter learning:** changes (	heta), adapters, predictors, routing parameters or other versioned trainable state. It must be measurable, persisted, reloadable and evaluated.

A system that remembers a chat in a database has not thereby learned its weights. A system that changes hidden state during inference has not thereby demonstrated persistent learning.

### 7.3 Adaptive recurrence and stopping

[RESEARCH] The system may learn when additional recurrent computation is useful. Candidate signals:
- prediction residual and uncertainty;
- stability/change in the internal state;
- unresolved conflicts;
- task difficulty and expected value of another iteration;
- resource and latency budget;
- whether a new iteration changes the proposed action or confidence meaningfully.

Do not assume more iterations always improve cognition. Compare recurrence depths, shared-weight vs reset controls, adaptive vs fixed iteration, and report overthinking, drift, latency and energy. Keep a hard external compute/time budget even if the model learns an internal stopping policy.

### 7.4 Persistent state across time

Working state may survive a turn, app switch or process restart through explicit checkpoints. State persistence must define:
- which state is retained;
- how state is versioned and invalidated when the model changes;
- how stale context is detected;
- how user-selected reset/forget requests affect it;
- how state is reconstructed if only episodic memory survives.

Persistent state is not automatically correct memory. It can drift, accumulate stale assumptions or preserve errors. Validate it against retrieval/reset baselines.

## 8. Predictive learning: JEPA inside the system

### 8.1 JEPA is the learning principle, not a separate agent

The predictive learner belongs inside the integrated model's training/update system. It learns representations by predicting latent targets of future observations, states or outcomes from context. It is not a frozen teacher that chats with the student, and it is not a separate “world model chatbot”.

### 8.2 Conceptual data path

```text
context observations / prior state / optional action
                     |
                     v
             context encoder
                     |
                     v
               predictor
                     |
                     v
       predicted future latent/state
                     |
          compare with target latent
                     ^
                     |
             target encoder
                     |
             future observation
```

Candidate parameter groups:
- online/context encoder;
- predictor;
- target encoder or another justified target mechanism;
- optional shared backbone;
- collapse/variance regularizers;
- action/state conditioning.

Whether these are separate parameter sets, shared modules, EMA targets or another arrangement remains [RESEARCH]. A target encoder is a training construct, not an independent conversational identity.

### 8.3 What should be predicted

Potential target families:
- next latent observation;
- future recurrent state;
- next event or state transition;
- action-conditioned outcome;
- intermediate trajectory states;
- delayed consequences;
- masked/held-out parts of an event sequence.

Do not optimize only for easy next-token-like prediction if it loses the causal details needed for later tasks. Include rare but task-critical features and long-horizon targets.

### 8.4 Prediction and action are connected

A useful cognitive model should estimate not only “what comes next if nothing changes?” but also “what is likely to happen if I perform action (a)?”

[
hat{s}_{t+1}^{(a)} = P_	heta(h_t, a)
]

The predicted result is compared with the observed result after the action. The difference can inform:
- the current working state;
- confidence in the environment/app model;
- action-selection policy;
- later training samples.

The system must distinguish model prediction from actual outcome. A planned action is not an executed action; an executed action is not a verified success.

### 8.5 Anti-collapse and representation checks

Track:
- prediction loss and calibrated uncertainty;
- latent variance and effective rank;
- feature covariance/representation diversity;
- linear-probe and downstream utility;
- rare-event preservation;
- sensitivity to causally relevant changes;
- shuffled-target, zero-target, random-target, no-history and reset controls;
- source/checkpoint provenance and split leakage.

A low loss alone is not evidence of useful world modeling.

## 9. Internal differentiation: pathways, not a fixed committee of bots

### 9.1 Adaptive sparse pathways

[RESEARCH] The integrated model may learn internal pathways with different activation patterns, compute costs, receptive fields, timescales or representational functions.

Candidate units include:
- blocks/layers;
- experts;
- channels or neuron groups;
- recurrent subpaths;
- memory read heads;
- modality-specific subpaths;
- learned combinations/co-activation groups.

Do not select a fixed expert count because a popular architecture uses one. Start with the smallest testable model and measure whether specialization actually emerges.

### 9.2 Routing is part of cognition and execution

A routing/selection mechanism may use:
- current latent state;
- active goal and task;
- uncertainty and novelty;
- recent pathway activity;
- memory relevance;
- resource availability.

It selects a subset of internal computation. It should support:
- stable reuse when a path remains useful;
- switching when the task changes;
- co-activation when a problem spans multiple learned skills;
- exploration when existing paths fail;
- pruning/merging when specialization is redundant.

A sticky/hysteretic router, minimum residency or reuse-aware cache is a candidate for reducing thrashing, not a permanent restriction on route changes. Compare with unconstrained routing.

### 9.3 No hard-coded cognitive roles

Do not force permanent roles such as “planner model”, “memory model”, “language model”, “critic model” if those are merely multiple chatbots passing text. Functional differentiation may emerge in weights and pathways while sharing state and learning objectives.

Explicit software services can still exist for external reliability (database, scheduler, permission gate, tool adapter). Those are not evidence of multiple minds.

### 9.4 Legacy B1/B2/B3 labels

Earlier discussions used:
- B1_DETAIL: precise/local processing (numbers, code, errors, exact details);
- B2_GIST: broad/global context and larger-scale representation;
- B3_Callosum: latent bridge between representational pathways.

Preserve the insight, but do not treat the labels as proof of three fixed models or a locked topology.

Current interpretation:
- DETAIL and GIST are candidate representational biases/dimensions or pathways inside the integrated model.
- If differentiated capacity is measured, broad/global GIST may need greater representational capacity than precise/local DETAIL; this is not a universal size rule.
- A learned bridge should transmit useful latent information between pathways without forcing all cognition through a single bottleneck.
- Earlier B3 was explicitly OFF in one historical configuration; do not silently treat it as implemented or enabled in RS1.
- Test shared latent space, cross-attention, learned adapters, sparse bridges and no-bridge controls.

The intended connection is mutual access and coordinated learning, not two separate chat streams with a “callosum” that merely forwards messages.

## 10. Memory: multiple timescales, one learning system

Memory is not one database and not one embedding index. Different information has different retention, update and retrieval requirements.

### 10.1 Working memory / active state

- Current recurrent state, task context, recent observations, active hypotheses and action status.
- Very fast access; limited capacity.
- Updated continuously by perception, recurrence and action outcomes.
- Can be checkpointed for continuity.
- Must be invalidated or reconciled when stale.

### 10.2 Episodic memory

- Records specific experiences: what was observed, what was asked, what action was taken, what happened and how it was verified.
- Retains time, source, context and outcome.
- Feeds retrieval, replay, temporal reasoning and learning.
- Does not automatically generalize an episode into a universal fact.

### 10.3 Semantic memory

- More stable knowledge, entities, relations, rules and generalized patterns.
- Derived from multiple episodes, trusted sources or explicit user statements.
- Must retain provenance, confidence, validity and conflicts.
- Can be revised when new evidence contradicts it.

### 10.4 Procedural memory

- How to perform tasks: action sequences, app workflows, tool use, learned policies, recovery patterns and skill representations.
- Must be grounded in verified action outcomes, not merely generated plans.
- Should generalize across similar situations while checking preconditions and app/version changes.

### 10.5 Parametric memory

- Information encoded in model weights, adapters, predictors, routing parameters or other trainable state.
- Changes slowly and requires evaluation/versioning.
- Cannot be inspected as a complete human-readable fact database.
- Must not be the only store for user-critical facts or deletion-sensitive records.

### 10.6 External/indexed memory

- Persistent files, structured records, vector indices, search indices, checkpoints and event logs.
- Supports high-capacity retrieval and provenance.
- The model learns how to query and interpret it; the database itself is not the model's learned cognition.

### 10.7 Connections between memory types

```text
new observation
   |----> working state (immediate)
   |----> episodic trace (if retention policy permits)
                |
                +--> replay / consolidation
                         |--> semantic candidate
                         |--> procedural candidate
                         |--> parametric learning sample
                                  |
                         evaluation / conflict / retention
                                  |
                         accepted memory or model version
```

Retrieval flows back into the working state. Semantic knowledge can guide prediction; procedural memory can suggest action candidates; episodic memory can provide counterexamples and temporal context. Parametric memory influences all inference but must not erase source provenance from external records.

### 10.8 Memory retrieval is selective and iterative

A retrieval request should be conditioned on current task, state, uncertainty and time. Retrieval should return:
- candidate records;
- source/provenance;
- validity;
- confidence and conflict indicators;
- relevance reason;
- sensitivity/permission status.

The recurrent core can ask for additional retrieval when evidence is missing. Retrieval should not silently rewrite the current state as fact.

## 11. Forgetting, reconsolidation and sleep

### 11.1 Forgetting is a real operation

The system needs several distinct operations:
- stop retrieving a record;
- mark a record stale or superseded;
- decay low-value traces;
- remove or redact stored data;
- revise semantic beliefs;
- reduce/undo a learned parameter association;
- retrain or roll back a model candidate;
- reset a working state.

These operations are not equivalent. Hiding a record from retrieval is not proof that its influence has been removed from model weights.

### 11.2 Reconsolidation

When an old memory is retrieved, the system may compare it with new evidence and update its interpretation. Preserve:
- original source record;
- new evidence;
- old belief/version;
- revised belief/version;
- reason for change;
- whether the change is confirmed or provisional.

Do not destructively rewrite history to make the current belief look as if it had always been known.

### 11.3 Sleep / offline consolidation

[RESEARCH] Sleep is an interruptible background process that may:
1. select experiences for replay;
2. prioritize recent, rare, corrective, failed and protected-old experiences;
3. form explicit counterfactual/dream hypotheses;
4. test candidate generalizations against evidence;
5. train a predictor/adapter or revise memory structures;
6. evaluate held-out performance and forgetting;
7. accept, reject or roll back the candidate;
8. produce a concise report of what changed and why.

Dreams/counterfactuals are hypotheses, never automatically facts or user history. Sleep must yield to foreground work, battery/thermal limits, Android restrictions and owner settings.

### 11.4 Replay must prevent self-confirmation loops

- Keep original evidence separate from generated replay variants.
- Track replay lineage and sample weights.
- Avoid repeatedly training on the model's own unverified outputs.
- Preserve rare but important events.
- Include old-task retention probes and no-replay controls.
- Compare sleep/replay against matched awake/no-sleep baselines.
- Measure whether it improves real held-out behavior, not just replay loss.

## 12. Goals, planning, action and outcome learning

### 12.1 Goal representation

Goals may come from:
- explicit user requests;
- ongoing user-authorized routines;
- task dependencies;
- system maintenance needs;
- model-generated subgoals that remain subordinate to user intent and runtime limits.

Each goal needs origin, scope, priority, deadline/expiry, preconditions, cancellation and authority level. A generated subgoal cannot expand permissions.

### 12.2 Planning is coupled to prediction

Planning should use the learned transition model to compare action sequences:
- current state and goal;
- candidate actions;
- predicted intermediate states;
- resource/time cost;
- uncertainty and failure modes;
- reversible alternatives;
- expected outcome and verification signal.

The planner may be implemented partly in the language model, learned policy, search procedure or external runtime. The architecture should permit experiments without assuming that a textual chain-of-thought is the actual internal cognitive state.

### 12.3 Action loop

```text
goal + current state
       |
       v
generate candidate action(s)
       |
       v
predict action-conditioned outcomes
       |
       v
compare options / uncertainty / cost
       |
       v
typed action proposal
       |
       v
external permission + risk enforcement
       |
       v
execute or request confirmation
       |
       v
observe real app/device state
       |
       v
verify expected postcondition
       |
       v
success / partial / failure / unknown
       |
       +--> update working state
       +--> episodic memory with receipt
       +--> candidate learning sample
```

### 12.4 Action receipts are the bridge to reality

A tool/action adapter must return a structured receipt with:
- requested action and normalized arguments;
- actual operation attempted;
- permission/confirmation result;
- execution time and environment;
- observed before/after state;
- verification method;
- success, partial success, failure or unknown;
- error and recovery information.

The model must not mark an action successful merely because it generated a plausible completion sentence.

### 12.5 Safety as an external integrity boundary

The model may reason broadly and search for harmless ways to satisfy requests. The runtime independently enforces:
- least-privilege access;
- owner-granted permissions;
- action allowlists and scopes;
- confirmation for meaningful external consequences;
- cancellation and stop controls;
- protected secrets and private data;
- sandboxing and rollback for self-modification;
- no self-granted permissions or self-deployment.

Safety is not a second chatbot that debates the primary model. It is a narrow, inspectable enforcement boundary with structured reasons. The model should receive a precise denial/constraint result and find an allowed alternative where possible. If impossible, it should say exactly what cannot be done and why.

## 13. Self-model and system awareness

[RESEARCH] RS1 may develop internal representations of:
- its current model/checkpoint version and known capability profile;
- active task and pending subgoals;
- uncertainty and known failure patterns;
- available tools and their actual permission scopes;
- resource state and compute budget;
- recent action outcomes;
- memory confidence and provenance;
- which learning updates are pending, accepted or rejected.

This self-model must be grounded in runtime telemetry and explicit state, not free-form self-description. The model can estimate its limitations, but runtime capability manifests and permission checks are authoritative.

Candidate functions:
- predict whether a task is within current capability;
- decide when to retrieve, ask, test or delegate to a temporary tool;
- estimate whether another recurrent pass is worth its cost;
- detect its own prediction/action mismatch;
- propose a model or routing improvement;
- compare expected and measured improvement after an update.

The self-model may guide computation, but cannot grant authority or certify its own safety.

## 14. Internal learning and credit assignment

### 14.1 Learning signal sources

Potential signals include:
- latent prediction error;
- future-state prediction error;
- action outcome and postcondition verification;
- explicit user correction;
- task success/failure and delayed outcome;
- preference feedback where explicitly authorized;
- consistency across independent observations;
- replay-based retention signal.

Each signal has different reliability. User correction, external source evidence and app-state verification should not be treated as interchangeable labels.

### 14.2 Credit assignment path

An experience should retain a trace of:
- which observations and memories informed the state;
- which recurrent pathways were active;
- which predictions were made;
- which action was proposed and executed;
- which outcome was observed;
- which parameters/pathways contributed;
- what later evidence confirmed or contradicted the result.

Credit assignment may use eligibility traces, replay, gradient updates, adapters, predictive objectives or other methods. These are [RESEARCH], not predetermined. The first learner should be small, isolated and reversible.

### 14.3 Multiple learning timescales

Candidate timescales:
- fast: working state and short-lived adaptation within an episode;
- intermediate: episodic/procedural updates and small predictor/adapter learning;
- slow: consolidated semantic representations and core-weight changes;
- very slow: architecture/pathway growth, merge, distillation and pruning.

This is a functional distinction, not a mandate for four separate models. Nested-learning and multi-timescale approaches are inspirations to test, not architecture names to hard-code.

### 14.4 Plasticity must be bounded by evidence, not fear

The model should be able to learn from real experience, but updates should be staged:
1. record experience with provenance;
2. decide whether it is eligible for learning;
3. create an isolated candidate update;
4. compare frozen/reset/persistent conditions;
5. test held-out transfer and old-task retention;
6. reload in a fresh process;
7. promote only if acceptance criteria pass;
8. retain rollback and audit history.

Do not keep the model permanently frozen merely because online learning is difficult. Equally, do not call an in-memory weight mutation “continual learning” without persistence and evaluation.

## 15. Growth, merging, specialization and pruning

[RESEARCH] The architecture should permit capacity to change over time:
- create candidate pathway/adapter/expert when repeated evidence shows a missing capability;
- specialize a pathway when a stable pattern of tasks benefits from it;
- merge redundant pathways when representations and behavior overlap;
- distill useful behavior into a smaller/shared core;
- prune only after disabling a candidate shows no material regression;
- roll back if the consolidated model loses capability.

This does not imply an unlimited growing model. Growth must be constrained by measured utility, RAM/flash, compute, energy and maintainability.

Every candidate needs:
- capability hypothesis;
- evidence/task family;
- parent model version;
- expected resource cost;
- activation/routing policy;
- evaluation and ablation;
- rollback target.

Do not prune based only on low activation frequency; rare pathways may support rare but critical tasks. Evaluate conditional utility and coverage.

## 16. Resource fabric and physical execution

### 16.1 The model and its physical placement are different concerns

- CPU/accelerator performs computation.
- RAM holds active weights, recurrent state, KV/cache, buffers and runtime.
- Flash stores checkpoints, inactive shards, replay and durable traces.
- Bandwidth/latency determine whether cold data can be fetched in time.
- Battery/thermals constrain sustained execution.
- Android process lifecycle determines when background work can actually run.

SSD is not a substitute for working memory. mmap is not free memory. Large sparse parameter count does not mean low runtime cost if cold-weight access causes page faults and I/O stalls.

### 16.2 Hot / warm / cold placement

[RESEARCH]
- Hot: currently active weights, recurrent state, active caches and immediate task context.
- Warm: likely-to-be-used pathways, recent memory, current task retrieval and near-term checkpoints.
- Cold: inactive model shards, old checkpoints, replay corpus, archived traces.

The runtime may prefetch based on learned reuse patterns. It must measure whether prefetch saves latency/energy or merely wastes bandwidth and memory.

### 16.3 Resource-aware compute allocation

Inputs to scheduler:
- active task priority/deadline;
- current user interaction;
- available RAM and memory pressure;
- CPU load/thread count;
- flash I/O and page faults;
- battery and thermal state;
- background execution allowance;
- estimated benefit of additional recurrent passes or pathway activation.

Scheduler controls:
- model residency and eviction;
- recurrence budget;
- pathway prefetch;
- replay/sleep scheduling;
- modality resolution;
- concurrency and cancellation.

The scheduler should not distort model semantics by silently dropping required inputs. If a resource constraint forces degraded processing, record what was skipped and report uncertainty.

### 16.4 Primary device constraints

Target: Redmi Android 13 ARM64, historically 8 CPU cores and 6-GB-class memory, with earlier available-RAM observations around 1.8–2.4 GB. These are not current measurements. Every benchmark must record live memory, disk, thermal, battery, CPU and process state. Do not substitute a newer flagship as the target.

## 17. External harness and future internalization

### 17.1 Initial external responsibilities

The harness/runtime initially owns:
- Android lifecycle and background scheduling;
- permission acquisition and enforcement;
- input/output adapters;
- durable queues and persistence;
- model loading/versioning;
- tool invocation;
- action receipts and verification;
- resource monitoring;
- cancellation, stop and rollback;
- telemetry and audit.

These functions are external because they require deterministic behavior and platform authority.

### 17.2 Functions that may become learned/internal

Research whether the model can learn:
- when to retrieve memory;
- which memory to retrieve;
- pathway selection;
- recurrence depth;
- action selection and recovery;
- task scheduling preferences;
- resource/quality trade-offs;
- self-diagnosis and update proposals.

Even if the model learns these functions, the runtime remains authoritative for hard resource ceilings, permissions, data access and deployment.

### 17.3 Internalization test

For each function, compare:
- external fixed rule;
- external learned policy;
- model-internal learned policy;
- hybrid.

Measure task quality, latency, energy, reliability, interpretability, failure recovery and safety. Do not internalize merely to make the diagram look more brain-like.

## 18. Language, identity and output

Language is a major interface and reasoning medium, but should not be equated with the entire cognitive system.

The integrated state may be expressed through:
- text decoder;
- speech/TTS decoder;
- structured action proposal decoder;
- UI/visual output;
- latent-to-tool parameter heads.

A small language decoder or auxiliary model may be used if it improves efficiency, but it must not become a disconnected authority over the cognitive state. It should receive the relevant shared state and produce outputs that can be checked against it.

A companion-like identity, tone or name is a product layer. It should not be mistaken for evidence of consciousness or used to hard-code artificial cognitive roles.

## 19. What is not a component of the model

Explicit exclusions:
- EGM / Elephant-Goldfish roles: development review workflow, not model cognition.
- Digital Brain project vault: developer/project context system, not the model's semantic or episodic memory.
- GSD, Superpowers, Spec Kit, OpenSpec, BMAD and Ralph-style loops: development methodologies, not internal neural modules.
- GitHub PRs, agent task packets, coding agents and review artifacts: engineering coordination.
- Android permission manager and kill/stop controls: external integrity mechanisms, not learned preferences.
- A database/vector index by itself: storage/retrieval infrastructure, not a learned cognitive system.
- A language model that narrates a plan: not proof of recurrent state, JEPA learning or action verification.

These may support RS1, but should not be drawn inside the cognitive core.

## 20. Historical concepts and their current interpretation

This section prevents older labels from being misread as current architecture commitments.

| Historical term | Preserve the useful idea | Current status |
|---|---|---|
| A0–A5 | sensory transduction, segmentation, optional reference, projection, salience, source/time/event | [ENTWURF] responsibility decomposition |
| B1_DETAIL | precise local representation and exact detail access | [RESEARCH] internal representational bias/pathway |
| B2_GIST | broad/global representation and context | [RESEARCH] internal representational bias/pathway |
| B3_Callosum | learned latent communication between representational processes | [OPEN] bridge architecture/ablation; not assumed active |
| C2 Needle3 | fast control/execution-related path from earlier design | historical candidate; inspect old implementation before reuse |
| C3 small language | lightweight language/output capability | historical candidate; not assumed to be final independent brain |
| JEPA target/predictor/encoder | predictive latent learning | [BOOT]/[RESEARCH] exact parameter topology open |
| Jumper/stronger firing | activity/credit influence and adaptive pathway learning | [OPEN] translate into measurable mechanism before implementation |
| Permanent representation | persistent learned representational capacity | distinct from external memory and from GIST/DETAIL labels |
| Sleep/dream | replay, consolidation, counterfactual hypothesis generation | [RESEARCH] |
| Harness as body | sensors, actuators, lifecycle, persistence, permissions and resources | [BOOT] external runtime boundary |

Do not reintroduce GIST/DETAIL as two chatbots because an older diagram used two boxes. Do not assume C2/C3 are required because their labels exist. Inspect their historical code, identify what problem each solved, then test whether the function belongs inside RS1 or remains a temporary adapter.

## 21. End-to-end example: learning a phone workflow

This example illustrates how the connections should work; it is not a claim that the workflow exists today.

1. User asks RS1 to change a setting in an app.
2. A0/runtime receives the text and authorized current screen/UI state.
3. A1 segments the command, UI tree and screen into events/elements with timestamps.
4. A3 projects text and UI observations into compatible latent features.
5. A5 preserves source, event order and app identity.
6. Retrieval finds relevant procedural episodes and prior verified outcomes.
7. The recurrent core combines current observation, retrieved memory and goal.
8. The predictive path estimates likely outcomes of candidate actions.
9. The planner proposes an action and a postcondition to verify.
10. External permission/risk gate checks whether the requested operation is allowed and whether confirmation is required.
11. Runtime executes the action and returns an action receipt.
12. A0/A1/A3 process the resulting UI state.
13. The system compares actual state with predicted postcondition.
14. Working state updates immediately; episodic memory stores the experience with provenance.
15. If the outcome is trustworthy and learning-eligible, a sample enters the learning queue.
16. Later, a staged candidate may update procedural/predictive parameters.
17. Held-out workflows and old workflows are tested; candidate is promoted or rejected.
18. Future retrieval and prediction may now improve, with the new version and evidence traceable.

The critical distinction: step 14 is memory/state update; step 16 is parameter learning; step 17 is evidence-based promotion. They are not interchangeable.

## 22. End-to-end example: correction, forgetting and reconsolidation

1. RS1 stores a user-provided preference with source, time and explicit scope.
2. It may influence working state and retrieval immediately.
3. Repeated evidence may create a semantic candidate; a parameter update is optional and slower.
4. User later corrects or withdraws the preference.
5. The correction supersedes the old semantic belief, but the original episode remains only if retention policy permits.
6. Retrieval index and active state are updated so the old preference is not treated as current.
7. If the preference influenced parameters, a separate unlearning/rollback/retraining path is needed.
8. The system reports which layers were updated and which residual influence cannot be guaranteed removed.
9. Tests check both retrieval behavior and model behavior after reload.

This prevents “we deleted the database row” from being presented as full unlearning.

## 23. Experiments that decide the architecture

The diagram is a hypothesis. Each major connection needs an ablation.

### 23.1 Recurrent state
- continue state vs reset each step/episode;
- shared-weight recurrence vs non-recurrent baseline;
- depths 1/2/4 and further only when justified;
- fixed vs adaptive stopping;
- long-horizon distractor and delayed-cue tasks;
- real sequential data in addition to synthetic controls;
- restart/reload persistence and state drift.

### 23.2 Predictive learning
- no predictor vs JEPA predictor;
- target mechanisms (EMA or justified alternative);
- final-state vs intermediate trajectory targets;
- action-conditioned vs unconditioned;
- shuffled/zero/random/no-history controls;
- collapse and rare-feature preservation;
- held-out task utility, not loss alone.

### 23.3 Pathways and representations
- dense vs sparse;
- fixed vs learned routing;
- unconstrained vs hysteretic/sticky routing;
- one shared path vs emergent specialized pathways;
- local/detail and global/context probes;
- with/without learned bridge;
- expert/pathway disable and co-activation tests.

### 23.4 Memory and sleep
- retrieval vs no retrieval;
- episodic vs semantic vs procedural stores;
- replay vs matched no-replay;
- dream hypotheses included vs excluded;
- recent-only vs protected-old/rare replay;
- retention, forgetting, stale-memory and correction tests;
- user-directed deletion/unlearning verification.

### 23.5 Plasticity
- frozen vs reset-per-episode vs persistent update;
- adapter/predictor vs core-weight update;
- immediate vs delayed consolidation;
- new-task adaptation and old-task retention;
- fresh-process reload;
- rollback and provenance.

### 23.6 Action and self-model
- open-loop plan vs observe/verify loop;
- action-conditioned prediction vs no prediction;
- model self-report vs runtime capability manifest;
- learned scheduler vs fixed scheduler;
- permission denial and safe alternative behavior;
- interruption, process death and recovery.

### 23.7 Resource execution
- hot/warm/cold residency;
- RAM-only vs measured flash-backed access;
- CPU thread counts;
- page faults, bytes read, cold/warm start;
- p50/p95 latency, energy, battery and thermals;
- foreground vs background lifecycle.

## 24. Implementation order: preserve the dependency graph

Do not implement the entire diagram at once. The conceptual architecture can be broad while implementation proceeds through small vertical slices.

1. **RS1-0: recurrent state substrate.** Make state transitions visible and measurable. Compare continuation with reset. Use synthetic fixtures plus real sequential data.
2. **State/provenance contract.** Typed observations, events, state versions, timestamps and source lineage.
3. **Runtime body shell.** Durable task/event path, permissions, stop/pause, resource telemetry and one verified observation/action loop.
4. **Persistent episodic memory.** Store real events and outcomes; retrieve with provenance.
5. **Small real adaptation proof.** Capture an explicit correction/outcome; stage a small predictor/adapter candidate; test persistence and retention.
6. **JEPA predictive learner.** Add only after state and data path are valid; include anti-collapse and negative controls.
7. **Action-conditioned prediction and planning.** Predict outcomes, execute one safe action, observe and verify.
8. **Sleep/replay/reconsolidation.** Add interruptible replay with no-sleep controls and forgetting probes.
9. **Multimodal expansion.** Add modalities through shared event/state interfaces.
10. **Adaptive pathways.** Learn sparse routing and specialization after useful dense/recurrent baselines exist.
11. **Model growth/consolidation/pruning.** Add only after capability transfer and rollback tests.
12. **Adaptive compute and deeper autonomy.** Optimize execution and background work after correctness and reliability gates.

This sequence does not downgrade the final ambition. It avoids building an impressive architecture diagram whose parts never connect to real data or persistent learning.

## 25. Current known gaps and explicit non-claims

At this research cut, the documentation and recent RS1 work do not establish:
- a complete integrated cognitive model;
- a production JEPA learner;
- persistent real-world parameter learning;
- validated cross-modal shared representations;
- learned sparse routing with proven task benefit;
- tested sleep-driven consolidation that improves held-out tasks;
- reliable parameter-level forgetting/unlearning;
- full model self-growth/merge/prune;
- a working full Android agent on the Redmi;
- verified background autonomy under the phone's actual lifecycle.

Synthetic trajectory fixtures and intermediate target experiments are useful scaffolding, but must not be described as these capabilities.

## 26. Architecture invariants — rules future agents must not silently violate

1. Do not turn RS1 into a permanent collection of conversational agents.
2. Do not confuse external project/development memory with product cognition.
3. Do not treat JEPA as a separate frozen teacher chatbot.
4. Do not equate recurrence with learning.
5. Do not equate persistent hidden state with persistent parameter learning.
6. Do not equate a vector database with semantic cognition.
7. Do not equate generated dreams with evidence.
8. Do not equate planned actions with executed actions or executed actions with verified outcomes.
9. Do not equate deletion from retrieval with parameter unlearning.
10. Do not hard-code a fixed expert count, fixed loop depth or permanent GIST/DETAIL chatbot split.
11. Do not force all pathways through one narrow latent bridge without testing alternatives.
12. Do not let model-generated outputs grant permissions or deploy self-modifications.
13. Do not treat SSD as RAM or mmap as free capacity.
14. Do not claim a capability without the real data/state path, persistence, tests, telemetry and ablation.
15. Do not discard historical V13/V14/M1 evidence; inspect and record reuse/rejection.
16. Do not silently turn an [OPEN] research question into a [LOCKED] decision.
17. Preserve user intent, source lineage, uncertainty and reversibility across updates.

## 27. Architecture questions still requiring decisions

The following are intentionally open:
- Is the recurrent state best represented as a single vector, multiple slots, token memory or a hybrid?
- Which exact JEPA target/predictor/encoder arrangement gives useful predictive state without collapse?
- Which learning signals are sufficiently trustworthy for parameter updates?
- How should temporal hierarchy emerge: explicit timescale modules, nested updates, learned recurrence or hybrid?
- Which pathway unit (expert, block, channel group, recurrent branch) is most efficient at this scale?
- How should DETAIL/GIST-like representational biases be measured without forcing a split?
- Does a learned latent bridge help enough to justify its cost, or is shared attention/representation better?
- Which memories should be external, parametric or jointly represented?
- How can parameter-level forgetting be measured and performed reliably?
- Which sleep/replay schedule improves retention under phone energy constraints?
- Which functions should remain external for integrity, and which can safely become internal learned behavior?
- How should the model grow and consolidate without unbounded storage or loss of rare capabilities?

Agents should design discriminating experiments for these questions rather than resolving them by taste.

## 28. Source-of-truth and change-control rules

- This document explains intended connections; `research/RS1_CANONICAL.md` remains the concise direction contract.
- The masterplan remains the implementation/research sequence.
- The agent development operating system remains the development workflow.
- If documents conflict, do not silently pick whichever is newest. Identify the exact contradiction, inspect user decisions and evidence, then record a resolution.
- When a foundational architecture decision changes, update this document and the canonical direction in the same focused change where appropriate.
- Keep old labels and prior diagrams as historical provenance; do not rewrite history.
- Every new subsystem must state: inputs, outputs, state owned, learning signal, persistence, upstream/downstream connections, failure behavior, resource cost, tests and ablations.
- No disconnected placeholder modules. A subsystem is not integrated until its data path is exercised end-to-end.

## 29. Definition of an architecture connection being real

A drawn arrow is only a hypothesis. A connection is implemented only when:
1. the source produces a typed, versioned signal;
2. the destination consumes that exact signal in a real execution path;
3. state changes are observable and attributable;
4. persistence/reload behavior is defined and tested where required;
5. telemetry records the connection's use and cost;
6. disabling or replacing the connection produces a measurable ablation;
7. errors, missing inputs and stale state have explicit behavior.

**The architecture is the network of verified relationships, not the collection of class names.**
