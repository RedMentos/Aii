# RS1 — Cleanup plan (proposal only; nothing executed)

Inventory and findings are from the 2026-12-11 review. Recheck each item against the live repository before acting.

- `main` was reported to have no root `AGENTS.md` and a README containing only "# Aii".
- Root `AGENTS.md` differs between the M1 bootstrap and RS1 branches; project naming differs.
- The repository was reported to have roughly 3,012 remote branches, with large concentrations under codex, assistant, research-perception, core, qa, gpt6, boss and claude.
- V13/V14 status files contain extensive append-only checkpoint history.
- Five test files on `main` were reported to lack their corresponding modules there.

## Proposed steps (each requires owner approval where destructive or irreversible)

1. Bring the shared agent instructions and canonical RS1 direction to the integration branch by reviewed PR; add a short README pointer.
2. Settle M1/RS1 naming only after the owner decides; until then preserve both historical names and do not rename files or branches.
3. For branches, tag or otherwise preserve provenance before considering deletion; inspect merged status, age, open PRs and unique work individually. No bulk deletion.
4. If old V13/V14 status files are archived, preserve canon files and add a clear index; do not discard history.
5. Resolve orphan tests by either bringing their modules to the relevant branch or moving tests to the branch that owns the implementation.
6. Pin CI actions to immutable commit SHAs and pin package installs where practical.
7. Do not force-push, delete, rename, archive or migrate data without explicit owner approval.
