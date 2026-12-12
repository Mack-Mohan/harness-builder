---
name: project-harness
description: Design and generate a complete Claude Code agent harness for a new or existing project - CLAUDE.md, GOAL.md, subagents, settings.json hooks and permissions, recommended skills, plugins and MCP servers, design and brand docs, handoff/history docs, plans folder, CI and a checker script - by interviewing the user first, then writing every file and verifying it. Also audits an existing harness. Use whenever the user starts a new project with Claude Code, says "set up Claude for this repo", "create agents", "make a CLAUDE.md", "scaffold the harness", "bootstrap my AI workflow", "review/audit my agent setup", or asks which skills, plugins, MCP servers or agents a project should use, or how to organise agents, hooks, skills, design or memory for a project, even if they don't say "harness".
---

# Project harness

A harness is everything around the code that makes Claude work well in a repo: the instructions it reads, the agents it delegates to, the hooks that enforce rules, the skills it may use, and the docs that carry state between sessions. A good one is **small, enforced and single-sourced**: every rule lives in one file, the ones that matter are enforced by settings rather than prose, and each session starts with only what it needs.

Read `references/principles.md` before generating anything. It explains *why* each piece looks the way it does; the templates only make sense with it.

## Modes

- **New harness**: empty folder or a repo with no `.claude/` or CLAUDE.md. Go through every step.
- **Extend**: a harness exists and the user wants something added or changed (an agent, a hook, a catalog's tools, BRAND.md once a guide arrives). Run the checker first so you start from a known state. Read the files that own what's changing (principles › One source per rule) and keep their conventions, even where they differ from these templates. Change only what's asked; merge into `settings.json` and `.mcp.json` key by key, never overwrite them. If the change moves a rule, grep CLAUDE.md, AGENTS.md, agents and memory for the old wording. Re-run the checker and `test_hook.py`, and show the diff. If the existing harness wasn't made by this skill, don't convert it to these templates unless asked.
- **Audit**: the user asks to review their setup. Run `scripts/check_harness.py <repo>`, then work through `references/audit-checklist.md`. Report findings grouped as *breaks or misleads / files disagree / rules nothing enforces / small things*, each with file:line and the fix. Change nothing until the user picks which fixes to apply.

## Step 0: Can you write the harness?

Claude Code protects `.claude/` and `.mcp.json`: in some permission modes (headless, `dontAsk`, strict allowlists) writes there are refused even when other files can be written. Find out before promising anything:
- Don't write probe files (you may not be allowed to delete them). Write the first real file under `.claude/` (usually `settings.json`) when you reach Step 5; if that's refused, treat `.claude/` and `.mcp.json` as protected for the rest of the run.
- If it's refused and the user is present, ask them to allow writes to `.claude/` and `.mcp.json` for this session.
- If it stays refused, write those files to `harness-staging/dot-claude/…` and `harness-staging/dot-mcp.json`, with a `harness-staging/README.md` holding the exact move command, built from what was actually staged: `mkdir -p .claude && cp -R harness-staging/dot-claude/. .claude/`, then `&& cp harness-staging/dot-mcp.json .mcp.json` only if that file exists, then `&& rm -rf harness-staging`. Everything that describes enforcement (CLAUDE.md › Enforced, the hand-over) must say "staged, not active" until they're moved. The checker reads staged files and reports them as staged.

After the user moves staged files into place, CLAUDE.md › Enforced and HANDOFF still say "staged": the move instructions in `harness-staging/README.md` end with "then run `/handoff` and drop 'staged' from CLAUDE.md › Enforced" (the checker warns if it lingers).

**Commands this skill runs**: `git` (read-only: status, log, branch, remote, symbolic-ref, ls-files, hash-object), `gh api` (GET), `npm view`, `python3 <skill>/scripts/*.py` (vendor_skill.py calls `gh api` itself), and the project's own lint/typecheck/test commands in Step 6. Everything else (listing folders, reading JSON) is done with the Read, Glob and Grep tools. If running is refused, every verification that needs it is reported as **unverified**, never as passed.

**Headless or "just pick" runs**: where a step says to ask or wait for an OK (interview, recommendation table, plan), use the documented defaults and recommended rows, and list each one in the hand-over as "auto-approved, confirm". Product facts drafted this way are marked "(draft, unconfirmed)" in GOAL.md.

## Step 1: Look before asking

Inspect the repo so the interview only asks what you can't see. Reading under `~/.claude` is read-only; if the user doesn't want it read at all, skip those lines and pass `--no-home` to the checker.
- `git status`, `git log --oneline -5`, remote (`git remote -v`), default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`, else the current branch; never assume `main`). It fills `{{DEFAULT_BRANCH}}` in the handoff skill and CI. **No remote** → `gh` steps can't work and branch protection can't be checked: add "add a remote and protect the default branch" to HANDOFF › Next.
- manifests: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Gemfile`, `app.json`, etc. → stack, scripts for lint/test/typecheck/format
- existing `CLAUDE.md`, `AGENTS.md`, `.claude/`, `.mcp.json`, `.github/workflows/`, `.gitignore`, `.env*`
- **Day-one health**, so CI and the hook can pass on the first push (`references/ci-snippets.md` › Before you write CI): a lockfile, a lint config, at least one test, migrations config, dependencies installed (`node_modules/`, `.venv/`). Each one missing becomes a HANDOFF › Next item. Problems spotted in the code itself (a security hole, a broken Dockerfile, no `.dockerignore` next to a `COPY . .`) go to HANDOFF › Known bugs, not into the harness files.
- What the user already has, so the project doesn't duplicate it: skills listed in this session, `~/.claude/skills/`, `enabledPlugins` in `~/.claude/settings.json`, `~/.claude/plugins/installed_plugins.json` and `~/.claude/plugins/cache/` (no single file is complete: plugins also load from `--plugin-dir` and other marketplaces), and MCP servers whose tools are loaded in this session.
- the project type: web app, mobile, API/backend, or a mix (signals in `references/recommend.md` › 1). It decides which catalog you read later.

## Step 2: Interview

Use `references/interview.md`. Ask in at most five rounds with AskUserQuestion (max 4 questions each): three always, a design round when there's UI, and a brand-discovery round when a brand is wanted and none exists. If you can't ask, see Step 0 › Headless. Offer a recommended default first so the user can click through. Skip anything Step 1 already answered. Things that must be settled before writing:
1. What the product is, who it's for, the MVP and the **non-goals**.
2. Stack and the exact commands for lint, typecheck, test, run.
3. Team shape (solo / team), git flow (branch naming, PRs, who merges).
4. Sensitive data and risky operations (personal data, payments, prod DBs, deploys).
5. UI work? Design source of truth (Figma, brand guide, existing look, nothing)? Does the user want a brand? Run `references/design-brand.md`.
6. External services: CLI or MCP for each (see principles › Tools).
7. Other AI tools in use (Codex, Cursor, Copilot)? → AGENTS.md.

## Step 3: Recommend tools

Follow `references/recommend.md`: read `references/catalog/common.md` plus the catalog for each project type (`web-app.md`, `mobile.md`, `api-backend.md`), drop what the user already has, verify every candidate live (marketplace, `npm view`, `gh api`), and show one table of plugins, MCP servers, skills and agents with the job each does, its scope and cost. The user accepts or rejects rows. Never install anything without their OK.

## Step 4: Propose the plan

Before writing, show one compact tree of the files you will create (noting that `.claude/` and `.mcp.json` files go to `harness-staging/` if those paths turn out to be protected), one line each on what it holds, plus anything you will *not* create and why. Wait for the user's OK. This is cheap and catches wrong assumptions before 15 files exist.

## Step 5: Generate

Fill the templates in `assets/templates/`. `references/placeholders.md` says where every `{{NAME}}` comes from and what to write when the source is silent, and defines each `<!-- if: ... -->` condition (blocks are kept only when it holds; the markers are always removed). GitHub Actions expressions like `${{ github.ref }}` in `ci.yml` are not placeholders; keep them. Write real content, never leave a placeholder or "TODO: fill in" in a generated file: if a value is unknown, ask or drop the line.

| File | Template | Notes |
|---|---|---|
| `CLAUDE.md` | `CLAUDE.md` | Under ~80 lines. Commands, structure, rules, what's enforced, workflow, which tool owns which job. Points to other docs; never copies them. |
| `GOAL.md` | `GOAL.md` | Product, users, MVP, milestones, non-goals. |
| `docs/HANDOFF.md` | `HANDOFF.md` | Current state snapshot, ~40 lines. |
| `docs/HISTORY.md` | `HISTORY.md` | Finished work and reference, read by section. |
| `docs/plans/README.md` | `plans-README.md` | Plan format the planner writes. |
| `.claude/agents/*.md` | `agents/*.md` | Only the agents chosen in the interview. |
| `.claude/settings.json` | `settings.json` | Pre-commit hook, ask/allow permissions. Append the project's risky commands (DB push/reset, deploy, publish) to `permissions.ask`, and every real secret env file found in Step 1 to `permissions.deny` (`.env.example` stays readable). Merge with any existing file. |
| `.claude/skills/README.md` | `skills-README.md` | Vetting log for every vendored skill, plugin and MCP server. |
| `.claude/skills/handoff/SKILL.md` | `handoff-SKILL.md` | `/handoff` keeps HANDOFF current. |
| `.claude/skills/<name>/` (accepted skills) | - | `scripts/vendor_skill.py` (recommend.md › 6), then strip self-updaters and log it. |
| `.github/workflows/ci.yml` | `ci.yml` | Same checks as the hook, plus test and build. Setup steps, DB service and pinned action SHAs: `references/ci-snippets.md`. |
| `.gitignore` additions | `gitignore-additions` | `.env*`, `settings.local.json`, `logs/`, worktrees. |
| `DESIGN.md` (UI only) | `DESIGN.md` | Decided look; tokens; do's and don'ts. See `references/design-brand.md`. |
| `BRAND.md` (brand exists or wanted) | `BRAND.md` | Positioning, voice, words, colour roles, logo rules. Never invented: from a guide or the discovery round. |
| `AGENTS.md` (other AI tools in use) | `AGENTS.md` | Pitch, Stack, Commands, Structure, Rules and Design for every tool. CLAUDE.md's `agents-md` blocks then import it with `@AGENTS.md` and keep only Enforced, Workflow, Tools, Coding style and a short Design note. |
| `.mcp.json` (accepted MCP servers) | `mcp.json` | Exact versions; secrets as `${ENV_VAR}`. |
| `enabledPlugins` in `.claude/settings.json` | - | Accepted plugins, as `"<name>@claude-plugins-official": true`. |
| Extra hooks (accepted) | `references/catalog/common.md` › Hooks | SessionStart loads HANDOFF; Stop reminds about `/handoff`; optional format-after-edit. |
| Theme file (UI, only if the plan says so) | - | The one app file the harness may create or edit: token values from BRAND.md / the design source. Nothing else in app code. |

Copy `scripts/check_harness.py` into the repo only if the user asks (default: no; it runs from the skill folder).

**HANDOFF › Next** holds at most 5 items: day-one health gaps (lockfile, lint config, test setup, remote) are one grouped item, moving staged files is first if there are any, and anything beyond 5 goes to Open items.

### Choosing agents

Each subagent starts cold and re-reads its context (roughly 25-40k tokens per start on the project this came from; it varies), so an agent must earn its keep. Create one only for **large, recurring work with a clear boundary**. Read `references/principles.md › Agents` for the full reasoning. Typical roster, pick from it:

| Agent | When | Tools | Model |
|---|---|---|---|
| planner | features need a written plan before code | Read, Grep, Glob, Write (docs only) | strongest |
| `<domain>-dev` (one per real boundary: mobile, web, backend, data) | big build tasks from a plan | Read, Edit, Write, Bash, Grep, Glob, WebFetch, Monitor | mid |
| code-reviewer | team wants a second pass on diffs | Read, Grep, Glob | mid |
| security-reviewer | auth, personal data, payments, DB policies | Read, Grep, Glob | strongest |
| ui-designer | new screens / redesigns as comps | Read, Grep, Glob, Write, Bash | strongest |
| ui-reviewer | after UI changes | Read, Grep, Glob | mid |
| release | builds, store submissions, version bumps | Read, Grep, Glob, Bash | mid |

Limits, which win over the catalogs' "just pick" lists:
- **Solo**: at most 4 agents. Usually planner + one builder + one reviewer for the riskiest area; a UI reviewer is the fourth only if there's real UI work.
- **Team**: at most 5. Add a builder only per real boundary (separate folder and deploy), not per person.
- **ui-designer** only while the look is open *and* no human designer owns it *and* the limit allows it. When it doesn't fit (a solo project with planner, builder and two reviewers), the main session makes comps with the chosen design skill, and the planner tags comp tasks `[main]`. Drop ui-designer once DESIGN.md › Screens covers the app.
- **Code review**: the code-reviewer agent reviews before a PR; the `code-review` plugin reviews at PR time. Pick one. A team with human PR review usually needs neither.
- **release** only once there are store builds or multi-step deploys.

Every agent file must: say what to read and **what not to read**; state its write scope; for reviewers, read the diff from a file the main session saves (they have no shell); end its report with "what I skipped or didn't check". Coding-style rules the user wants inside agents go in one block copied identically into each builder; note in CLAUDE.md that they're copies.

## Step 6: Verify

Nothing generated is trusted until checked:
Scripts are in this skill's folder (the one holding this SKILL.md: under `~/.claude/skills/` or the plugin cache).
1. `python3 <skill>/scripts/check_harness.py <repo>`: fix every ERROR; explain or fix WARNs. It also checks staged files and prints the list of files it checked.
2. `python3 <skill>/scripts/test_hook.py <repo>` (finds staged settings by itself): checks the settings JSON, that the commit hook is gated by `if`, passes on the current tree, blocks with exit 2 when the check fails, and that SessionStart/Stop hooks run cleanly. Add `--skip-real` when dependencies aren't installed.
3. Commands (lint, typecheck, test): run them only if dependencies are installed. A check that fails on the existing code comes out of the hook (placeholders.md › Hook checks), or every commit, including the harness's own, is blocked. If dependencies aren't installed, keep it and add a HANDOFF item: "install, then run test_hook.py without --skip-real; fix or drop any check that fails". Never run anything that installs as a side effect (`npx <pkg>` that isn't installed, `uv run` without a synced env) just to prove a command exists; check it's declared in the manifest instead and mark it **unverified**.
4. Brand colours, if proposed: `python3 <skill>/scripts/contrast.py FG:BG ...` for every text/background pair in BRAND.md.
5. Re-read CLAUDE.md as a fresh session would: can it start work from CLAUDE.md + HANDOFF alone? Does every claim in `## Enforced` exist on disk?

## Step 7: Hand over

Report in a short list: files created, what each agent is for, the plugins, MCP servers and skills added (and the ones the user still has to install with `/plugin install`), which rules are enforced (hook / permission / CI) versus only written, anything staged or unverified, what you left out and why, and "next: see HANDOFF › Next" (that list is the one place the first steps live; don't restate it). Commit only if the user asks; if they do, use a `chore/harness` branch.

## Keep the harness healthy (tell the user)

- Changing a rule: edit the one file that owns it, grep for copies.
- After each merge or session: `/handoff`.
- Once a milestone: audit mode of this skill.
- New skill or MCP server: vet it (principles › Skills) and log it in `.claude/skills/README.md`.
