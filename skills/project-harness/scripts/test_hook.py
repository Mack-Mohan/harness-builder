#!/usr/bin/env python3
"""Pipe-test the hooks in a project's .claude/settings.json. Runs only the hook commands.

Usage: python3 test_hook.py [repo] [--settings PATH] [--skip-real]
  --settings   test another file; by default .claude/settings.json, else the staged
               harness-staging/dot-claude/settings.json
  --skip-real  don't run the real lint/typecheck (dependencies not installed); only the blocking test

Checks:
  commit hook   has an "if" rule on git commit; real run exits 0 on a clean tree;
                with its check group replaced by `false` it exits 2 with a message on stderr
  SessionStart  exits 0 and prints HANDOFF (if docs/HANDOFF.md exists)
  Stop          exits 0; any stdout is valid JSON
Exit 1 if any check fails.
"""
import json, os, re, subprocess, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
repo = os.path.abspath(args[0] if args else ".")
settings_path = os.path.join(repo, ".claude/settings.json")
if not os.path.exists(settings_path) and os.path.exists(os.path.join(repo, "harness-staging/dot-claude/settings.json")):
    settings_path = os.path.join(repo, "harness-staging/dot-claude/settings.json")
    print("INFO  testing the STAGED settings (harness-staging/dot-claude/settings.json)")
if "--settings" in sys.argv:
    settings_path = os.path.abspath(sys.argv[sys.argv.index("--settings") + 1])
    args = [a for a in args if os.path.abspath(a) != settings_path]
    repo = os.path.abspath(args[0] if args else ".")
skip_real = "--skip-real" in sys.argv
fails = 0


def report(ok, what, detail=""):
    global fails
    fails += 0 if ok else 1
    print(f"{'PASS' if ok else 'FAIL'}  {what}{': ' + detail if detail else ''}")


def run(cmd, stdin, timeout=600):
    env = dict(os.environ, CLAUDE_PROJECT_DIR=repo)
    p = subprocess.run(["bash", "-c", cmd], input=stdin, capture_output=True, text=True, env=env, cwd=repo, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


try:
    settings = json.load(open(settings_path, encoding="utf-8"))
except (OSError, json.JSONDecodeError) as e:
    print(f"FAIL  {settings_path}: {e}")
    sys.exit(1)

hooks = settings.get("hooks", {})
commit_stdin = json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "git commit -m test"}})

commit_hooks = [h for grp in hooks.get("PreToolUse", []) for h in grp.get("hooks", [])
                if "commit" in h.get("if", "") + h.get("command", "")]
if not commit_hooks:
    report(False, "commit hook", "no PreToolUse hook mentions git commit")
for h in commit_hooks:
    cmd = h.get("command", "")
    report("commit" in h.get("if", ""), "commit hook is gated by an `if` rule",
           h.get("if", "missing: it would run before every Bash call"))
    if not skip_real:
        code, out, err = run(cmd, commit_stdin, h.get("timeout", 600))
        report(code == 0, "commit hook passes on the current tree", f"exit {code}" + (f"; stderr: {err.strip()[-300:]}" if code else ""))
    m = re.search(r"\{[^{}]*?;\s*\}", cmd)
    if not m:
        report(False, "blocking test", "can't find a `{ ...; }` check group to replace with false")
        continue
    broken = cmd[:m.start()] + "{ false; }" + cmd[m.end():]
    code, out, err = run(broken, commit_stdin)
    report(code == 2 and err.strip() != "", "commit hook blocks when the check fails",
           f"exit {code}, stderr {'present' if err.strip() else 'EMPTY'} (want exit 2 and a message)")

for grp in hooks.get("SessionStart", []):
    for h in grp.get("hooks", []):
        code, out, err = run(h.get("command", ""), json.dumps({"hook_event_name": "SessionStart"}))
        want = os.path.exists(os.path.join(repo, "docs/HANDOFF.md"))
        ok = code == 0 and (("HANDOFF" in out and len(out) > 40) if want else True)
        report(ok, "SessionStart hook", f"exit {code}, {len(out)} chars of context" + ("" if not want or "HANDOFF" in out else "; HANDOFF.md exists but wasn't printed"))

for grp in hooks.get("Stop", []):
    for h in grp.get("hooks", []):
        code, out, err = run(h.get("command", ""), json.dumps({"hook_event_name": "Stop"}))
        ok_json = True
        if out.strip():
            try:
                json.loads(out)
            except json.JSONDecodeError:
                ok_json = False
        report(code == 0 and ok_json, "Stop hook", f"exit {code}, stdout {'valid JSON' if ok_json else 'NOT JSON'}")

print(f"\n{fails} failure(s)")
sys.exit(1 if fails else 0)
