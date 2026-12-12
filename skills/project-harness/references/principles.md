# Harness principles

Why each part of the harness looks the way it does. Most of these came from a real project's harness going wrong first.

## Contents
1. Context is the budget
2. One source per rule
3. Enforce, don't just write
4. Agents
5. Reviewers
6. State between sessions: HANDOFF, HISTORY, memory
7. Skills
8. Tools: CLI, MCP, tunnels
9. Safety and privacy
10. Project rules beat skill defaults

## 1. Context is the budget
Every session resends CLAUDE.md, tool definitions and skill descriptions on every turn. The API caches the unchanged prefix, so stable files are cheap and churning ones are expensive:
- Keep CLAUDE.md short (aim under ~80 lines) and stable. Editing it mid-session breaks the cache for everything after it.
- Point to long docs ("read `docs/X.md` before Y") instead of inlining them, and tell readers which *section* to open.
- Every MCP server's tool list loads every session whether used or not. Add servers only when they earn it.
- Images are expensive (a full phone screenshot is ~8k tokens). Agents should check visual work with one reduced contact sheet, not a screenshot per state.

## 2. One source per rule
A rule written in two places drifts. In the reviewed project, "verify on the phone in Expo Go" survived in a guide after CLAUDE.md had moved to dev builds, and a memory told every agent to read a design skill after the agent files had been slimmed to forbid it.
- Each rule has one owner file. Others link to it by name and section.
- Rules → CLAUDE.md (or AGENTS.md when other AI tools share the repo, imported by CLAUDE.md). Product scope → GOAL.md. Current state → HANDOFF.md. Look → DESIGN.md. Voice and brand → BRAND.md. Which plugin/MCP/skill owns which job → CLAUDE.md, one line each. Skill provenance → `.claude/skills/README.md`. Which skill does which job → a skills guide, if the project has many skills.
- When a block must be copied (a coding-style block inside each builder agent, because agents don't read skills), say so in CLAUDE.md and edit all copies together.
- When a fact changes, grep docs *and* memory for the old value.

## 3. Enforce, don't just write
Prose rules are forgotten under load. Anything that must always hold belongs in settings or CI:
- **Pre-commit hook** (PreToolUse on Bash, `"if": "Bash(git commit*)"`): run lint/typecheck; exit 2 with a message on stderr to block. Keep it fast (under ~60 s) or people disable it.
- **Permissions**: `ask` for anything destructive or outward-facing (DB push/reset, deploys, publishing, force push); `allow` for read-only commands run dozens of times a day (lint, typecheck, `git diff/log/status`) to cut prompts; `deny` for things that should never happen (reading `.env`, `rm -rf` on the repo root).
- **CI** runs the same checks as the hook, so a commit made outside Claude is still checked.
- In the handover, say which rules are enforced and which are only written.

## 4. Agents
- **They start cold.** Each spawn re-reads its system prompt, CLAUDE.md and whatever it opens: on the project this skill came from, roughly 25-40k tokens before doing anything (it grows with CLAUDE.md, tool definitions and the agent's reading list; measure your own with `/context` in a subagent). Use them for big build tasks and independent reviews; do small jobs inline.
- **Follow-ups go to the same agent** (SendMessage) so it keeps its context; a new spawn pays the start cost again.
- **Lean reading lists.** Each agent file names exactly what to read (files, sections, skill rules) and what not to read. Giving every agent every skill made each start expensive and the output no better.
- **Briefs name exact files and line ranges**, the plan section, and the DESIGN.md sections. Agents can't see the conversation.
- **Write scope** in every agent: planners write only `docs/`, designers only `docs/design/`, reviewers nothing.
- **Agents with an explicit `tools:` list have no MCP tools** (Figma, browser, DB MCP); only an agent that leaves `tools:` out inherits them, along with every other tool. The templates list tools, so steps needing MCP belong to the main session; say so in the agent file so it doesn't try.
- **Model choice**: the strongest model where judgment dominates (planning, security, design); a mid model for building and routine review.
- **Every report ends** with one line on what it skipped or didn't check, and any risk. That line is how the main session knows what's still unverified.
- **Builders don't push or deploy.** They report the dry run; the main session acts after the user approves.

## 5. Reviewers
- Reviewers are read-only (Read, Grep, Glob). That means **no shell, so no `git diff`**. The main session saves the diff to a gitignored file (`logs/review-<task>.diff`) and names it in the brief. Don't give reviewers Bash to fix this; read-only is the point.
- Scope: the diff plus the code it touches. Whole-repo sweeps only at a milestone's final review.
- Output: file:line, issue, fix, most severe first. Don't re-report items already accepted in the plan.
- One review agent per kind of change is enough. Extra review passes can be inline steps for the main session.

## 6. State between sessions
- **HANDOFF.md is a snapshot**: branches/PRs and their state, next steps (≤5), blockers, dated open items, known bugs. Rewrite it; never append. ~40 lines. CLAUDE.md tells every session to read it first.
- **HISTORY.md is the log and the reference**: finished work (PR number, what shipped, what was left), recipes, deploy steps, test tools. Read by section only.
- **Keep out of HANDOFF** what git already knows (main's commit goes stale on the next merge), rules, and personal data.
- A `/handoff` skill does the rewrite, so it actually happens at session end and after merges.
- **Memory** (`~/.claude/projects/<slug>/memory/`) is for things not in the repo: the user's preferences, corrections, decisions and their reasons. Don't duplicate CLAUDE.md or code facts there. Memory that names a file or a flag goes stale; re-check it before acting on it.

## 7. Skills
- Vet before installing: read SKILL.md and every script. Leave out anything that phones home, self-updates, downloads unreviewed binaries, or needs paid credits. Record the source, commit and what was left out in `.claude/skills/README.md`.
- Pin: vendor a reviewed copy at a known commit rather than enabling a plugin that tracks latest. Don't enable a plugin that duplicates a vendored skill.
- One job per skill. Write down which skill owns which job, and which skills must not be used for this project (for example web-only UI kits in a mobile app).
- Naming a skill in a brief isn't using it: tell the agent which file and section to read, which script to run.
- Say so when a skill ran cut down (missing script, no network, not signed in).

## 8. Tools: CLI, MCP, tunnels
- **CLI first** when a good one exists (git, gh, supabase, aws, gcloud, xcrun). Output only costs context when called, subagents with Bash can use it, and permissions can gate the dangerous subcommands.
- **MCP** when there's no good CLI or the job needs live state: browsers, design tools, desktop apps. If a DB MCP is used, make it read-only and scoped to the dev project at the server, not just by instruction.
- **Tunnels** (exposing a local MCP server to the internet) only when the client runs elsewhere (a cloud agent, web chat) and must reach the local machine. Otherwise they only add an attack surface.
- **Pin MCP server versions** (`pkg@1.2.3`, not `@latest`); `@latest` runs whatever was published this morning.

## 9. Safety and privacy
- Secrets only in gitignored `.env*` and the platform's secret store. The app/client gets only publishable keys.
- Personal data (device IDs, real names, emails, phone numbers) stays out of git. Put it in a gitignored `logs/` file and link to it. Removing it later doesn't remove it from history.
- Sensitive-data rules (who can see what, for how long) go in CLAUDE.md as testable statements, and every DB change ships with a policy test.
- A security review runs once per milestone over its auth/data work, before pushing to a shared DB or merging.
- Outward-facing actions (push to a shared DB, deploy, publish, send) need the user's OK each time; approval for one doesn't extend to the next.

## 10. Project rules beat skill defaults
Skills carry generic defaults (44pt targets, swipe-back on, web-centric patterns). Write the known deviations in CLAUDE.md ("project rules win: ...") so agents don't "fix" them back.
