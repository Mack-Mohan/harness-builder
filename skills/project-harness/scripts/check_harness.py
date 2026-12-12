#!/usr/bin/env python3
"""Mechanical checks of a Claude Code project harness. Read-only.

Usage: python3 check_harness.py [repo] [--no-home]   (default: current directory)
  --no-home   don't read anything under ~ (~/.claude, ~/.claude.json)
Prints ERROR / WARN / INFO lines with file:line where possible. Exit 1 if any ERROR.

If .claude/ or .mcp.json couldn't be written and the files were staged in
harness-staging/dot-claude/ and harness-staging/dot-mcp.json, those are checked
instead and reported as staged (not active).
"""
import json
import os
import re
import subprocess
import sys

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
repo = os.path.abspath(_args[0] if _args else ".")
NO_HOME = "--no-home" in sys.argv
checked = []
findings = []
staged_used = set()
STAGING = {".claude/": "harness-staging/dot-claude/", ".mcp.json": "harness-staging/dot-mcp.json"}


def add(level, where, msg):
    findings.append((level, where, msg))


def _read_exact(rel):
    try:
        with open(os.path.join(repo, rel), encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return None


def staged_path(rel):
    for live, staged in STAGING.items():
        if rel == live or rel.startswith(live):
            return staged + rel[len(live):]
    return None


def read(rel):
    text = _read_exact(rel)
    if text is not None and rel not in checked:
        checked.append(rel)
    if text is None and staged_path(rel):
        text = _read_exact(staged_path(rel))
        if text is not None:
            staged_used.add(rel)
            if rel not in checked:
                checked.append(rel)
    return text


def exists(rel):
    if os.path.exists(os.path.join(repo, rel)):
        return True
    sp = staged_path(rel)
    return bool(sp and os.path.exists(os.path.join(repo, sp)))


def listdir(rel):
    for p in (rel, staged_path(rel + "/")):
        if p and os.path.isdir(os.path.join(repo, p)):
            return sorted(os.listdir(os.path.join(repo, p)))
    return []


def git(*args):
    try:
        return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        return None, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, m.group(2)


def lineno(text, pos):
    return text.count("\n", 0, pos) + 1


# ---------- instruction files ----------
claude = read("CLAUDE.md")
agents_md = read("AGENTS.md")
instructions = (claude or "") + "\n" + (agents_md or "")
if claude is None:
    add("ERROR", "CLAUDE.md", "missing")
else:
    n = claude.count("\n") + 1
    if n > 100:
        add("WARN", "CLAUDE.md", f"{n} lines; aim under ~80 and point to docs instead")
    if agents_md is not None and "@AGENTS.md" not in claude:
        add("WARN", "CLAUDE.md", "AGENTS.md exists but CLAUDE.md doesn't import it (@AGENTS.md): two instruction files will drift")
    if agents_md is not None:
        for heading in ("## Stack", "## Commands", "## Structure", "## Rules"):
            if heading in claude and heading in agents_md:
                add("WARN", f"CLAUDE.md:{lineno(claude, claude.find(heading))}", f"'{heading}' is in both CLAUDE.md and AGENTS.md; keep it in AGENTS.md only")

if read("GOAL.md") is None:
    add("WARN", "GOAL.md", "missing (product, MVP, non-goals)")
elif "non-goal" not in read("GOAL.md").lower():
    add("WARN", "GOAL.md", "no Non-goals section")

# ---------- settings ----------
settings_raw = read(".claude/settings.json")
settings = {}
if settings_raw is None:
    add("WARN", ".claude/settings.json", "missing: no hooks or permissions enforce anything")
else:
    try:
        settings = json.loads(settings_raw)
    except json.JSONDecodeError as e:
        add("ERROR", ".claude/settings.json", f"invalid JSON ({e}); Claude Code ignores the whole file")
hooks = settings.get("hooks", {}) if settings else {}
commit_hooks = [h for grp in hooks.get("PreToolUse", []) for h in grp.get("hooks", [])
                if "commit" in h.get("if", "") + h.get("command", "")]
has_sessionstart = bool(hooks.get("SessionStart"))
settings_active = ".claude/settings.json" not in staged_used and settings_raw is not None

if settings:
    if not commit_hooks:
        add("WARN", ".claude/settings.json", "no PreToolUse hook on git commit (lint/typecheck rule is prose only)")
    for h in commit_hooks:
        if "commit" not in h.get("if", ""):
            add("WARN", ".claude/settings.json", "commit hook has no `if` rule, so it runs before every Bash call")
    perms = settings.get("permissions", {})
    if not perms.get("ask") and not perms.get("deny"):
        add("WARN", ".claude/settings.json", "no permissions.ask/deny for destructive or outward-facing commands")
    plugins = [k for k, v in settings.get("enabledPlugins", {}).items() if v]
    known = set()
    for d in (() if NO_HOME else ("~/.claude/plugins/cache", "~/.claude/plugins/marketplaces")):
        d = os.path.expanduser(d)
        if os.path.isdir(d):
            known |= set(os.listdir(d))
    for p in plugins:
        name, _, market = p.partition("@")
        if known and name not in known and market not in known:
            add("INFO", ".claude/settings.json", f"plugin {p} is enabled but its marketplace isn't known on this machine; each user installs it with /plugin install")

# ---------- claims vs reality ----------
if claude is not None:
    claims_commit_hook = re.search(r"(enforced by|blocked by|via) (a |the )?(pre-?commit )?hook|commit (is )?blocked", instructions, re.I)
    if claims_commit_hook and not commit_hooks:
        add("ERROR", "CLAUDE.md", "claims a commit hook enforces checks, but .claude/settings.json has none")
    claims_sessionstart = re.search(r"loaded at session start|SessionStart", instructions)
    if claims_sessionstart and not has_sessionstart:
        add("ERROR", "CLAUDE.md", "says HANDOFF is loaded at session start, but there is no SessionStart hook")
    if read("docs/HANDOFF.md") is not None and "HANDOFF" not in instructions and not has_sessionstart:
        add("WARN", "CLAUDE.md", "docs/HANDOFF.md exists but nothing tells a session to read it (CLAUDE.md, AGENTS.md or a SessionStart hook)")
    if settings_raw is not None and not settings_active:
        for name, m in (("a commit hook", claims_commit_hook), ("a SessionStart hook", claims_sessionstart)):
            if not m:
                continue
            line = instructions[instructions.rfind("\n", 0, m.start()) + 1: instructions.find("\n", m.end())]
            hpos = instructions.rfind("\n## ", 0, m.start())
            heading = instructions[hpos + 1: instructions.find("\n", hpos + 1)] if hpos >= 0 else ""
            if "staged" not in line.lower() and "staged" not in heading.lower():
                add("ERROR", "CLAUDE.md", f"claims {name} as active, but .claude/settings.json is only staged in harness-staging/: say 'staged, not active' on that line, or move the files into place")
    if settings_active and re.search(r"staged, not active", instructions, re.I) and not os.path.isdir(os.path.join(repo, "harness-staging")):
        add("WARN", "CLAUDE.md", "still says 'staged, not active', but the settings are now in place: update the wording")

# ---------- CI matches the hook ----------
workflows = "\n".join(read(f".github/workflows/{f}") or "" for f in listdir(".github/workflows") if f.endswith((".yml", ".yaml")))
if not workflows:
    add("INFO", ".github/workflows", "no CI: the hook only covers commits made through Claude")
else:
    def norm(s):
        s = re.sub(r"\s+", " ", s).strip()
        s = re.sub(r"\buv run( --(no-sync|frozen|locked|offline))+", "uv run", s)
        s = re.sub(r"\bnpx --no-install\b", "npx", s)
        return s
    for h in commit_hooks:
        m = re.search(r"\{([^{}]*?);\s*\}", h.get("command", ""))
        if not m:
            continue
        for part in m.group(1).split("&&"):
            part = norm(part)
            if part and part not in norm(workflows):
                add("WARN", ".github/workflows", f"hook runs `{part}` but no workflow does; CI should run the same checks")

if workflows:
    lockfiles = {"npm ci": "package-lock.json", "cache: npm": "package-lock.json", "uv sync --locked": "uv.lock",
                 "uv sync --frozen": "uv.lock", "pnpm install --frozen-lockfile": "pnpm-lock.yaml", "yarn install --immutable": "yarn.lock"}
    for cmd, lock in lockfiles.items():
        if cmd in workflows and not exists(lock):
            add("WARN", ".github/workflows", f"CI runs `{cmd}` but there is no {lock}: CI is red until it's committed (make it a HANDOFF item)")
            break
    pkg = {}
    try:
        pkg = json.loads(read("package.json") or "{}")
    except json.JSONDecodeError:
        pass
    lint_script = (pkg.get("scripts") or {}).get("lint", "")
    hook_cmds = " ".join(h.get("command", "") for h in commit_hooks)
    runs_framework_lint = any(x in workflows + hook_cmds for x in ("next lint", "expo lint")) or \
        (re.search(r"\b(next|expo) lint\b", lint_script) and re.search(r"(npm|pnpm|yarn)( run)? lint", workflows + hook_cmds))
    has_eslint_cfg = any(exists(f) for f in ("eslint.config.js", "eslint.config.mjs", "eslint.config.cjs", "eslint.config.ts",
                                              ".eslintrc", ".eslintrc.js", ".eslintrc.cjs", ".eslintrc.json", ".eslintrc.yml"))
    if runs_framework_lint and not has_eslint_cfg:
        add("WARN", ".github/workflows", "lint runs `next lint`/`expo lint` with no ESLint config: it prompts and fails (or hangs the hook); take lint out until a config exists")
    if "alembic upgrade" in workflows and not exists("alembic.ini"):
        add("WARN", ".github/workflows", "CI runs alembic migrations but there is no alembic.ini")

# ---------- agents ----------
style_blocks = {}
for fn in listdir(".claude/agents"):
    if not fn.endswith(".md"):
        continue
    rel = f".claude/agents/{fn}"
    text = read(rel) or ""
    meta, body = frontmatter(text)
    if meta is None:
        add("ERROR", rel, "no YAML frontmatter")
        continue
    for k in ("name", "description"):
        if not meta.get(k):
            add("ERROR", rel, f"frontmatter missing {k}")
    tools = meta.get("tools", "")
    has_bash = "Bash" in tools or tools in ("", "*")
    head_lines = text[:len(text) - len(body)].count("\n")
    for m in re.finditer(r"git diff", body):
        ctx = body[max(0, m.start() - 40): m.end() + 5].lower()
        if not has_bash and not re.search(r"never|no shell|don't|do not", ctx):
            add("ERROR", f"{rel}:{lineno(body, m.start()) + head_lines}",
                "told to run `git diff` but has no Bash; have the main session save the diff to a file")
            break
    if re.search(r"review", fn) and re.search(r"\b(Edit|Write)\b", tools):
        add("WARN", rel, "reviewer has Edit/Write; reviewers should be read-only")
    if re.search(r"mcp__|browser_[a-z]|playwright mcp|figma (mcp|plugin|tools?)", body, re.I) \
            and not re.search(r"no (figma|mcp)|have no mcp|main session", body, re.I):
        add("WARN", rel, "mentions an MCP tool; subagents with an explicit tools list can't use MCP tools")
    if not re.search(r"skip|didn't check|did not check|not check", body, re.I):
        add("INFO", rel, "report doesn't end with what was skipped / not checked")
    if not meta.get("model"):
        add("INFO", rel, "no model set (inherits the main session's)")
    m = re.search(r"^## Coding style.*?(?=^## |\Z)", body, re.S | re.M)
    if m:
        style_blocks[rel] = m.group(0).strip()
if len(set(style_blocks.values())) > 1:
    add("WARN", ", ".join(style_blocks), "copied Coding style blocks differ between agents")

# ---------- state docs ----------
handoff = read("docs/HANDOFF.md")
if handoff is not None:
    n = handoff.count("\n") + 1
    if n > 60:
        add("WARN", "docs/HANDOFF.md", f"{n} lines; it should be a ~40-line snapshot, move the rest to HISTORY.md")
    m = re.search(r"`?\b(main|master)`?\s+(?:is\s+)?at\s+`?[0-9a-f]{7,40}", handoff)
    if m:
        add("WARN", f"docs/HANDOFF.md:{lineno(handoff, m.start())}", "records the default branch's commit; it goes stale on the next merge")
    sec = re.search(r"^## Branches\n(.*?)(?=^## |\Z)", handoff, re.S | re.M)
    for line in (sec.group(1).splitlines() if sec else []):
        if re.search(r"planned|suggested|when the user asks|to create|uncommitted", line, re.I):
            continue
        for b in re.findall(r"`((?:feat|fix|chore|docs)/[\w-]+(?:\.[\w-]+)*)`", line):
            if git("branch", "--list", b).strip() == "" and git("ls-remote", "--heads", "origin", b).strip() == "":
                add("WARN", "docs/HANDOFF.md", f"lists branch {b}, which no longer exists")
else:
    add("INFO", "docs/HANDOFF.md", "missing: nothing carries state between sessions")

# ---------- referenced paths ----------
path_re = re.compile(r"`((?:\.?[\w-]+/)*\.?[\w-]+(?:\.[\w-]+)*\.(?:md|json|ya?ml|ts|tsx|js|mjs|py|sql|sh|toml|css))`")
skill_dirs = []
for root in (os.path.join(repo, ".claude/skills"),) + (() if NO_HOME else (os.path.expanduser("~/.claude/skills"),)):
    if os.path.isdir(root):
        skill_dirs += [os.path.join(root, d) for d in os.listdir(root)]
docs = ["CLAUDE.md", "AGENTS.md", "docs/SKILLS-GUIDE.md", ".claude/skills/README.md"]
docs += [f".claude/agents/{f}" for f in listdir(".claude/agents") if f.endswith(".md")]
for rel in docs:
    text = read(rel)
    if not text:
        continue
    for m in path_re.finditer(text):
        p = m.group(1)
        if any(c in p for c in "<{*") or p.startswith(("~", "/")):
            continue
        if "/" not in p and not (p.startswith(".") or re.fullmatch(r"[A-Z][A-Z_-]*\.md", p)):
            continue  # bare file name, usually relative to a folder named nearby
        if exists(p) or any(os.path.exists(os.path.join(d, p)) for d in skill_dirs):
            continue
        line = text.splitlines()[lineno(text, m.start()) - 1]
        if re.search(r"left out|removed|leave out|planned|not yet|once |later|will be|if it exists|when it exists|no `", line, re.I):
            continue
        add("WARN", f"{rel}:{lineno(text, m.start())}", f"references `{p}`, which doesn't exist")

# ---------- leftover template markers ----------
placeholder_re = re.compile(r"\{\{\s*[A-Z][A-Z0-9_]*\s*\}\}|<!-- /?if\b")
gen = ["CLAUDE.md", "AGENTS.md", "GOAL.md", "DESIGN.md", "BRAND.md", ".mcp.json", ".claude/settings.json",
       ".claude/skills/README.md", ".claude/skills/handoff/SKILL.md", "docs/HANDOFF.md", "docs/HISTORY.md", "docs/plans/README.md"]
gen += [f".claude/agents/{f}" for f in listdir(".claude/agents") if f.endswith(".md")]
gen += [f".github/workflows/{f}" for f in listdir(".github/workflows") if f.endswith((".yml", ".yaml"))]
for rel in gen:
    text = read(rel)
    if not text:
        continue
    m = placeholder_re.search(text)
    if m:
        add("ERROR", f"{rel}:{lineno(text, m.start())}", f"unfilled template marker `{m.group(0)}`")

# ---------- wording from another project type ----------
mobile = any(exists(p) for p in ("app.json", "app.config.ts", "app.config.js", "ios", "android", "pubspec.yaml"))
if not mobile:
    for rel in ["CLAUDE.md", "AGENTS.md", ".gitignore", ".claude/skills/handoff/SKILL.md"] + [f".claude/agents/{f}" for f in listdir(".claude/agents")]:
        text = read(rel) or ""
        m = re.search(r"UDID|device IDs?|TestFlight|store submission", text)
        if m:
            add("INFO", f"{rel}:{lineno(text, m.start())}", f"mobile wording ('{m.group(0)}') in a non-mobile project")

# ---------- MCP ----------
DEPRECATED_MCP = {
    "@modelcontextprotocol/server-postgres": "archived and unmaintained; use psql or the DB vendor's CLI/plugin",
    "@stripe/mcp": "deprecated by Stripe; use the stripe plugin",
}


def check_mcp(servers, where):
    for name, s in (servers or {}).items():
        args = " ".join(s.get("args", []) or [])
        if "@latest" in args:
            add("WARN", where, f"MCP server '{name}' runs @latest; pin an exact version")
        elif s.get("command") in ("npx", "bunx", "pnpm") and not re.search(r"@\d", args):
            add("WARN", where, f"MCP server '{name}' has no pinned version (pkg@1.2.3)")
        for pkg, why in DEPRECATED_MCP.items():
            if re.search(re.escape(pkg) + r"(@|\s|$)", args):
                add("WARN", where, f"MCP server '{name}' uses {pkg}: {why}")
        env = json.dumps(s.get("env", {}))
        if re.search(r'":\s*"(?!\$\{)[^"]{16,}"', env):
            add("WARN", where, f"MCP server '{name}' has a literal env value; use ${{ENV_VAR}} references")


mcp = read(".mcp.json")
if mcp:
    try:
        check_mcp(json.loads(mcp).get("mcpServers"), ".mcp.json")
    except json.JSONDecodeError:
        add("ERROR", ".mcp.json", "invalid JSON")
try:
    if NO_HOME:
        raise OSError
    with open(os.path.expanduser("~/.claude.json"), encoding="utf-8") as f:
        cj = json.load(f)
    check_mcp(cj.get("mcpServers"), "~/.claude.json (user)")
    check_mcp(cj.get("projects", {}).get(repo, {}).get("mcpServers"), "~/.claude.json (this project)")
except (OSError, json.JSONDecodeError):
    pass

# ---------- gitignore / secrets / hygiene ----------
gi_lines = [l.strip() for l in (read(".gitignore") or "").splitlines() if l.strip() and not l.strip().startswith(("#", "!"))]
for pats, why in (((".env", ".env*", "*.env", ".env.*"), ".env (secrets)"),
                  ((".claude/settings.local.json", "settings.local.json", "**/settings.local.json"), "settings.local.json (personal Claude settings)"),
                  (("logs/", "logs", "/logs/", "/logs"), "logs/ (review diffs and personal data)")):
    if not any(l in pats for l in gi_lines):
        add("WARN", ".gitignore", f"doesn't ignore {why}")

secret_re = re.compile(
    r"sk-[A-Za-z0-9_-]{20,}"
    r"|AKIA[0-9A-Z]{16}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|sb_secret_[A-Za-z0-9_-]{10,}"
    r"|gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,}"
    r"|xox[abprs]-[A-Za-z0-9-]{10,}"
    r"|AIza[0-9A-Za-z_-]{35}"
    r"|[sr]k_live_[0-9A-Za-z]{20,}"
    r"|eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}")
udid_re = re.compile(r"\b0000[0-9]{4}-[0-9A-F]{16}\b")

all_tracked = git("ls-files").splitlines()
for f in all_tracked:
    base = os.path.basename(f)
    if re.fullmatch(r"\.env(\..+)?", base) and not re.search(r"\.(example|sample|template)$", base):
        add("ERROR", f, "env file is tracked by git; untrack it (git rm --cached) and rotate every secret in it")
tracked = [f for f in all_tracked
           if f.endswith((".md", ".json", ".yml", ".yaml", ".ts", ".tsx", ".js", ".py", ".sql", ".toml", ".txt"))
           and "node_modules" not in f]
for rel in tracked[:5000]:
    text = _read_exact(rel)
    if not text or len(text) > 500_000:
        continue
    for rx, why in ((secret_re, "looks like a secret"), (udid_re, "looks like an iPhone UDID (personal data)")):
        m = rx.search(text)
        if m:
            add("WARN", f"{rel}:{lineno(text, m.start())}", f"tracked file {why}")

wt = [l for l in git("worktree", "list").splitlines() if l.strip()]
if len(wt) > 1:
    add("INFO", "git worktree", f"{len(wt) - 1} extra worktree(s); remove merged ones")
merged = [b.strip(" *+") for b in git("branch", "--merged", "HEAD").splitlines()]
merged = [b for b in merged if b and b not in ("main", "master")]
if merged:
    add("INFO", "git branch", f"{len(merged)} local branch(es) already merged: {', '.join(merged[:8])}")

for rel in sorted(staged_used):
    add("INFO", rel, f"checked from {staged_path(rel)}: STAGED, NOT ACTIVE until moved into place")

# ---------- report ----------
print("checked: " + ", ".join(checked) + "\n")
order = {"ERROR": 0, "WARN": 1, "INFO": 2}
for level, where, msg in sorted(findings, key=lambda f: order[f[0]]):
    print(f"{level:5}  {where}: {msg}")
counts = {k: sum(1 for f in findings if f[0] == k) for k in order}
print(f"\n{counts['ERROR']} error(s), {counts['WARN']} warning(s), {counts['INFO']} info")
sys.exit(1 if counts["ERROR"] else 0)
