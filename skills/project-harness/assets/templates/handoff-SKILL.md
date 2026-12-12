---
name: handoff
description: Rewrite docs/HANDOFF.md to the current state and move finished work to docs/HISTORY.md. Use at the end of a session, after a merge, or when the user says "handoff", "update the handoff", /handoff.
---

# Handoff

`docs/HANDOFF.md` is a snapshot: what a fresh session needs to start work. `docs/HISTORY.md` is the log and reference. Rewrite HANDOFF; never append to it.

## Steps
1. Gather state (read-only):
   - `git status -sb`, `git branch --no-merged {{DEFAULT_BRANCH}}`, `git log --oneline -10 {{DEFAULT_BRANCH}}`
   - `gh pr list --state open` (skip if the repo has no GitHub remote; say so in the summary)
   - `ls logs/` for files with a delete-by date
   - whether the harness is still staged: `harness-staging/` exists, or CLAUDE.md says "staged" while `.claude/settings.json` exists (if staged, moving it is item 1 of Next; once moved, drop "staged, not active" from CLAUDE.md › Enforced and › Workflow, and if `.claude/settings.json` has a SessionStart hook, change the "Session start: read `docs/HANDOFF.md`" line to "`docs/HANDOFF.md` is loaded at session start by a hook")
2. Read the current `docs/HANDOFF.md`. For each item decide:
   - still true → keep, update the wording
   - finished or merged → move to `docs/HISTORY.md` in 1-3 lines under the right milestone section (PR number, what shipped, what was left)
   - a recipe, deploy steps or reference → HISTORY.md (its own section), and link it from HANDOFF by section name
3. Write HANDOFF.md with exactly these sections, under ~40 lines:
   - Header: date, the one-line rule ("current state only; rewrite with /handoff"), milestone order, what to read first.
   - `## Branches`: each unmerged branch or open PR, 1-2 lines: what it is, its state, risk or blocker.
   - `## Next`: at most 5 items, in order. Group related setup gaps into one item; anything beyond 5 goes to Open items.
   - `## Open items`: things with dates or owed by the user (deletions, quotas, pre-release privacy items).
   - `## Known bugs`: not yet in a plan.
   - `## Cleanup for the user`: only if something is owed.
4. Show the user the diff of both files (`git diff docs/HANDOFF.md docs/HISTORY.md`) in one short summary. Commit only if the user asks, or as part of the branch being merged.

## Keep out of HANDOFF
- Anything `git log` already knows: `{{DEFAULT_BRANCH}}`'s commit, merged PR lists.
- Rules (they live in CLAUDE.md) and agent costs.
- Personal data ({{PII_EXAMPLES}}). If it's needed, it goes in a gitignored file under `logs/`.
- Secrets, keys and tokens, ever.
