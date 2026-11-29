# V14 M1 experiment package

**Status:** [ENTWURF] — not preregistered, not locked, no result claimed.

This package starts with the DATA layer. It is deliberately isolated under v14/m1/; it does not replace the full V14 master or alter the old V13/V14 runtime. The complete pre-rebuild repository is preserved under `archive/LEGACY_PRE_REBUILD_20261123/`, with the recovery map in `archive/ARCHIVE_MANIFEST.md`. The immutable snapshot is also available on branch `backup/pre-v14-data-rebuild-20261123` at commit `32373358983a16560af60f4283e9ad0dc448b5a4`.

## DATA implementation

- data.py: UCI minute-file parser, timestamp continuity checks, parameterized windows, chronological split, strict NaN rejection, seasonal lags, future calendar features, split/month rejection statistics, canonical manifest and hashes.
- test_data.py: synthetic logic tests for the list-based DATA helpers only. These are not a UCI real-data run.
- array_data.py: NumPy-backed `ArrayDataset`, common `InputBundle`, vectorized missing-window checks, bounded `WindowBatch` generation, and a two-pass `from_uci()` loader that writes directly into a dense matrix without constructing Python `MinuteRow` objects. Window and statistics batches have a hard 256 MiB estimated-allocation ceiling.
- test_array_data.py: synthetic checks for bounded batches, exact input/target/seasonal alignment, monthly statistics parity, direct UCI hash parity, malformed-row rejection and hash-gated test access.
- Numeric ingestion rejects non-finite values (`inf`, `-inf`, `Infinity`) and normalizes common case-insensitive missing markers such as `NaN` to missing values. Alternate row adapters and the test loader repeat finite-value and timestamp/channel integrity checks.
- Every seasonal lag must be at least the forecast horizon, ensuring each horizon-aligned seasonal value is already known at the forecast origin.
- UCI data is not downloaded by this module. The real-data run must use the user's local extracted UCI file and record its parsed-data fingerprint.

### Split and L handling

The split is defined once using max_candidate_input_length, not recomputed from the currently tested L. The default ceiling is 10,080 minutes (one week); the pilot may vary L only up to that declared ceiling. The default gap is:

max(max_candidate_input_length, H, max(seasonal_lags)) + H

For the standard 7-day seasonal lag and 60-minute target this is 10,140 rows. If the intended pilot includes an L above the declared ceiling, change the ceiling and split *before* the pilot, then preserve the resulting split manifest. Never tune the split against validation/test results.

All input-window, seasonal-lag, calendar and target construction is parameterized by L and H. Missing measurement values cause the complete window to be rejected; no interpolation is performed. Missing or non-contiguous minute timestamps fail closed instead of silently compressing time.

### Test-year protection

The small-fixture helper `build_dataset()` materializes train and validation lists and must not be used for the full UCI cohort. `ArrayDataset` stores one float32 channel matrix and creates only bounded batches of windows. Its `iter_batches('test')` refuses access until `open_test_split()` validates the exact preregistration hash and matching config/split/data fingerprints. The list-based compatibility entry point remains `load_test_split()`. It requires:
- the exact SHA-256 of the preregistration file,
- a matching hash of the complete DataConfig,
- a matching hash of split boundaries,
- a matching fingerprint of parsed dataset rows and channel order.

It appends, flushes and fsyncs a test-access event to the specified JSONL log before test windows are materialized. If the audit log cannot be written, test access fails closed. A hash is a tamper-evident identifier, not a cryptographic authorization system: repository permissions and immutable CI artifacts should protect the preregistration and access log in the actual experiment environment.

## Required DATA acceptance tests

1. UCI parser: semicolon delimiter, decimal comma, missing marker, header/channel order.
2. Timestamp monotonicity and exact one-minute continuity.
3. Fixed split boundaries across all pilot L values up to the preregistered maximum.
4. Split gap and target intervals do not cross split boundaries.
5. Strict NaN rejection across every required input, lag and target channel.
6. Seasonal lag values are horizon-aligned and never from after the forecast origin.
7. Rejection counts and fractions reconcile per split and by month.
8. Manifest and dataset/config/split hashes are deterministic.
9. Test split is unavailable without the exact preregistration hash.
10. Test split rejects config, data or split drift even if the preregistration file itself hashes correctly.
11. Non-finite measurements are rejected at ingestion and at direct dataset/test-loader entry points.
12. Seasonal lags shorter than the horizon are rejected at configuration time; exact horizon alignment and missing seasonal-source rejection are tested.
13. NumPy batch path matches the list reference for counts/monthly rejection statistics and exact X/S/calendar/target values.
14. Test batches remain inaccessible until the hash-bound test gate opens; the gate writes an access event.

**Memory path:** use `ArrayDataset.from_uci(path, config)` for real data. It counts/validates the minute grid on pass one, then parses values directly into a float32 matrix and computes the same parsed-data SHA-256 as `parse_uci()` on pass two. It checks that the source file did not change during ingestion. The `parse_uci()` list adapter remains for small fixtures and reference-hash tests, not for the full cohort.

## M1a protocol corrections to preserve

### Status and preregistration

M1a remains [ENTWURF]. [LOCKED] is assigned only after:
- all open numeric values and protocol choices are fixed,
- the split manifest is created before the validation pilot,
- the preregistration document is committed and its SHA-256 recorded,
- the test-year loader enforces that exact hash and matching config/data/split hashes.

Status and evidence remain separate axes. Do not invent additional status labels.

### Fair model input parity

Every primary-comparison model receives the same information bundle:
- X_t: the L-minute multichannel context window,
- S_t: horizon-aligned historical values for every selected channel at the declared seasonal lags,
- calendar features for each forecast minute.

This includes Ridge-AR, Raw-Window-Probe, Raw-Window-MLP, Random-Encoder-Probe, Raw-GRU, direct-MAE control and JEPA. Models may encode/reshape the common bundle differently, but no model may silently omit a feature family or receive extra future information. Seasonal Persistence uses the corresponding lag series.

### JEPA versus direct-MAE objective control

Random-Encoder-Probe only measures the value of learning representations; it does not isolate the value of the JEPA objective.

Add a direct-MAE control with the same encoder/predictor backbone and comparable trainable parameter budget, trained directly against the raw target with MAE/L1 rather than JEPA latent prediction. JEPA is evaluated in its two-stage form: train the JEPA encoder/predictor, freeze the representation, then train a probe. The JEPA probe/readout must have the same capacity, training data, validation tuning budget and selection protocol as the direct-MAE output head. Report the JEPA-to-direct-MAE difference explicitly.

Also include a Raw-Window-MLP probe so a nonlinear model on raw context is represented, not only linear raw probes.

### MAE-aligned optimization

Primary reported metric is MAE, so the primary training objective for learned probes, GRU and direct-MAE control is L1. For the linear autoregressive baseline, report an L1 absolute-error fit with L2 coefficient penalty (label it accurately; it is not ordinary squared-loss Ridge), and retain conventional squared-loss Ridge as a separately named secondary result. Include Train Median alongside Train Mean; the median is the MAE-optimal constant predictor.

For the M1 specification, the primary evaluation endpoint is Global_active_power MAE over forecast steps 15–60 inclusive. Report each other channel separately as a secondary metric; never average channels with different physical units into the primary endpoint.

### M1b shared-weight recurrence controls

Let the shared recurrent block width be w and recurrence depth be T. A shared block has approximately O(w²) parameters and O(Tw²) compute. Use both matching families:

- **Compute-matched controls:** an unshared depth-T stack with width approximately w, plus a wide T=1 model with width approximately √T · w.
- **Parameter-matched control:** an unshared depth-T stack with width approximately w / √T.

These are initial estimates only. Measure actual trainable parameters and FLOPs from the implemented graph, including input/output projections, normalization, biases and heads; tune widths to the declared matching tolerance. The shared recurrent model demonstrates parameter efficiency only if it beats the parameter-matched unshared stack, or comparable compute with lower memory than the compute-matched controls.

### Seed/block statistics

For each bootstrap replicate, resample the same contiguous temporal blocks for every seed and model. Compute the paired model difference within each seed/block resample, average the paired differences across seeds, and form the confidence interval from those replicate-level averages. Report seed-level effects and seed dispersion separately; never count seeds as independent temporal observations.

### NaN and seasonal coverage reporting

Report candidate, accepted and rejected windows and rejection fraction for each split, plus monthly breakdowns. This is required to reveal seasonal undercoverage after strict NaN rejection and the 7-day lag requirement.

## BASE architecture

`base.py` provides the first shared-weight JEPA base model:

- One token encoder architecture is used for both context and future-target views. Context tokens come from X, S and calendar; target tokens come from the future observed channels.
- Token projection and learned pooling are linear in token count. It deliberately avoids quadratic self-attention across the 10,080-minute maximum input window.
- The target encoder is an EMA-updated copy of the context encoder, with gradients disabled; it is not a permanently frozen teacher.
- The predictor is explicitly G(F^T(z)): one F block is reused T times and G is applied once. T=1 is exactly G(F(z)). The implementation accepts any positive T; the initial M1b sweep is only T=1/2/4, not an architecture maximum.
- DirectMAE uses the same context encoder family and recurrent predictor, but predicts raw future values with an MAE readout.
- FrozenRepresentationProbe freezes the learned JEPA context encoder and trains only a capacity-declared MAE readout.
- A VICReg-style variance/covariance regularizer is exposed separately. `VICRegControl` trains the same encoder family on two augmented views with explicit invariance, variance and covariance terms; `fit_vicreg_control()` uses bounded train/validation batches and a separate VICReg validation score.

The BASE tests check output shapes, stop-gradient behavior, EMA updates, shared-weight recurrence, gradient flow through every recurrence application, direct-MAE/probe output dimensions, independent unshared blocks, M1b budget matching and VICReg gradients. Training tests exercise JEPA, unshared JEPA, VICReg, direct-MAE and frozen-probe update paths. These are structural tests, not evidence that the forecasting objective works.

`training.py` adds bounded-batch train/validation loops for JEPA, VICReg, direct-MAE, supervised baselines and the frozen-representation probe. It uses MAE for raw-target controls, latent L1 plus a separately weighted variance/covariance anti-collapse term for JEPA, the explicit invariance/variance/covariance objective for VICReg, EMA target updates after every JEPA optimizer step, gradient clipping, validation-based checkpoint selection and early stopping. The test split is never requested by these loops. JEPA's validation score is explicitly labelled latent-prediction L1, not forecasting MAE.

## Baseline family

`baselines.py` provides the explicit baseline/control model classes:

- Persistence: repeat the last observed multichannel value.
- Seasonal persistence: select a declared seasonal lag (e.g. 24-hour or 7-day channel) without blending them silently.
- TrainMean and TrainMedian: channel-wise constants fitted only from raw training rows.
- RidgeAR: linear model on the full common X/S/calendar bundle, fitted with squared error and an explicit L2 coefficient penalty.
- L1AR: linear model on the same bundle, fitted with absolute error plus L2 coefficient penalty; it is not labelled Ridge.
- RawWindowProbe: linear MAE probe on the full common information bundle.
- RawWindowMLP: nonlinear raw-input control on that same bundle.
- RawGRU: recurrent raw-input control. It receives X history followed by horizon-aligned seasonal/calendar tokens, so it does not silently lose S or calendar information.
- RandomEncoderProbe: frozen random token encoder plus a trainable MAE readout.

`fit_supervised_baseline()` streams bounded batches and selects checkpoints by validation MAE. For RidgeAR use `objective="mse"` and `l2_penalty>0`; for L1AR use `objective="mae"` and `l2_penalty>0`. The regularizer is explicit on coefficients and does not double-count AdamW weight decay. All models use the same train/validation window stream; none can request test batches through these helpers.

## Evaluation and paired statistics

`evaluation.py` reports exact lead-time MAE at 15, 30 and 60 minutes on DataConfig.primary_channel; the primary endpoint is that channel's MAE across lead times 15–60 inclusive. Secondary channels are reported separately as per-channel 15–60 MAE and are not averaged into the primary endpoint. forecast_metrics() and per_window_primary_mae() require an explicit primary-channel index; collect_model_errors() resolves it from the dataset's configured channel name. It streams per-origin primary-channel errors for paired temporal-block bootstrap while retaining only aggregate secondary-channel means. This keeps memory bounded. Requesting test errors still fails until the preregistration gate opens.

The bootstrap expects aligned per-window errors shaped `[seeds, windows]` and raw origin indices. It resamples contiguous time blocks by the declared raw-index block length, applies the same sampled blocks to both models and every seed, computes paired differences within each seed, averages across seeds inside each replicate, and forms the confidence interval across replicate-level averages. Seed effects and seed dispersion are reported separately; seeds are not treated as independent time observations.

### M1b recurrence controls

`BaseConfig.predictor_kind` selects either:

- `shared`: one F block reused T times, followed by G once.
- `unshared`: T independent F blocks, followed by the same-form G head.

The initial protocol sweep uses T=1/2/4. Both shared and unshared predictors accept any positive T; T>4 is structurally supported but remains [OPEN] until measured. The F block contains a latent-to-hidden, hidden-to-hidden and hidden-to-latent path, so width changes affect the dominant hidden-to-hidden parameter/compute term. `m1b_predictor_control_configs()` creates the shared recurrent model, compute-matched unshared stack, parameter-matched unshared stack and wide T=1 control. It starts from the protocol's √T width estimates, then searches integer widths using the explicit graph's parameter and linear-MAC formulas. `predictor_budget_report()` reports exact trainable parameter counts from instantiated modules and analytic Linear MACs per example.

These width matches are still [ENTWURF]. The pilot must record the resulting budgets and enforce a preregistered matching tolerance; the analytic MAC estimate is not a substitute for profiler-measured FLOPs/runtime. Initial T=2 and T=4 models must be trained from scratch with their own seeds; additional depths are separate exploratory conditions.

### Recurrent activity trace — [CODE_PRESENT] / [SYNTHETIC_TESTED]

The opt-in `forward_with_trace()` path is available on both shared and unshared predictors and is exposed through `M1JEPA.forward_with_trace()`. Each F-step returns the normalized input, both hidden-layer pre-activations and activations, the residual update, and the resulting latent state. `RecurrentActivityTrace.summary()` emits detached per-step input/output/update RMS, relative update RMS, and cosine-to-previous-state telemetry.

The ordinary `forward()` and training paths are unchanged; no trace tensors are allocated unless the trace API is called. Captured tensors retain their autograd graph for controlled analysis. This is in-memory observability only: it is **not** a parameter-specific eligibility trace, persisted telemetry, learning signal, weight update, or M1c implementation. Trace storage grows with the requested recurrence depth, so it is an experiment/debug path rather than a default mobile runtime path.

The exact tests compare traced and untraced outputs for shared and unshared predictors, verify the JEPA consumer, check T=12 trace length, finite summaries, and gradient flow. The model-level path is tested synthetically; no UCI forecast gate is passed by this instrumentation.

## Not yet implemented

End-to-end multi-seed baseline execution, the full probe/JEPA capacity and tuning-budget audit, the validation pilot, preregistration authoring/locking, empirical MAE-vs-JEPA result comparisons, and any UCI real-data run. The model classes and train/validation loops exist, but no M1 gate has passed.

## Recurrence-depth policy — [BOOT] / [OPEN]

The architecture has no fixed maximum recurrence count. predictor_steps and per-call steps accept any positive integer. The M1a/M1b protocol's T=1/2/4 values are an initial experimental sweep, not an architectural cap. T>4 is structurally supported but has no empirical acceptance yet. Hardware/latency budgets belong to the caller/runtime policy and must be measured; they must not be encoded as a fixed model-depth whitelist.

Trajectory quality comes first. Do not add learned halting, early exit, or a compute penalty until useful recurrent trajectories are demonstrated over multiple depths. Later compare compute cost and quality/nuisance penalties separately, and evaluate adaptive halting only after that evidence exists.

## M1c — local plasticity and delayed credit assignment [RESEARCH] / [OPEN]

M1c is not implemented. The current research candidate is a local three-factor update with an eligibility trace and a delayed, source-bound learning/error signal. A simplified candidate notation is:

\[
e_{ij}(t)=\lambda e_{ij}(t-1)+\mathrm{local}_{ij}(t),\qquad
\Delta w_{ij}(t)=\eta\,\delta_j(t)\,e_{ij}(t)
\]

This is not yet a locked rule. The exact local derivative/trace, decay, learning signal, delay handling, normalization, update cadence and stability bounds remain [OPEN]. Activity traces used to observe recurrent processing are not automatically eligibility traces: the latter must encode a parameter-specific contribution to a later objective.

The first M1c experiment should compare a small recurrent F block trained with BPTT against a mathematically specified local eligibility rule, plus a shuffled/delayed-signal negative control. Required evidence: gradients or local eligibility values, numeric parameter diffs, attribution of delayed outcomes to the correct activity/version, checkpoint persistence, restart equivalence, before/after validation, retention and regression tests. Do not claim M1c learning from retrieval, activity telemetry or a synthetic trace alone.

Candidate research:
- e-prop (Bellec et al., Nature Communications, 17 July 2020): local eligibility traces multiplied by neuron-specific learning signals approximate the recurrent gradient without backpropagating through time. Its derivation is for spiking recurrent networks; transfer to the M1 Transformer-style F block requires a new derivation and cost analysis.
- Fast/slow synaptic plasticity (Bicknell & Latham, eLife Reviewed Preprint v1, 24 March 2025): fast error-canceling weight changes can complement slower statistical learning. This is a separate optional ablation, not a second knowledge store and not proof that the same mechanism transfers to M1.

The full 23-November M1a–M1c source document and project-chat transcript were not found in the active branch or Library during this run. This section records only the directly available M1c direction and marks the unresolved rule details [OPEN]; it does not reconstruct the missing source.
