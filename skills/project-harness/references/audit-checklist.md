# Audit checklist

Run `scripts/check_harness.py <repo>` first; it covers the mechanical checks. Then go through these by reading the files. For each finding: file:line, what breaks, the fix.

## Agents (`.claude/agents/*.md`)
- [ ] Each agent's instructions only ask for tools it has (a reviewer told to `git diff` with no Bash; an agent told to use Figma/browser MCP it can't see).
- [ ] Each names what to read *and* what not to read; reading lists are short.
- [ ] Write scope is stated; reviewers never edit.
- [ ] The planner's task tags cover every agent that should appear in a plan (e.g. a designer step before a builder for new screens).
- [ ] Builders don't push to shared DBs or deploy; they report dry runs.
- [ ] Reports end with "what I skipped / didn't check".
- [ ] Copied blocks (coding style) are identical across agents.
- [ ] Models fit the job.

## CLAUDE.md
- [ ] Under ~80 lines; points to docs instead of copying them.
- [ ] Tells a session to read HANDOFF first.
- [ ] Every command listed exists and works.
- [ ] Every tool or service it promises (an MCP server, a CLI) is actually configured.
- [ ] Rules are testable statements, not vibes.
- [ ] Known deviations from skill defaults are listed.

## Consistency across files
- [ ] No rule stated differently in two files (CLAUDE.md vs guides vs agent files vs memory).
- [ ] Workflow steps agree (e.g. how many review agents after a UI change).
- [ ] Skills README matches what's actually on disk (scripts said "left out" but present, or vice versa).
- [ ] Memory files don't contradict current docs; links in memory point at sections that still exist.

## Enforcement
- [ ] Pre-commit hook exists, is valid JSON, and its command passes on a clean tree and blocks on failure.
- [ ] Destructive/outward commands are in `permissions.ask`.
- [ ] CI runs the same checks as the hook.
- [ ] Enabled plugins are installed and don't duplicate vendored skills.
- [ ] MCP servers are pinned to versions.

## Tools (plugins, MCP, skills)
- [ ] Every enabled plugin, MCP server and skill maps to a job in this project; no two own the same job (two browser tools, two design skills, two docs lookups).
- [ ] Nothing deprecated or archived (re-check with `references/recommend.md` › 3).
- [ ] DB MCP servers are read-only and scoped to a dev project at the server.
- [ ] Third-party services that receive code or queries are acceptable for this repo.
- [ ] Project-scope tools (`.mcp.json`, `enabledPlugins`) are what every contributor needs; personal taste is at user scope.

## Design and brand
- [ ] One owner each: BRAND.md (voice, words), DESIGN.md (look), theme file (token values). DESIGN.md doesn't copy token values.
- [ ] BRAND.md values come from a guide or the user, not invented; its source is named.
- [ ] ui-reviewer cites the platform guidelines named in CLAUDE.md and checks BRAND.md voice in copy.
- [ ] AGENTS.md, if present, is imported by CLAUDE.md and holds the shared rules only once.

## State docs
- [ ] HANDOFF is current: branches and PRs match `git branch --no-merged` and `gh pr list`; nothing in it is already merged.
- [ ] HANDOFF has no `main` commit hash, rules, or personal data.
- [ ] HISTORY has no stale "in progress" / "don't commit" instructions.
- [ ] Dated open items (files to delete by X) are still listed.

## Hygiene
- [ ] Leftover worktrees and merged local branches (`git worktree list`, `git branch --merged main`).
- [ ] No secrets or personal data in tracked files (UDIDs, emails, phone numbers, keys).
- [ ] `.gitignore` covers `.env*`, `.claude/settings.local.json`, `logs/`, `.claude/worktrees/`.
