# RS1 — Review of the existing agent instructions (2026-12-11)

Why the Flow rules at the top of `AGENTS.md` exist.

**Read:** AGENTS.md (M1 and RS1 branches), RS1_CANONICAL, M1 contract / QA / open questions, RS1 recurrence audit, automation README and release-queue workflow, samples of V13 hand-over docs, V14 workplan and next-action files (pattern counts plus two newest checkpoints).
**Not read line by line:** about 620 KB of V13/V14 status text, V13 code docs, the external architecture review beyond its headings, and roughly 3,000 branches.

## Findings

1. **No clear delivery focus or visible acceptance.** Existing instructions encourage autonomy and evidence, but do not consistently require a user-visible, runnable outcome.
2. **V14 shows status sprawl.** The reviewed status files contain many dated checkpoints and repeated caveats; a high volume of activity coexisted with an unresolved P0 for ordinary turns.
3. **Agents collide.** The review found stacked PRs, duplicate PRs, branches far behind integration, shared files blocked by review comments, and branch-specific AGENTS.md files that disagree.
4. **Automation can make inert code cheap to add.** The release queue and broad write scopes may allow modules that are not connected to a real execution path to accumulate. This is an interpretation of the observed workflow, not a proven causal measurement.
5. **A useful UI exists outside main.** The review identified V13 candidates including mobile_dashboard, managed_console and ui.py; the owner has not selected which should be retained.

## Adaptation

Use one active integration slice with visible acceptance, permit registered parallel sub-slices in non-overlapping areas, mark placeholders, prevent collisions, keep one concise STATUS.md and BACKLOG.md, and limit infrastructure work to actual blockers. Existing research/evidence rules remain in force.
