# M1 clean-room workspace rules

## Project boundary

- This branch is the independent M1 workspace. All new M1 code and research belong under `m1/`.
- M1 is not V13 or V14. Do not port, import, wrap, rename or silently reproduce their architecture, modules, organ roles, routing, permissions, runtime or code.
- The repository experiments `v14/m1/` and `experiments/m1/` are not the M1 project. They are isolated forecasting experiments and may only be consulted as historical research where relevant.
- V13/V14 may be read as historical knowledge sources; no implementation detail becomes an M1 decision without a fresh M1 justification.
- Do not reintroduce legacy paths, labels or role names as if the user had selected them for M1.

## Decision provenance

- Direct user statements in the current M1 direction are binding.
- Mark assistant-derived summaries, hypotheses and suggested implementation sequences as proposals until directly confirmed by user-authored source.
- Missing conversation transcripts or source documents are evidence gaps. Do not reconstruct them from guesses.
- Do not invent separate Human/World knowledge systems or separate Self-State/World-State systems. The user described one integrated knowledge system; internal and external dynamics may be studied as different learning targets without creating separate knowledge domains.

## Architecture constraints

- One integrated, distributed, recurrent and plastic cognitive system; not a collection of chatbots taking turns and not merely a harness or pipeline.
- Shared weights may produce different activations and outputs under different internal states.
- Do not impose an architecture-level fixed maximum loop count. Loop continuation/depth/termination must be investigated empirically; do not add early halting or efficiency pressure before useful trajectories are understood.
- Instrument internal states and activity traces early. Do not prematurely optimize away internal dynamics.
- Context and world knowledge must influence internal processing, not merely enlarge prompts.
- Investigate learning from retrieval errors, forgetting, contradictions and user corrections with provenance, relevance and false-positive controls.
- Real numeric weight changes, persistence, retention, restart equivalence, rollback and measured task effects are required before claiming learning.
- Biological cognition is an organizational inspiration, not a complete biological simulation. Do not add biological survival or self-preservation drives.
- OS permissions, user consent, privacy boundaries and emergency stop authority remain outside model self-editing authority.

## Engineering and QA

- Do not invent the target platform, dataset, model family, sensor set, memory format, training objective or deployment path while those remain open.
- Separate specification, code presence, synthetic tests, real-data tests, native platform tests and accepted outcomes.
- For every learning claim, record numeric parameter deltas, the learning signal and source lineage, task utility before/after, retention, restart/reload and negative controls.
- Preserve failed results and negative controls. No silent deletion of failed paths.
- Use isolated branches and reviewable commits. Never force-push or overwrite another contributor.
- No deployment, model/weight replacement, device permission change or user-data action without the required explicit authorization.
