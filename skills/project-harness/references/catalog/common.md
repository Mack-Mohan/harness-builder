# Catalog: every project

Last verified: 2026-12-12. Re-verify each row before recommending it (`recommend.md` › 3).

## Plugins (claude-plugins-official)

| Plugin | Job | Recommend when |
|---|---|---|
| `<lang>-lsp`: `typescript-lsp`, `pyright-lsp`, `gopls-lsp`, `rust-analyzer-lsp`, `swift-lsp`, `kotlin-lsp`, `jdtls-lsp`, `ruby-lsp`, `php-lsp`, `csharp-lsp`, `clangd-lsp` | Type errors and code navigation while editing | Almost always, one per main language. Needs the language server installed locally. |
| `security-guidance` | Warnings on risky edits, diff security review | Any repo with auth, personal data or payments. Complements, doesn't replace, the security-reviewer agent. Say in its row what its hooks do (read its `hooks/hooks.json` and the scripts they call): on 2026-12-12 they ran on SessionStart (installs the Claude Agent SDK into its own virtualenv, a download), UserPromptSubmit, after edits, as an async review after `git commit`/`git push`, and an LLM diff review on Stop (tokens every turn). Keep it *and* a security-reviewer agent only when review is per change (payments, health, location); otherwise pick one. |
| `code-review` | Multi-agent review at PR time | Only when nobody reviews PRs and the user wants an automated PR pass. Never together with the code-reviewer agent (that one reviews *before* the PR). A team with human PR review usually needs neither. |
| `context7` | Current library docs lookup | Fast-moving frameworks. Sends queries to Upstash's hosted service; skip for confidential repos. One docs tool only. |
| `github` | GitHub MCP | Only if `gh` CLI can't be used. Prefer `gh` (CLI first). |
| `linear`, `atlassian`, `notion`, `slack`, `asana` | Issue tracker / docs / chat | The team lives in that tool and wants Claude to read or update it. |
| `hookify` | Turn "don't do X" corrections into hooks | Users who keep correcting the same behaviour. |
| `claude-md-management` | Keep CLAUDE.md lean over time | Optional; this skill's audit mode covers the same ground. |

Overlap: `claude-code-setup` also recommends automations. Don't run both on one repo; this skill also writes and verifies the files.

## Skills

| Skill | Source | Job |
|---|---|---|
| `claude-api` | anthropics/skills | Only if the project calls Claude or another LLM. |
| `mcp-builder` | anthropics/skills | Only if the project *is* an MCP server. |
| `skill-creator` | anthropics/skills | Only if the project ships its own skills. |

## Don't recommend

- `@modelcontextprotocol/server-postgres` (npm): archived and unmaintained. Use `psql` or the DB vendor's CLI or plugin.
- `@stripe/mcp` (npm): deprecated. Use the `stripe` plugin or Stripe's documented remote server.
- Any MCP server at `@latest`.
- Two tools for one job (two browser MCPs, two docs lookups, two design skills).

## Permission rules

Rules use permission-rule syntax with `*` as a wildcard: `Bash(git commit*)`, `Bash(git *)`, `Bash(vercel --prod*)`, `Read(./.env)`. The commit hook's `"if": "Bash(git commit*)"` uses the same syntax to decide when the hook runs. Keep rules to a command prefix plus `*`; don't try to match arguments in the middle of a command (connection strings, hosts), because a reordered command slips past. Guard production with separate credentials instead.

Rules match the start of the command, so a wrapper slips past: `Bash(alembic upgrade*)` doesn't catch `uv run alembic upgrade`, and `Bash(eas build*)` doesn't catch `npx eas build`. Add the wrapped forms the project actually uses (`uv run …`, `npx …`, `pnpm exec …`, `bunx …`) next to each risky command.

**The commit hook must not install.** `uv run` syncs the environment and `npx <pkg>` downloads a missing package. In the hook use `uv run --no-sync` (`--frozen` only stops lockfile updates; it still syncs the environment) or call `.venv/bin/<tool>`, and `npx --no-install`. If a check can't run on day one (no lint config: `next lint` and `expo lint` then prompt and hang), leave it out of the hook, keep it in CI, and add "restore lint in the hook" to HANDOFF.

## Hooks (beyond the pre-commit hook)

**SessionStart: load HANDOFF.** Replaces "read HANDOFF first" prose with enforcement. Its stdout goes into context, so keep HANDOFF ~40 lines. It's in the settings template (condition `sessionstart-hook`); CLAUDE.md then says HANDOFF is loaded at session start, unless the settings are staged.

**Stop: remind about /handoff** only when commits are newer than HANDOFF's last commit (silent while HANDOFF is uncommitted). It's in the settings template; drop it if the user declines.

**PostToolUse: format the edited file** (only if the formatter is fast and lint doesn't already fix formatting at commit):
```json
"PostToolUse": [{ "matcher": "Edit|Write", "hooks": [{ "type": "command",
  "command": "f=$(jq -r '.tool_input.file_path // empty'); [ -n \"$f\" ] && {{FORMAT_CMD}} \"$f\" >/dev/null 2>&1 || true" }] }]
```
`{{FORMAT_CMD}}` per stack: `npx prettier --write`, `ruff format`, `gofmt -w`, `rustfmt`, `swiftformat`, `ktlint -F`.

**Permission: don't stage secrets.** The settings template asks before `git add -A`, `git add --all` and exactly `git add .` (not `git add .*`, which would also catch `git add .github/…`), so a session stages named files.

## AGENTS.md (other AI tools)

If the user or contributors also use Codex, Cursor, Copilot or Gemini: put the shared content (pitch, commands, structure, rules) in `AGENTS.md` from `assets/templates/AGENTS.md`, and make CLAUDE.md start with `@AGENTS.md` followed by only the Claude-specific parts (agents, hooks, `/handoff`, skills). One source, two readers. If nobody uses other tools, don't create AGENTS.md.

## Performance budgets
Only the web catalog has numbers (Core Web Vitals). Mobile: "cold start under 2 s and no dropped frames while scrolling on the test device" if the user agrees. API: only budgets the user states (SLOs). Never invent one.

## Agents every type may want

| Agent | Add when |
|---|---|
| test-writer (builder template, `<domain>` = tests, write scope = test files only) | Tests lag behind code and the user wants them written in bulk. |
| docs-writer (builder template, write scope = `docs/`, README) | Public project or API with external users. |

Don't add both by default; most projects do tests inside the builder's task.
