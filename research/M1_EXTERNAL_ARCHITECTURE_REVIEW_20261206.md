> **RS1 naming note (2026-12-06):** This document is retained under its original filename for provenance. Its research content is now part of the RS1 direction. New work should use RS1, not M1, as the project name. See [RS1_CANONICAL.md](RS1_CANONICAL.md) and the repository-wide [AGENTS.md](../AGENTS.md).

# M1 External Architecture Review — 2026-12-06

Status: [ENTWURF] research note; not an implementation claim.
Scope: independent M1 clean-room research. This does not replace or merge V13/V14.

## Executive decision

Do not select a single large language model as the M1 architecture. Separate:
1. a small, fully open pretrained language backbone (optional interface prior),
2. the recurrent latent state / JEPA learning system (the actual M1 research object),
3. a storage/runtime layer that adapts to RAM, bandwidth and flash constraints.

Best immediate research seed: Olmicro 275M or 450M for low-cost recurrent-language experiments, with 810M as a scaling comparison. Do not assume the 2.7B model fits the phone's live-memory budget. Preserve model-family and stage/checkpoint provenance.

## Findings

### MiniMax M4 — SSD offload is real, but it is KV-cache offload

[gemessen/Quelle] MiniMax describes MSA2 sparse attention plus MFlashKV. Most KV-cache blocks are placed on SSD; hot blocks and indices remain in accelerator memory. Lookahead index prediction/prefetch overlaps SSD reads with preceding-layer compute. MSA2 combines KV-sharing MQA, block-sparse attention, compressed multi-head indexing and two-layer lookahead prediction. The stated result is a 4x lower per-token KV-cache requirement than its previous version.

[Entscheidung] Borrow the principles, not the implementation:
- explicit hot/warm/cold state tiers;
- sparse block addressing rather than scanning the full history;
- lookahead prefetch only when access prediction is reliable;
- asynchronous I/O overlapped with useful compute;
- measure read amplification, cache hit rate, queue depth, p50/p95 latency and energy.

[OPEN] M4's reported design targets accelerator HBM/SSD systems and a 2.74T-parameter MoE. It is not evidence that swapping active neural weights from phone flash every token is viable. On Android, keep active weights and recurrent working state in RAM; use flash for cold checkpoints, replay/episodic memory, append-only traces, and staged weight shards loaded between compute windows. Avoid random-write-heavy training directly on phone flash.

### Olmicro — strongest immediate small-model research asset

[Quelle] Ai2 released five hybrid base models: 275M, 450M, 810M, 1.4B and 2.7B. Each uses approximately 80% Gated DeltaNet recurrent layers and 20% full-attention layers. They use one shared three-stage recipe: pretraining, mid-training and long-context extension. The release includes 1,707 intermediate checkpoints, with model code and training artifacts.

[Entscheidung] Start with 275M/450M as the phone-conscious experimental range; include 810M as a controlled scale-up if the runtime budget allows. Treat 1.4B/2.7B as workstation/teacher references until measured on target hardware. The 1,707 checkpoints are especially valuable for capability-emergence and stage-transition studies, not merely as a source of final weights.

[OPEN] Olmicro is a causal language model, not a JEPA world model and not a drop-in substitute for M1. Its Gated DeltaNet recurrence is a useful baseline for sequence-state processing. M1 must separately test whether its own latent-state predictor learns useful state transitions and retains information.

[Entscheidung] Build a checkpoint manifest containing model size, stage, step, source revision, tokenizer/config hashes, license/data provenance, tensor format and checksum. Compare:
- same-size checkpoints at early/middle/final points of each stage;
- final stage-1 vs stage-2 vs stage-3;
- recurrent-state quality and language quality separately;
- frozen backbone vs selectively trainable backbone vs small M1 latent core.

### GLM-5.4 — useful evidence for shared-weight iterative computation

[Quelle] Z.ai describes a Loop Transformer: a shared block of pretrained layers is executed more than once, refining hidden states without adding a full new set of parameters. Their flagship loops 28 middle layers for two passes. They report gated progressive updates to control activation scale and a hybrid KV-cache strategy that reuses sparse context while keeping a local window for the new pass. They adapted a pretrained base through continued training rather than training the looped model from scratch.

[Entscheidung] This is directly relevant to M1's recurrence question. Test shared-weight recurrence as an execution form, but do not hard-code a fixed number of loops as architecture. Begin with a fixed-depth ablation (T=1,2,4) for scientific comparability; add a learned halt/compute policy only after state quality and stability are measured.

[ENTWURF] Candidate update:
h_(t+1) = h_t + sigmoid(g_t) * F_theta(h_t, context_t)
with shared F_theta across iterations, per-step/per-token gate g_t, residual norm telemetry, and explicit max-compute safety bound. Compare against ungated recurrence and untied-depth controls. This is a testable hypothesis, not an established M1 design.

[OPEN] GLM's results are at very large scale. They do not establish that the same conversion improves a 275M–810M model, nor that iterative language-model depth is equivalent to JEPA learning or persistent internal cognition.

### Qwen4-35B-A3B — architecture reference, not phone base model

[Quelle] Qwen4-35B-A3B is a multimodal MoE with roughly 35B main parameters, around 3.8B active parameters per token, and a very large additional per-layer token-embedding table. It alternates recurrent Gated DeltaNet layers with sparse-attention layers, uses multiple residual streams and a large context window. Its published Q4_K_M artifact is about 36 GB; the reported resident memory is about 21.9 GB.

[Entscheidung] Do not target Qwen4-35B-A3B for local phone execution or as the small M1 base. Borrow its hybrid pattern only as a design reference: recurrent state update for cheap ongoing processing, sparse retrieval for exact historical details, and controlled information mixing between streams. Compare it against Olmicro rather than assuming it is superior.

## M1 experiment proposal

### M1-0: trajectory and state-stability substrate (first implementation target)

- Begin with controlled trajectories and state-transition fixtures before introducing a JEPA loss or online plasticity.
- Model: compact recurrent latent state with a shared transition block; optional small pretrained Olmicro encoder only as a separate representation baseline.
- First measure whether state trajectories remain stable, distinguish histories that should remain distinguishable, and preserve task-relevant information over increasing horizons.
- Include both synthetic partially observable sequences and one real sequential dataset before drawing general conclusions.

### M1-A: JEPA predictor (only after M1-0 is measured)

- Add future-latent prediction with an online/context encoder and a target encoder (EMA or another explicitly justified target mechanism).
- Track collapse, variance/effective rank, prediction error, linear-probe utility, and perturbation sensitivity.
- Keep representation learning, recurrent state transition and predictor updates separately ablatable.
- Controls: persistence, mean/seasonal mean, linear autoregression, GRU, raw-window MLP, frozen Olmicro features.
- Ablations: T=1/2/4; gated vs ungated update; recurrent state size; frozen vs trainable encoder; SSD offload disabled vs cold-state persistence only.
- Metrics: held-out prediction loss, linear-probe utility, variance/effective rank, state drift, retrieval precision/recall, memory bytes, flash I/O, p50/p95 latency, energy where measurable.
- Save/reload test: model weights, recurrent state, optimizer state, RNG state, data cursor and full experiment manifest must round-trip.

### M1-B: stage/checkpoint study

- Select a small subset of Olmicro 275M/450M checkpoints spanning the three stages.
- Evaluate the same fixed probes on every checkpoint.
- Track which capabilities and recurrent dynamics emerge at which stage.
- Do not train on test/validation examples; publish data split hashes and checkpoint hashes with results.

### M1-C: storage/runtime experiment

Implement storage tiers as a separate interface, not baked into the model:
- HOT: active parameters, current latent state, current attention/recurrent cache in RAM.
- WARM: recently used state and bounded replay blocks in RAM or memory-mapped files.
- COLD: checkpoints, old replay blocks and immutable event traces on flash.
- Promote on predicted reuse; demote only at safe boundaries; use atomic writes and checksums.
- Benchmark sequential and random I/O separately on the actual Android device.

## Explicit non-goals / guardrails

- No claim that SSD offload makes arbitrarily large models phone-runnable.
- No claim that more loop iterations automatically create learning or memory.
- No mixing of M1 research conclusions into V13/V14 canon.
- No architecture promotion based on synthetic-only results.
- No "implemented" label without code + real data/state path + persistence + tests + telemetry + ablation.

## Source links

- MiniMax M4 research: https://www.minimax.io/blog/m4
- MiniMax M4 code/report: https://github.com/MiniMax-M4/MiniMax-M4
- Olmicro overview: https://huggingface.co/blog/allenai/olmicro
- Olmicro code/checkpoints: https://github.com/allenai/olmicro
- Olmicro technical report: https://allenai.org/papers/olmicro
- GLM-5.4 Loop Transformer: https://z.ai/blog/glm-5.4?lang=en
- Qwen4 release/architecture: https://huggingface.co/blog/qwen4
- Qwen4 GGUF size/resident memory: https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF-old



## Additional directly aligned research: JEPA-TTT and local-learning directions

### JEPA-TTT — persistent online learning of the predictor

[Quelle] JEPA-TTT (Honda Research Institute USA + Johns Hopkins; NeurIPS 2026 World Models in Physical AI workshop) updates a pretrained action-conditioned JEPA latent dynamics predictor during deployment. It keeps the visual encoder and reward head frozen, accumulates self-supervised updates across episodes, and uses dense replay windows from observed transitions. In its evaluated dynamics-shift settings, persistent adaptation outperformed resetting adaptation at each episode.

[Entscheidung] This is a close experimental analogue for M1's distinction between a stable representation and a plastic predictive/dynamics component. It suggests an explicit test:
- frozen encoder + trainable predictor;
- predictor and optimizer persist across episode boundaries;
- replay contains all eligible temporal offsets, not just episode-final samples;
- compare persistent updates against reset-per-episode and frozen controls;
- measure both adaptation to the new regime and retention on the old regime.

[OPEN] JEPA-TTT is action-conditioned robotics/world-model work, not a general language model or proof of unrestricted self-modification. Its evaluation scope is specific dynamics shifts. We should port the learning protocol as a hypothesis, not import its reward/planning stack.

### Further research groups and papers worth tracking

- [RESEARCH] **TU Wien — recurrent predictive coding / local learning rules.** The group explicitly studies iterative computation and learning from settled network states, including local weight updates. This is relevant to M1's later local-plasticity branch, but current results are preliminary and trail backpropagation on some tasks.
- [RESEARCH] **Honda Research Institute USA + Johns Hopkins — JEPA-TTT.** Persistent test-time predictor adaptation and replay across episodes.
- [RESEARCH] **Fraunhofer Heinrich-Hertz-Institut — uncertainty in JEPA vs recurrent state-space models.** Their comparison highlights that non-collapse alone is insufficient: a latent may remain variable yet lose small, rare, or causally important state changes. Add perturbation sensitivity and uncertainty calibration to M1's probes.
- [RESEARCH] **USC — LRC-JEPA.** Separates compact predictive dynamics from persistent residual context. This is a useful conceptual analogue for retaining slower context without forcing every detail through the recurrent state.
- [RESEARCH] **NYU / INRIA — H-JEPA.** Hierarchical JEPAs predict at different temporal scales. This is relevant only after a flat recurrent state baseline is stable; do not start M1 with a multi-level hierarchy.
- [RESEARCH] **Bagel Labs — ReLAP.** Recurrent multi-step prediction in JEPA feature space, with temporal coherence of latent actions. Potentially relevant to later action-conditioned experiments.

## Updated priority order

1. [BOOT] M1-0 trajectory/state stability and long-horizon retention before adding a JEPA objective.
2. [BOOT] M1-A JEPA predictor with rigorous collapse, perturbation and persistence tests.
3. [BOOT] Add JEPA-TTT-style persistent predictor updates and dense replay as the first real plasticity experiment.
4. [BOOT] Use Olmicro 275M/450M checkpoints as controlled pretrained recurrent encoder baselines; don't make the language model the whole M1 system.
5. [RESEARCH] Borrow GLM-style gated shared-weight loops as a recurrence ablation.
6. [RESEARCH] Borrow MiniMax-style tiering/prefetch principles for cold state and replay I/O, not per-token active-weight swapping.
7. [RESEARCH] Investigate local predictive-coding updates and hierarchical timescales only after the core measurements are valid.

Additional sources:
- JEPA-TTT: https://jepa-ttt.github.io/
- TU Wien recurrent predictive coding: https://www.tuwien.at/forschung/vienna-research-group-leader
- Fraunhofer HHI uncertainty comparison: https://arxiv.org/abs/2611.34830
- LRC-JEPA: https://arxiv.org/abs/2609.34375
- H-JEPA: https://www.alphaxiv.org/sr/abs/2610.06805
- ReLAP: https://borowiecki.dev/pdf/2611.22077

# Follow-up: model capacity, CPU/SSD execution and routing — 2026-12-06

## Revised user objective

The primary objective is not "make the smallest model that fits a phone". It is: preserve as much total model capability/capacity as possible while minimizing active compute, RAM residency, data movement and switching overhead on a low-memory ARM64 phone. The intended end state is one model with internally differentiated pathways and a runtime/harness that may later be partially internalized. A small auxiliary judge/critic may be used during early development and should be removable if the primary model learns reliable self-monitoring.

## Important Qwen size correction

Qwen4-35B-A3B is not a ~20 GB Q4 model. The GGUF Q4_K_M artifact is listed at 36.0 GB, with a reported resident footprint of 21.9 GB under its tested lazy-loading configuration. It contains ~35B main parameters, ~3.8B active per token, plus a very large ~20.5B per-layer n-gram embedding table. Only 16 PLE rows are looked up per token, which is why SSD-resident lazy lookup is plausible on large-memory hosts. This is not evidence it will run responsively on a Redmi with ~2 GB available RAM.

Qwen3.5-4B is a materially different candidate: a dense 4B model with hybrid Gated DeltaNet/attention, Apache-2.0 licensing, and a much smaller theoretical Q4 weight footprint (roughly 2–3 GB before runtime/KV/allocator overhead). It is more plausible as a phone baseline than Qwen4-35B-A3B, but still not guaranteed to fit alongside Android and the M1 runtime. Quantized GGUF availability, actual ARM kernels, RSS/PSS, thermal throttling and token latency must be measured.

## Offloading and routing research

### llama.cpp CPU MoE placement

llama.cpp exposes --cpu-moe, --n-cpu-moe, tensor overrides and an optional MoE expert cache. The important property is that CPU-resident experts can be computed on the CPU, so the system does not necessarily copy their entire weights across an accelerator interconnect each token. On a phone with no discrete GPU, CPU placement is a natural default for many tensors; however, CPU arithmetic is not free, and if expert pages are not resident in RAM, memory-mapped access can cause repeated page faults and SSD reads.

### PowerInfer / PowerInfer-2

PowerInfer exploits activation locality: frequently activated ("hot") neurons are preloaded in fast memory and less frequently activated ("cold") neurons are computed on CPU. It uses activation predictors and sparse operators to reduce unnecessary work and data movement. PowerInfer-2 specifically targets smartphone inference. This is a close conceptual match for learned hot/cold pathways, but published speed claims depend on particular hardware, models and kernels; they must not be transferred to the Redmi without benchmarking.

### FlexGen

FlexGen combines GPU, CPU and disk storage with a scheduling policy optimized for throughput-oriented workloads and large batches. Its own paper explicitly notes the latency tradeoff. A single interactive user generating one token at a time is a much harder workload than large-batch document processing. Treat FlexGen as a reference for placement/scheduling mathematics, not a phone runtime to transplant directly.

### SSD expert streaming caution

A recent analysis of SSD-offloaded MoE weights finds potentially severe energy costs during token-by-token decode; hiding latency with prefetch does not remove flash energy. For our device, SSD should primarily hold cold checkpoints, inactive expert shards, replay and long-term memory. Active weights should be kept in RAM where possible. SSD-to-RAM promotion should be persistent and reuse-aware, not per-token random swapping.

## Proposed architecture: one model, internal pathways, external runtime

1. **Primary model:** one open-weight backbone, initially benchmarked as a whole-model baseline. Candidate set: Qwen3.5-4B, Olmicro 2.7B, and smaller Olmicro sizes. Do not prematurely lock in Qwen4-35B-A3B.
2. **Internal sparse/recurrent pathways:** the primary model learns or uses sparse activation, recurrent state and selective retrieval. Routing should be stable over a short temporal window when the task remains in the same regime, with explicit hysteresis and a bounded switch budget. Do not force a fixed expert count if evidence supports adaptive sparsity.
3. **CPU-first execution:** keep active model tensors in memory-mapped files backed by the OS page cache; compute on CPU. If GPU/NPU acceleration is available, offload only measured hot/dense operators. CPU and SSD are not interchangeable: CPU is a compute location, SSD is capacity.
4. **Hot/cold cache:** retain hot experts/blocks in RAM; warm blocks in reclaimable page cache or explicit bounded cache; cold shards on SSD. Promotion based on predicted reuse and measured page-fault cost.
5. **Auxiliary judge (temporary):** an Olmicro 275M/450M model may initially score routing confidence, detect obviously misoriented state, or produce a shadow evaluation. It must not become a permanent second conversational brain by default. It should be removed when the primary model's own uncertainty and consistency checks meet predeclared thresholds.
6. **Latent pathways:** keep JEPA/state-prediction experiments distinct from language-model routing. The primary model's hidden states may feed a small predictor/latent transition module, but do not treat a language-model router as proof of learned world-model state.
7. **Harness:** initially external and explicit: scheduler, resource monitor, checkpoint manager, safety gates, tool adapters, telemetry. Later investigate which functions can be represented and learned inside the model. Do not grant model-generated outputs direct authority over its own runtime, permissions or update deployment.

## Routing stability proposal

Use a two-timescale policy:
- Fast path: within a turn or short task segment, keep the current route/cache assignment unless confidence falls below a threshold or a high-value alternative is predicted.
- Slow path: periodically re-estimate hotness and update expert/cache placement at safe boundaries.
- Use hysteresis: switching requires the predicted benefit to exceed transfer, warm-up, cache-eviction and state-migration costs.
- Maintain a per-turn switch budget and minimum residency interval.
- Add fallback to a smaller active subset or a cheaper model only when latency/resource thresholds are exceeded.

Measure route entropy, switch count per token/window, expert reuse distance, cache hit rate, page faults, bytes read from flash, CPU cycles, p50/p95 token latency, throughput, battery drain and thermal throttling. Compare unconstrained top-k routing with sticky/hysteretic routing. Do not assume less switching always improves quality; measure quality/latency Pareto fronts.

## Existing Aii code audit — relevant reusable foundations

Read-only inspection of the current main branch found:
- v13/code/v13/models.py: model catalog/install/import, model revision tracking and a ModelManager.router hook that can override model paths. This is a useful insertion point for a tensor/shard placement manifest, but current routing is model-file/role routing, not token-level expert routing.
- v13/code/v13/bodies.py: BodyFabric, ExpertResidency, model slots, RAM-budget admission and eviction. This is a useful residency-management prototype, but its "experts" are whole model bodies, not sparse FFN experts inside one model.
- v13/code/v13/resources.py: Android/Linux resource snapshots, available RAM/free disk, process RSS/PSS, mapped file bytes and page-fault telemetry. Reuse this instrumentation and extend it with per-model I/O and latency metrics.
- v13/code/v13/runtime.py: durable single-process coordinator, typed work queue, cancellation and resource guard. This is a useful harness/scheduler foundation.
- v13/code/v13/sparse_memory.py and docs/SPARSE_MEMORY.md: top-k/keyed memory slots and selective updates. The documented experiment has a useful low-parameter memory idea but explicitly records its Torch-only limitation and weak near-miss behavior. Treat it as an experimental memory adapter, not as proven general sparse routing.
- v13/code/v13/cognition.py: scaffold routes simple/detail/gist/both and read-only observations. This is currently explicit role routing between bodies; it is not the intended final single-model internal pathway.

No runtime code was changed in this follow-up. The above is a source audit and architecture proposal, not evidence that token-level sparse routing or SSD expert caching already exists in Aii.

## Immediate benchmark matrix

On the actual Redmi, test in this order:
1. Olmicro 810M Q4 CPU baseline.
2. Olmicro 2.7B Q4 CPU baseline if storage and memory headroom permit.
3. Qwen3.5-4B Q4 CPU baseline if a compatible quantized artifact/kernel exists.
4. Qwen4-35B-A3B only as an offline storage/I/O experiment, not a presumed interactive candidate.

For each: cold start vs warm start; 256/512/1024 context; 1-thread vs 2/4/6/8 threads; mmap on/off where supported; low/high CPU governor if safely controllable; measure peak RSS/PSS, page faults, major faults, flash bytes, prefill tokens/s, decode tokens/s, first-token latency, thermal/battery change, and quality on the same probe set.

The key comparison is not simply "largest model that loads". It is capability per joule and capability per second under a strict memory ceiling.

## Additional sources

- Qwen4-35B-A3B GGUF sizes and resident memory: https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF
- Qwen4 architecture and license: https://huggingface.co/blog/qwen4
- Qwen3.5-4B model card: https://huggingface.co/Qwen/Qwen3.5-4B
- llama.cpp CPU-MoE options: https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
- PowerInfer / smartphone inference: https://github.com/seanslab-org/PowerInfer
- FlexGen paper and code: https://proceedings.mlr.press/v202/sheng23a.html and https://github.com/FMInference/FlexGen
- MoE expert streaming: https://huggingface.co/blog/moe-expert-streaming
- SSD expert offload energy analysis: https://arxiv.org/abs/2508.06978
