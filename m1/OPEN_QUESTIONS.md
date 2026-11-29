# M1 open questions and source gaps

**Status: OPEN.** This file prevents assistant proposals from being mistaken for user decisions.

## Missing source material

The available retrieval of the 2026-11-28 conversation “M1 Neustart zusammenfassen” confirms that the user called for a new project, explicitly not V13/V14, and wanted the new idea summarized. The retrieved material did not contain the user's detailed architecture messages; the available DATA→BASE→PROBE, JEPA, M1a/M1b/M1c and UCI-pilot sequence came from prior assistant output. It is therefore a proposal/history note, not a locked M1 specification.

## Decisions not yet established

- What concrete task or first environment should M1 learn from?
- Which sensory/input domains are in the first build, and which are deliberately deferred?
- What exact predictive-learning objective is intended? Is JEPA part of the core, one candidate, or only a research comparison?
- What internal state representation and recurrent update mechanism should be tested first?
- What makes two internal perspectives meaningfully different while preserving one shared knowledge system?
- How should context influence internal dynamics beyond prompt construction?
- What exact learning signal should follow retrieval errors, forgetting, contradictions and user corrections?
- How should provenance, relevance, confidence and false-positive controls be represented?
- What is the first measurable demonstration of genuine weight learning and structural growth?
- Which task-level baselines, held-out data, retention tests and negative controls define acceptance?
- What hardware, operating system, memory/latency budget and deployment target are intended for M1?
- Which modalities, voice features, tools and external actions belong in the first M1 milestone?

## Rules until resolved

- Do not infer answers from V13/V14.
- Do not copy the isolated UCI forecasting experiment as M1.
- Do not lock an architecture from an assistant-generated summary.
- Continue independent research and test design where it does not require choosing an unresolved user decision.
