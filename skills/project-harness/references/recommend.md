# Recommend: skills, plugins, MCP servers, agents, design

Run this between the interview and the plan. The output is one table the user accepts or rejects row by row. Nothing is installed without their OK.

## 1. Profile the project

Classify from what Step 1 found, then confirm in the interview. A repo can be more than one type (a full-stack app is web + API; an Expo app with its own backend is mobile + API).

| Type | Signals | Catalog |
|---|---|---|
| Web app | `next`, `react`, `vue`, `svelte`, `astro`, `nuxt`, `remix`, `vite` in package.json; `index.html`; Tailwind config | `catalog/web-app.md` |
| Mobile | `app.json` / `app.config.*` with `expo`; `react-native` in package.json; `*.xcodeproj`, `Package.swift`; `android/` with Gradle; `pubspec.yaml` | `catalog/mobile.md` |
| Backend-as-a-service | `@supabase/*`, `firebase`, `firebase-admin`, `supabase/` folder, `firestore.rules` | `catalog/api-backend.md` › Security checks and Enforcement only (row policies are the backend) |
| API / backend | `express`, `fastify`, `hono`, `@nestjs/*`; `fastapi`, `django`, `flask`; Go `net/http`, `gin`, `echo`; Rust `axum`, `actix`; Rails; `openapi.*`; `migrations/`, `prisma/`, `drizzle/`, `alembic/`; `Dockerfile` | `catalog/api-backend.md` |

A part that only arrives in a later milestone ("Supabase later"): read its catalog, but its rows go under "Left out" with the milestone named, not into the table.

Always read `catalog/common.md`. Then read **only** the catalogs for the types found. No match (CLI, library, data/ML, game): use `common.md` alone, say there is no catalog for this type yet, and search the marketplace yourself (step 3).

Also record the stage (new / existing), the team (solo / team), the risk (personal data, payments, health, children, location) and whether the user works with other AI tools too (Codex, Cursor, Copilot, Gemini) → AGENTS.md.

## 2. See what is already there

Don't recommend what the user already has, and don't add a second tool for a job that one already owns.
- Skills: the skills listed in this session, Glob `~/.claude/skills/*/SKILL.md`, and `.claude/skills/` in the repo.
- Plugins: the plugins loaded in this session, `enabledPlugins` in `~/.claude/settings.json` and `.claude/settings.json`, `~/.claude/plugins/installed_plugins.json`. No single file is complete.
- MCP servers: tools loaded in this session (`mcp__<server>__*`), `.mcp.json`, and `mcpServers` in `~/.claude.json` (Read it; don't print it, it can hold tokens).

**Already installed at user scope**: recommend it at project scope only if another Claude Code user on the project needs it; otherwise log it as "user scope, already installed" and don't add it to `enabledPlugins`.

## 3. Verify every candidate, live

Catalogs go stale. Before a row reaches the table, check it still exists and is maintained:
- Plugin: present in `~/.claude/plugins/marketplaces/claude-plugins-official/.claude-plugin/marketplace.json` (Grep for `"name": "X"`, or `jq '.plugins[] | select(.name=="X")'`). If the marketplace isn't cached, say it's unverified.
- **What the plugin actually does**: read its `.mcp.json`, `hooks/hooks.json` and any scripts its hooks run (the local marketplace copy, or `gh api repos/<owner>/<repo>/contents/<path>?ref=<sha>` at the SHA the marketplace pins). A plugin that starts an MCP server at `@latest`, downloads packages, or sends code to a service gets that said in its row, and a pinned alternative if one exists (for example a pinned `.mcp.json` entry instead of the plugin).
- npm MCP server: `npm view <pkg> version deprecated`. Deprecated or archived → drop it and say why. Pin the version you saw.
- GitHub skill repo: `gh api repos/<owner>/<repo> --jq '.archived, .pushed_at'`. Archived or untouched for over a year → say so.
- Remote MCP URL: only if the vendor documents it; don't guess URLs.

If you can't verify (no network), keep the row but mark it **unverified**.

## 4. Choose, with limits

- Every row must map to a job in this project's plan or workflow. "Nice to have" is not a job.
- **One owner per job**: one design skill, one browser tool, one docs-lookup tool. If two overlap, recommend one and say which you dropped.
- **Context budget**: every MCP server loads its tool list each session, and every skill and plugin adds its description. Aim for at most 4 MCP servers, **counting the ones plugins bring** (expo, figma, supabase, github, stripe… each start one), and 8 skills or plugins at project scope. Say the rough cost when it's high.
- **CLI first** when a good CLI exists (principles › Tools). MCP for live state with no CLI: browsers, design tools, simulators.
- **Scope**: project scope (`.mcp.json`, `enabledPlugins` in `.claude/settings.json`) for what every contributor needs; user scope for personal taste.
- **Third-party services** (hosted docs lookup, scanners, AI reviewers) send code or queries off the machine. Say so in the row; never recommend them for a repo the user marked confidential.
- **Paid**: say when a row needs a paid account or credits.

## 5. Show the table

One table, grouped by kind, recommended rows first:

Kinds: Plugin, MCP, Skill, CLI (no install, but named as the owner of a job), Agent, Hook.

| Kind | Item | Job in this project | How | Scope | Cost / note | Verified |
|---|---|---|---|---|---|---|
| Plugin | typescript-lsp | Type errors and go-to-definition while editing | `/plugin install typescript-lsp@claude-plugins-official` | project | small | yes, 2026-12-12 |
| MCP | Playwright `@playwright/mcp@0.0.87` | Check UI flows in a real browser | `.mcp.json` | project | ~20 tools per session | yes |
| Skill | web-design-guidelines (vercel-labs/agent-skills) | Rules ui-reviewer checks against | vendor at a commit | project | small | yes |
| Agent | ui-reviewer | Review after each UI change | `.claude/agents/` | project | ~30k tokens per run | - |

Then list in one line each what you **left out** and why (duplicate, deprecated, not needed yet).

Use AskUserQuestion (multiSelect) for the rows if there are more than a handful; otherwise let the user reply in text.

## 6. Apply what was accepted

- Plugins: add to `enabledPlugins` in `.claude/settings.json` as `"<name>@claude-plugins-official": true` so teammates get them; install with `/plugin install` (the user runs it, or you do with their OK). Log each in `.claude/skills/README.md` › Plugins with what pins it (the marketplace entry's `sha` if it has one, else its `version` and the date checked) and what its hooks do.
- MCP servers: write `.mcp.json` from `assets/templates/mcp.json` with pinned versions. Hosted servers use `{"type": "http", "url": "<vendor-documented URL>"}` instead of `command`/`args`; they have no version to pin, so record the date checked. A server that needs a secret gets `"env": {"API_TOKEN": "${API_TOKEN}"}`, a reference to the user's environment, never a literal value. Log each in the README's MCP table.
- Skills: vet (principles › Skills), then vendor with `python3 <skill>/scripts/vendor_skill.py <owner/repo> <path> .claude/skills/<name> [--ref <sha>]`. It pins the commit, checks every file's hash before writing, and lists lines that self-update or reach the network. Remove those by hand **after** it runs (the hash check is on the upstream file), and log source, commit and removals in `.claude/skills/README.md` (it prints the row). If `.claude/` is protected, vendor into `harness-staging/dot-claude/skills/<name>`.
- Picking among the user's own overlapping skills (several design skills, say): choose one per job, name it in CLAUDE.md › Tools, and list the others under "not for this project".
- Agents: the chosen ones, from `assets/templates/agents/`.
- Write which skill owns which job into CLAUDE.md (one line each) if there are more than three skills.
