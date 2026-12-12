# Interview

Ask only what the repo didn't already answer. Each round is one AskUserQuestion call with **at most 4 questions**, recommended option first. At most five rounds: three always, a design round when there's UI, and a brand-discovery round only when the user wants a brand and has none. A catalog's "Interview additions" fill free slots in Rounds 2-3; when there's no room, use their defaults. Free text is fine for the product questions; offer a draft to correct instead of a blank question. Agents, plugins and MCP servers are not asked here: they come as one table in Step 3.

## Round 1: product and scope (feeds GOAL.md)
1. **What is it, for whom?** Draft a 2-line pitch from the repo name and README; ask the user to correct it.
2. **MVP**: the 3-6 things v1 must do (draft from README, routes and screens).
3. **Non-goals**: what it will *not* do, even if asked. The most valuable line in GOAL.md: the planner flags any request that hits one. Offer the catalog's candidates for this project type (multi-select).
4. **Milestones**: offer the default (below) adapted to the MVP; mark the active one.

## Round 2: shape of the work (feeds CLAUDE.md, settings, CI, catalogs)
1. **Project type** (confirm what Step 1 detected): web / mobile / API-backend / a mix, and any part that only comes in a later milestone (that catalog's rows go under "Left out", with the milestone named).
2. **Team and git flow**: solo or team; branch naming; who reviews and who merges.
3. **Commands**: confirm the lint / typecheck / test / run commands found in manifests; ask for any missing. They feed the hook and CI, so they must be exact.
4. **Other AI tools**: does anyone also use Codex, Cursor, Copilot or Gemini here? (→ AGENTS.md)

## Round 3: risk and preferences
1. **Sensitive data and risky operations** (multi-select): personal data, location (and whether it runs in the background), health, payments, children, shared or production databases, deploys, store submissions. Each becomes a rule, a permission `ask`, and a security-reviewer check; payments, health and location also make security review per change, not per milestone.
2. **Design source** (skip if no UI): Figma, a brand guide, the existing app's look, or nothing yet, and does the user want a brand? (→ Round 4)
3. **External services**: for each (DB, design tool, issue tracker, monitoring), CLI or MCP? Recommend CLI where a good one exists.
4. **Coding style**: any rules to enforce in builders ("smallest change, no new deps for a few lines")? They go into each builder as a copied block.

Plans before code is the default for features; ask only if the user pushes back.

## Round 4 (UI only): design and brand
Follow `references/design-brand.md` › 1, and if there's no brand but the user wants one, › 3 (personality, references, constraints, voice). If Figma is the source, ask for the file URL and the page names to record in DESIGN.md. Platform guidelines, usage constraints and dark mode use the defaults below unless the user has a view.

## Defaults when the user says "just pick" (or can't be asked)
Product facts drafted without the user are marked "(draft, unconfirmed)" in GOAL.md.
- **Milestones**: M0 harness and setup (active), M1 the first half of the MVP, M2 the rest, M3 first real users.
- **Non-goals**: none added without confirmation; GOAL.md says "None agreed yet: ask before adding scope."
- **Git**: `feat/<name>` and `fix/<name>`; PR per task. Solo: the author merges when CI is green. Team: one approval and green CI, the author merges.
- **Agents**: SKILL.md › Choosing agents › Limits, then the catalog's "just pick" line.
- **Plans** before code for features; small fixes inline.
- **Hook**: lint + typecheck before commit. **CI**: lint + typecheck + test (+ build for web) on PRs and the default branch.
- **Permissions**: ask for DB push/reset, deploy, publish, store submission, force push, `git add -A`; allow lint, typecheck, git read commands.
- **State**: HANDOFF + HISTORY + `/handoff`, with the SessionStart hook loading HANDOFF.
- **Design**: no brand work unless asked; DESIGN.md from platform defaults; dark mode follows the system setting, with the light theme designed first; WCAG 2.2 AA.
