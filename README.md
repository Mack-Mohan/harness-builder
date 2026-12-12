# harness-builder

A Claude Code skill that sets up the **harness** around your project: the instructions Claude reads, the subagents it hands work to, the hooks and permissions that enforce your rules, and the docs that carry state from one session to the next.

It interviews you first, shows you the plan, writes only what your project needs, and then checks what it wrote.

> A good harness is **small, enforced and single-sourced**: every rule lives in one file, the rules that matter are enforced by settings and CI rather than prose, and each session starts with only what it needs.

## What you get

**Recommendations for your stack.** It works out whether you're building a web app, a mobile app, an API, or a mix. It then recommends the plugins, MCP servers, skills and subagents that fit, each with the job it does, its scope and its context cost. Every entry is checked live (marketplace, `npm view`, GitHub) before it's shown, deprecated tools are filtered out, and nothing is installed without your OK.

**Design and brand handled.** It asks where your look comes from (Figma, a brand guide, an existing app, or nothing). It can run a short brand-discovery round and write BRAND.md and DESIGN.md, picks the design system for your platform, and sets up who designs and who reviews.

**The harness itself:**

| File | What it's for |
|---|---|
| `CLAUDE.md` | Under ~80 lines: commands, structure, rules, workflow. Points to other docs instead of copying them. |
| `GOAL.md` | Product, users, MVP, milestones and **non-goals** (the planner flags any request that hits one). |
| `docs/HANDOFF.md` | ~40-line snapshot of current state. Every session reads it first. |
| `docs/HISTORY.md` | Finished work and reference, read one section at a time. |
| `docs/plans/README.md` | The format the planner writes plans in. |
| `.claude/agents/*.md` | Only the subagents worth their start-up cost: planner, builders, reviewers, designer, release. |
| `.claude/settings.json` | Pre-commit lint + typecheck hook; `ask` for risky commands, `deny` for secrets. |
| `.claude/skills/handoff/` | `/handoff` rewrites HANDOFF and moves finished work to HISTORY. |
| `.claude/skills/README.md` | Where each vendored skill came from, at which commit, and what was left out. |
| `.github/workflows/ci.yml` | The same checks as the hook, so commits made outside Claude are checked too. |
| `DESIGN.md` | Only for projects with UI: the decided look, tokens, do's and don'ts. |
| `BRAND.md` | If you have a brand guide or want a brand: positioning, voice, words, colour roles, logo rules. |
| `AGENTS.md` | If you also use Codex, Cursor or Copilot: shared rules, imported by CLAUDE.md so they live in one place. |
| `.mcp.json` + `enabledPlugins` | The MCP servers and plugins you accepted, pinned. |

It also has an **audit mode** that reviews an existing harness: a script runs the mechanical checks (invalid settings, reviewers told to run `git diff` without a shell, tracked `.env` files, secrets in git, unpinned MCP servers, stale handoff branches, unfilled placeholders), then a checklist covers the rest.

## Install

**As a plugin** (recommended, easy to update):

```
/plugin marketplace add Mack-Mohan/harness-builder
/plugin install harness-builder@harness-builder
```

**As a personal skill**:

```bash
git clone https://github.com/Mack-Mohan/harness-builder
cp -R harness-builder/skills/project-harness ~/.claude/skills/
```

## Use

In the project folder, start Claude Code and say one of:

- "Set up a Claude harness for this repo"
- "Create agents and a CLAUDE.md for this project"
- "Audit my Claude setup"

If you installed it as a plugin, you can also invoke it directly with `/harness-builder:project-harness`.

What happens:

1. **Look**: it reads the repo (manifests, git, existing `.claude/`) so it only asks what it can't see.
2. **Interview**: up to three short rounds (plus one on design and brand if there's UI), each with a recommended default you can click through.
3. **Recommend**: one table of plugins, MCP servers, skills and agents for your stack; you keep the rows you want.
4. **Plan**: it shows the file tree it will write and waits for your OK.
5. **Generate**: it fills the templates with real values and leaves no placeholders behind.
6. **Verify**: it runs the checker, validates the JSON, pipe-tests the commit hook and runs your lint/test commands.
7. **Hand over**: it lists which rules are enforced (hook / permission / CI) and which are only written down.

It never commits unless you ask.

Run the checker on any repo yourself:

```bash
python3 skills/project-harness/scripts/check_harness.py /path/to/repo
```

## Why it looks this way

[`references/principles.md`](skills/project-harness/references/principles.md) explains each choice. Most of them came from a real harness going wrong first. In short:

- **Context is the budget.** CLAUDE.md is resent on every turn; MCP tool lists load every session; a subagent spends tens of thousands of tokens before it does anything.
- **One source per rule.** A rule written in two places drifts.
- **Enforce, don't just write.** A rule that must always hold belongs in a hook, a permission or CI.
- **Reviewers are read-only.** The main session saves the diff to a file for them.
- **Every agent report ends with what it skipped**, so you know what's still unverified.

## How it differs from `claude-code-setup`

The official [`claude-code-setup`](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/claude-code-setup) plugin also looks at a codebase and recommends automations. Use whichever fits; don't run both on one repo.

| | `claude-code-setup` | harness-builder |
|---|---|---|
| What it does | Recommends the top 1-2 hooks, subagents, skills, plugins and MCP servers | Recommends them **and writes the whole harness**, then verifies it |
| Changes files | No (read-only) | Yes, after you approve the plan |
| Asks you first | No | Yes: product, non-goals, team, risks, design and brand |
| Product scope | - | GOAL.md with non-goals the planner enforces |
| State between sessions | - | HANDOFF / HISTORY and a `/handoff` skill |
| Design and brand | Frontend skills only | Design source of truth, BRAND.md, design system per platform, designer and reviewer agents |
| Checks recommendations | Reference lists plus web search | Catalogs, each entry re-checked live (marketplace, `npm view`, GitHub), deprecated tools filtered out |
| Enforcement | Suggests hooks | Pre-commit hook, ask/deny permissions and matching CI, plus a report of what's enforced and what's only written |
| Audits | - | Audit mode plus `check_harness.py` |

Pick `claude-code-setup` for a quick list of ideas on a repo that's already set up. Pick harness-builder to set a project up end to end, or to audit an existing setup.

## Testing it

`tests/run_demo.sh <web|mobile|api>` runs the skill headless on a sample repo with a scripted user (Sonnet, $2 cap) and prints the result, the checker output and a list of every instruction the run found unclear. See [`tests/README.md`](tests/README.md).

## Layout

```
.claude-plugin/          plugin + marketplace manifests
tests/                   sample repos, personas, run_demo.sh
skills/project-harness/
  SKILL.md               the workflow
  references/            principles, interview, recommend, design-brand, audit checklist
    catalog/             common, web-app, mobile, api-backend
    placeholders.md      where every template value comes from
    ci-snippets.md       pinned CI setup per stack
  assets/templates/      every generated file
  scripts/
    check_harness.py     audit: claims vs reality, placeholders, secrets, pinning
    test_hook.py         pipe-tests the commit, SessionStart and Stop hooks
    contrast.py          WCAG contrast for brand palettes
    vendor_skill.py      vendors a skill from GitHub, pinned and hash-checked
```

## Limits

- Catalogs exist for web apps, mobile apps and APIs. Other project types (CLI, library, data/ML, games) get the common catalog plus a live marketplace search.
- Catalog entries were verified on 2026-12-12; the skill re-checks each one before recommending it.
- CI snippets exist for Node, Python (uv, pip) and Go; only Node and uv have been exercised in test runs.
- Tested headless on three sample repos; the interactive path (where you approve writes to `.claude/`) has only been checked by moving staged files into place.
- The commit hook catches `git commit` run through Claude's Bash tool, not commits made from other tools (CI covers those).
- In headless or locked-down sessions Claude Code refuses writes to `.claude/` and `.mcp.json`. The skill then stages those files in `harness-staging/` with the command to move them, and marks everything they enforce as "staged, not active".

## License

[MIT](LICENSE)
