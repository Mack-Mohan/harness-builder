# {{PROJECT_NAME}}

{{ONE_LINE_PITCH}}

Instructions for every AI coding tool in this repo. Claude Code reads this through `CLAUDE.md` (`@AGENTS.md`), which adds Claude-only parts; edit shared rules here, not there.

Read `GOAL.md` before planning a feature: anything under Non-goals needs explicit approval. Current state and next steps: `docs/HANDOFF.md`.

## Stack
{{STACK_BULLETS}}

## Commands
- `{{LINT_CMD}}` and `{{TYPECHECK_CMD}}`: must pass before commit
- `{{TEST_CMD}}`: tests
- `{{RUN_CMD}}`: run locally
{{EXTRA_COMMANDS}}
<!-- if: fast-moving framework APIs -->
- {{FRAMEWORK}} APIs change between versions: before using one, read the docs for the pinned version ({{DOCS_URL}}). Never answer from memory.
<!-- /if -->

## Structure
{{STRUCTURE_BULLETS}}
- `docs/plans/`: feature plans; `docs/HANDOFF.md` (current state); `docs/HISTORY.md` (log and reference)

## Rules
{{DOMAIN_RULES}}
- Secrets only in `.env*` (gitignored) and {{SECRET_STORE}}. Never commit keys.
- Personal data ({{PII_EXAMPLES}}) stays out of git: `logs/` is gitignored.
- One feature per branch: `{{BRANCH_PATTERN}}`. {{MERGE_POLICY}}
- {{RISKY_ACTIONS}}: ask the user first, every time.

<!-- if: ui -->
## Design
`DESIGN.md` is the decided look{{BRAND_CLAUSE}}; {{PLATFORM_GUIDELINES}} is the platform check.
<!-- /if -->
