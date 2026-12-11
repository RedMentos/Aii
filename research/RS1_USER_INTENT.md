# RS1 — User intent (steering document)

Source: project-owner statements supplied in the 2026-12-11 conversation with Claude.
Quotes are retained as supplied in the review patch; "(…)" marks omissions. Do not silently paraphrase, strengthen or convert directions into architecture decisions.

## 1. Binding owner statements

> "Ich will schon, dass die (und wenn du auch kannst, auch du) automatisiert weiterarbeiten, aber kannst du schauen, dass sie bei Sicherheit (Privatsphäre aber nur der Chats hinsichtlich) und generellem Alignment (…) ehrlich weiterarbeiten und Ziel verfolgen etc. passen"

> "Zum Beispiel eine UI zu haben (…) war schon toll (…), zumindest mal behalten und dann nach einer Weile schauen, dass man wieder mal alles integriert (…). Sinnvoll arbeiten am Ziel."

> "Am Ende sind Modellgrößen egal, es geht um Ergebnisse"

> "(…) hab halt riesige Mengen an Infos gegeben, wie man große kleine Modelle nutzen könnte, wie man eventuell erst mehrere Systeme macht, die dann in eins wachsen, wie man eigentlich aber auch Sachen direkt implementieren kann, sind ja alles mehr Richtungen, die ich angegeben habe"

> "Harness, wie zusammenwachsen und alles, und auch dass es zum Beispiel gerne Open-Source-Sachen, die es auch actually nach Lizenz nutzen darf, gerne nutzen kann oder sich (…) von Code inspirieren etc."

> "(…) paar Pflichtsachen, so Zeug wie Security und so auch"

> "bei Sicherheit geht's auch viel genereller um vieles"

> "du solltest alles (…) aufräumen (…), du musst erst mal nicht so viel entscheiden, mehr schauen, dass die nachher machen, was ich will"
>
> (partly garbled in the original; the gist is: tidy up, decide little, make sure the agents follow the owner's wishes)

> "Die können unendlich coden, das Ziel ist unendlich groß, die verhindern sich nur immer (…) oder es kommen keine Ergebnisse / Ergebnisse ohne Nutzen / ohne sichtbare Funktion (…) oder wenigstens kleine Platzhalter, wenn wirklich nötig"
>
> (partly garbled in the original; the gist is: agents block each other and deliver results nobody can use or see; at least small placeholders where really necessary)

## 2. Agent rules (mechanical consequences, not new owner decisions)

1. Section 1 outranks every summary, hand-over, PR text or earlier agent note. Append new dated owner statements; never edit existing quotes.
2. The owner named directions, not decisions (large/small models, several systems growing into one, direct implementation, harness and integration). Propose, test and record; do not lock an architecture without evidence and owner authority.
3. When a decision belongs to the owner, record it under section 3 and continue with a reversible, labelled default where safe.
4. Preserve the existing UI candidates and make results visible in a retained UI. Candidates identified in the review include V13 `mobile_dashboard.py` + `mobile_dashboard.html`, `managed_console.py` and `ui.py`. Which one is meant is not stated; do not delete or rewrite any of them until clarified.
5. Integrate in periodic passes. Every reused external code component records source, license, pinned commit and a test. Check weights and data licenses separately.
6. Open-source reuse is welcome when the license permits the intended use; inspiration from code is allowed.
7. Security is mandatory and broad, not only chat privacy. Minimum proposed scope: agent/CI privileges and approval independence; supply chain (pins, hashes, licenses); remote update channels to the phone; prompt injection from repo, PR and web text; poisoning via corrections or retrieval; model authority over its own weights/permissions/stop switch (stop state remains outside the model and durable); data at rest and in logs/telemetry/CI (no chat content); network allowlists and least-privilege tools; thermal/battery/RAM safety limits.
8. Alignment includes honest reporting. Use the RS1 status and evidence vocabulary, report failures and negative controls, and never claim "implemented" without the RS1 evidence chain.
9. Work independently inside RS1_CANONICAL §11 gates. Human approval is required for deployment, permission changes, publication and destructive or irreversible actions.
10. Follow the Flow rules in AGENTS.md: one integration slice, registered parallel sub-slices, visible results and no file collisions.
11. Cleanup remains proposal-only: nothing is deleted, renamed or force-pushed without owner approval.

## 3. Open owner decisions

- Project name: M1 vs RS1 is not finally settled by this document; do not rename files or branches.
- Which existing UI should be retained.
- Confirm or change the default active integration slice in STATUS.md.
- Whether the small harness/body model should be frequently active or whether a temporary shadow evaluator is sufficient.
- The original M1 conversation transcript is not present in this repository; do not reconstruct it from guesses.
