<!-- if: agents-md -->
@AGENTS.md

# Claude Code in {{PROJECT_NAME}}

AGENTS.md (above) holds the product, commands, structure and rules{{AND_DESIGN}}. This file holds only what is specific to Claude Code: enforcement, agents and tools.
<!-- /if -->
<!-- if: not agents-md -->
# {{PROJECT_NAME}}

{{ONE_LINE_PITCH}}
{{PLATFORMS_AND_TEAM}}

**Read GOAL.md before planning or building any feature.** Anything listed under Non-goals needs explicit approval.
<!-- /if -->

<!-- if: sessionstart-hook and not staged -->
`docs/HANDOFF.md` (current state and next steps) is loaded at session start by a hook. Open a `docs/HISTORY.md` section only when the task needs it. Run `/handoff` at the end of a session and after each merge.
<!-- /if -->
<!-- if: not sessionstart-hook or staged -->
**Session start: read `docs/HANDOFF.md`** (current state and next steps). Open a `docs/HISTORY.md` section only when the task needs it. Run `/handoff` at the end of a session and after each merge.
<!-- /if -->

<!-- if: not agents-md -->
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
- `docs/plans/`: feature plans written by the planner
- `docs/HANDOFF.md` (current state) and `docs/HISTORY.md` (log and reference)

## Rules
{{DOMAIN_RULES}}
- Secrets only in `.env*` (gitignored) and {{SECRET_STORE}}. Never commit keys.
- Personal data ({{PII_EXAMPLES}}) stays out of git: `logs/` is gitignored.
- One feature per branch: `{{BRANCH_PATTERN}}`. Merge only with CI green.
- {{RISKY_ACTIONS}} always ask first; show the dry run and get the user's OK each time.
<!-- /if -->

## Enforced
{{ENFORCED_BULLETS}}
Everything else in these docs is a written rule only.

## Workflow
<!-- if: staged -->
The agents and `/handoff` below are staged in `harness-staging/` and not loaded until it's moved into place.
<!-- /if -->
1. New feature: planner writes `docs/plans/<feature>.md`; the user approves it before coding.
2. {{BUILDER_AGENTS}} build it from the plan. Small jobs are done inline: agents cost ~30k tokens to start.
3. Reviews: {{REVIEW_STEPS}}. Reviewer agents have no shell: save the diff to `logs/review-<task>.diff` and name it in the brief. Reviews read only the diff plus the code it touches; whole-repo sweeps only at a milestone's final review.
4. Briefs name exact files, line ranges and plan sections. Follow-ups go to the same agent via SendMessage.
<!-- if: not agents-md -->
5. {{MERGE_POLICY}}
<!-- /if -->
<!-- if: agents-md -->
5. Merging: AGENTS.md › Rules.
<!-- /if -->

## Tools
One owner per job; don't reach for a second tool for the same job.
{{TOOL_OWNERS}}

<!-- if: coding style -->
## Coding style
{{CODING_STYLE}} Builder agents carry a copy of this block; edit all copies together.
<!-- /if -->

<!-- if: ui and not agents-md -->
## Design
- `DESIGN.md` is the decided look{{BRAND_CLAUSE}}; {{PLATFORM_GUIDELINES}} is the platform check.
- When delegating UI work, name the DESIGN.md sections the agent needs.
- Project rules beat skill defaults: {{UI_DEVIATIONS}}.
<!-- /if -->
<!-- if: ui and agents-md -->
## Design
When delegating UI work, name the DESIGN.md sections the agent needs. Project rules beat skill defaults: {{UI_DEVIATIONS}}.
<!-- /if -->
