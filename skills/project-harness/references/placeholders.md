# Placeholders and conditions

Every `{{NAME}}` in `assets/templates/`, where its value comes from, and what to write when the source is silent. A placeholder that can't be filled is a question to ask or a line to drop, never "TODO". `${{ ... }}` in workflow files is GitHub Actions syntax, not a placeholder.

## Conditions

Blocks `<!-- if: X -->` … `<!-- /if -->` are kept only when X holds, and the markers are removed either way. `not X`, `X and Y` and `X or Y` are allowed (`not` binds tightest). Blocks can nest.

| Condition | Holds when |
|---|---|
| `ui` | The project has screens (web, mobile, desktop). |
| `mobile` | Project type includes mobile. |
| `db` | The project has **configured** migrations (`alembic.ini` plus `alembic/versions/*.py`, `prisma/migrations/`, `supabase/migrations/`, Rails `db/migrate/`). An empty or stub folder doesn't count: leave the DB parts out and add them to HANDOFF. |
| `agents-md` | Someone also uses Codex, Cursor, Copilot or Gemini (interview). |
| `sessionstart-hook` | The user accepted the SessionStart hook that loads HANDOFF. |
| `coding style` | The user named style rules to enforce in builders. |
| `brand` | BRAND.md is written in this run. |
| `staged` | `.claude/` or `.mcp.json` couldn't be written and the files are in `harness-staging/` (Step 0). |
| `fast-moving framework APIs` | The main framework had breaking API changes in the last 12 months or ships a major yearly: Next, Nuxt, Expo, React Native, SwiftUI, Svelte/SvelteKit, Astro. Not for slow-moving ones (Express, Django, FastAPI, SQLAlchemy 2.x, Rails, Go stdlib). |
| `logo` | BRAND.md has logo rules (a guide exists, or a wordmark was decided). |

## Product (GOAL.md, CLAUDE.md, AGENTS.md)

| Placeholder | Source | If the source is silent |
|---|---|---|
| `PROJECT_NAME` | manifest `name`, README title | Repo folder name, title-cased. |
| `ONE_LINE_PITCH`, `PITCH_PARAGRAPH` | README, interview round 1 | Draft from README and code; mark it "(draft, unconfirmed)" in GOAL.md. |
| `PLATFORMS_AND_TEAM` | interview | "Platforms: X. Team: solo / N people." |
| `USERS` | interview | Draft from the pitch; mark as draft. |
| `MVP_NUMBERED` | interview | Draft 3-6 items from README and existing routes/screens; mark as draft. |
| `MILESTONES`, `MILESTONE_ORDER` | interview | M0 harness + setup (active), M1 = first half of the MVP, M2 = the rest, M3 = first real users. Mark as draft. |
| `NON_GOALS` | interview | Offer the catalog's candidates; keep only the ones the user confirms. If none confirmed, write "None agreed yet: ask before adding scope." |
| `SUCCESS_CHECKS` | interview | One testable line per MVP item, plus the catalog's performance budget if it has one. Never invent numbers. |

## Stack and commands

| Placeholder | Source | If silent |
|---|---|---|
| `STACK_BULLETS` | manifests | One bullet per layer with the pinned version. |
| `LINT_CMD`, `TYPECHECK_CMD`, `TEST_CMD`, `RUN_CMD` | manifest scripts, README | Ask. Never invent a command. If one doesn't exist (no typecheck in plain JS), drop the line and the hook part. uv projects: `uv run --no-sync <tool>`. The settings template allows these exact commands only (no trailing `*`, so `--fix` variants still ask). |
| `EXTRA_COMMANDS` | manifest scripts (build, format, migrate) | Drop. |
| `INSTALL_CMD` | framework, then lockfile | Expo: `npx expo install <pkg>` (SDK-compatible versions). Else the package manager's add command: `npm install <pkg>`, `pnpm add`, `yarn add`, `uv add`, `go get`. |
| `FRAMEWORK`, `DOCS_URL` | manifests | The versioned docs URL if the framework has one; if not (Next.js), the docs URL plus "check the upgrade guide for differences from the pinned version". |
| `DEFAULT_BRANCH` | `git symbolic-ref --short refs/remotes/origin/HEAD` | The current branch; if no remote, add "add a remote and branch protection" to HANDOFF › Next. |
| `SETUP_STEPS`, `PRE_TEST_STEPS`, `EXTRA_CI_STEPS`, `JOB_ENV`, `CHECKOUT_REF`, `BUILD_CLAUSE` | `references/ci-snippets.md` | Each placeholder sits alone on a line at column 0: replace the whole line with the snippet *including its own indentation*, or delete the line. `BUILD_CLAUSE` = " and build" when there's a build step. |
| `SERVICES_BLOCK` | `references/ci-snippets.md` › Database service, when `db` holds | Remove the line entirely. |
| `STRUCTURE_BULLETS` | `ls` of the top two levels | Only folders a newcomer needs; one line each. |

## Rules and enforcement

| Placeholder | Source | If silent |
|---|---|---|
| `DOMAIN_RULES` | interview risks + catalog › Security | Testable statements only ("every route checks org membership"), 3-8 lines. |
| `PII_EXAMPLES` | interview, project type | Web/API: "names, emails, addresses". Mobile: add "device IDs, location". Never mobile wording in a non-mobile repo. |
| `SECRET_STORE` | host (Vercel env, Render env, EAS secrets, GitHub secrets) | "the host's secret store". |
| `BRANCH_PATTERN` | interview, `git branch -a` | `feat/<name>`, `fix/<name>`. |
| `RISKY_ACTIONS` | catalog › Enforcement | The ask-list in words: "DB push/reset, deploys, store submissions". |
| settings.json `enabledPlugins` (literal `{}` in the template) | accepted plugin rows | Fill it with `"<name>@claude-plugins-official": true` per accepted plugin; leave `{}` if none. |
| Hook checks (settings.json `{ {{LINT_CMD}} && {{TYPECHECK_CMD}}; }`) | Step 6 | Keep only checks that pass on the current code, or that can't run yet because dependencies aren't installed. A check that fails on existing code, or has no config (lint), comes out of the hook, its `allow` entry, CI and CLAUDE.md › Commands' "must pass" line, with a HANDOFF item to restore it. No checks left: drop the commit hook and say so in › Enforced. |
| `MERGE_POLICY` | interview | Solo: "Merge your own PR once CI is green." Team: "PRs need one approval and green CI; the author merges." |
| `ENFORCED_BULLETS` | what was actually written to `.claude/settings.json` and CI | One bullet each, e.g. "Commit blocked unless lint + typecheck pass (hook)". If staged, list them anyway, each ending "(staged, not active)". With no remote, CI's bullet ends "(not active: no remote yet)". |
| `TOOL_OWNERS` | the accepted recommendation table | One line per job: "Browser checks: Playwright MCP (main session only)". |
| `HARNESS_BRANCH_LINE` | Step 7 | "Harness files uncommitted; commit on `chore/harness` when the user asks." |

## Agents

| Placeholder | Source | If silent |
|---|---|---|
| `DOMAIN`, `DOMAIN_SCOPE` | project type | `web`, "pages, components and server actions under app/". |
| `DOCS_RULE` | `fast-moving framework APIs` | "Before using a {{FRAMEWORK}} API, read the docs for the pinned version." Else drop. |
| `READING_LIST`, `NOT_READ` | structure + DESIGN.md sections | Read: CLAUDE.md, the plan section, the files named in the brief. Not: skills, GOAL.md, other domains' code. |
| `DOMAIN_CHECKLIST` | catalog › UI / Security / Testing | 3-6 checks the builder runs before reporting. |
| `TEST_CLAUSE` | test command exists | ", and `{{TEST_CMD}}` for the code you touched". Else drop. |
| `CODING_STYLE`, `CODING_STYLE_BLOCK` | interview | Drop the block. |
| `AGENT_TAGS` | the chosen agents | `[web-dev]`, `[api-dev]`, `[main]` (main session: MCP or user steps). |
| `DESIGNER_STEP` | ui-designer chosen, or comps made inline | ui-designer: " New screens get a `[ui-designer]` comp task before the build task." Inline: " New screens get a `[main]` comp task (main session, with <design skill>) before the build task." Else empty. |
| `BUILDER_AGENTS`, `REVIEW_STEPS` | the chosen agents | e.g. "web-dev"; "ui-reviewer after UI changes; security-reviewer per milestone over auth/data work". |
| `EDGE_CASES` | catalog | Web: "empty lists, slow network, double submit". API: "other org's IDs, pagination ends, retries". |
| `SENSITIVE_AREAS`, `SECURITY_CHECKS` | catalog › Security checks for each project type | Never empty: use the catalog's list. |
| `SECURITY_CADENCE` | risk level | Payments/health/location: "on every change to auth, data access or payments, before merge". Otherwise: "once per milestone over its auth and data work, before merging". |
| `PLATFORM_GUIDELINES`, `GUIDELINE_READING` | design-brand.md › 4 | Vendored skill: "Read `<file>` (sections X, Y); cite `file › Heading`." None vendored: "Use your knowledge of <guidelines>; cite the guideline by name and section." |
| `A11Y_CHECKS` | platform | Web: "keyboard paths, focus states, labels, contrast, reduced motion". Mobile: "dynamic type, screen-reader labels, safe areas, 44pt/48dp targets". Add "dark mode" only if DESIGN.md says dark mode is in scope (the interview default, "follow the system", puts it in scope). |
| `USAGE_CHECK`, `USAGE_CONSTRAINTS` | interview round 4 | "Works at 320px and with keyboard only" (web); "one-handed use" (mobile). |
| `VIEWPORT`, `DESIGN_SKILLS` | platform; accepted design skill | 390x844 (phone), 1280x800 (web). |
| `NOT_READ_DOCS` | `ui` | UI: ", DESIGN.md or UI docs". No UI: empty. |
| `CLIENT_KEYS_CLAUSE` | project type | Web/mobile: "; privileged keys never ship to the client or app bundle". API only: "; keys only from the secret store". |
| `INJECTION_KINDS` | stack | Web: "dynamic SQL, shell, HTML". API: "dynamic SQL, shell, template, header". Mobile: "deep-link parameters, WebView JS". |
| `AND_DESIGN` | `ui` | " and design". No UI: empty. |
| `RELEASE_SCOPE`, `RELEASE_CMDS` | catalog › Release | Web: "production deploys"; mobile: "store and test-channel builds"; API: "deploys and production migrations". |

## Design and brand

| Placeholder | Source | If silent |
|---|---|---|
| `THEME_FILE` | the existing theme / CSS variables file | Create it only if the user approved it in the plan; it's the one app file the harness may write. |
| `TOKEN_ROLES` | theme file, BRAND.md | Token name + role, never values. |
| `DESIGN_SOURCE` | design-brand.md › 1 | Figma: file URL and page names; unknown (headless) → "Figma file: URL to be added" plus a HANDOFF Open item. Guide: path and date. Else "Platform defaults ({{PLATFORM_GUIDELINES}}), decided <date>". |
| `SCREEN_SECTIONS` | screens that exist | One `### <Screen>` per existing screen; none yet → "None yet: add one section per screen as it's designed, so briefs can name it." |
| `VISUAL_WORLD`, `DOS_DONTS`, `UI_DEVIATIONS` | design-brand.md | Platform defaults; deviations "none yet". |
| `BRAND_CLAUSE` | BRAND.md exists | " and `BRAND.md` is the voice and brand". Else empty. |
| `BRAND_SOURCE` | the guide's path and date, or "discovery round, <date>; colours proposed" | - |
| `COLOUR_ROLES` format | - | One bullet per role: "Primary `#2F6B4F`: main actions. White text on it 6.3:1." |
| `POSITIONING`, `AUDIENCE`, `VOICE_PAIRS`, `VOICE_RULES`, `WORDS_USE`, `WORDS_AVOID`, `NAME_SPELLING`, `COLOUR_ROLES`, `TYPOGRAPHY`, `LOGO_RULES`, `IMAGERY` | the guide, or the discovery round | Drop the line. Proposed values are labelled "proposed" and contrast-checked with `scripts/contrast.py`. |

## Tools and docs

| Placeholder | Source |
|---|---|
| `SERVER_NAME`, `PACKAGE`, `EXACT_VERSION` | the accepted MCP rows (`npm view <pkg> version`) |
| `SKILL_ROWS`, `PLUGIN_ROWS`, `MCP_ROWS` | the accepted recommendation rows; none → a single row "\| none \| - \| - \| - \| - \|" so the table stays |
| `DATE`, `FIRST_NEXT_STEP`, `DEV_SETUP` | today; Step 7's first step; README setup lines |
