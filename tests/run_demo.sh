#!/usr/bin/env bash
# Run the project-harness skill headless on one sample repo, then check what it produced.
#
# Usage: tests/run_demo.sh <web|mobile|api> [model] [budget-usd]
#   defaults: model sonnet, budget 2
#
# The sample is copied to a fresh temp folder; nothing in this repo changes.
# The run plays the persona in tests/personas/<name>.txt and ends with a report
# whose "SKILL FRICTION" section lists every unclear or broken instruction.
# Claude Code refuses headless writes to .claude/ and .mcp.json, so expect the
# harness to be staged in harness-staging/ (that path is part of what's tested).
set -euo pipefail

name="${1:?usage: run_demo.sh <web|mobile|api> [model] [budget-usd]}"
model="${2:-sonnet}"
budget="${3:-2}"
case "$name" in
  web) fixture=web-recipes ;;
  mobile) fixture=mobile-trails ;;
  api) fixture=api-invoices ;;
  *) echo "unknown sample: $name (web, mobile, api)" >&2; exit 2 ;;
esac

root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d "${TMPDIR:-/tmp}/harness-demo-$name.XXXXXX")"
cp -R "$root/tests/fixtures/$fixture/." "$work/"
(cd "$work" && git init -q -b main && git add -A && git -c user.name=demo -c user.email=demo@example.com commit -qm initial)

prompt="$(cat "$root/tests/personas/_common.txt"; echo; cat "$root/tests/personas/$name.txt")"
echo "sample: $work"
echo "running $model (budget \$$budget)..."

(cd "$work" && claude -p "$prompt" \
  --plugin-dir "$root" --add-dir "$root" \
  --model "$model" --max-budget-usd "$budget" --permission-mode dontAsk \
  --allowedTools "Read" "Write" "Edit" "Glob" "Grep" "Skill" \
    "Bash(git status:*)" "Bash(git log:*)" "Bash(git remote:*)" "Bash(git branch:*)" \
    "Bash(git symbolic-ref:*)" "Bash(git ls-files:*)" "Bash(git diff:*)" "Bash(git hash-object:*)" \
    "Bash(npm view:*)" "Bash(gh api:*)" "Bash(python3:*)" "Bash(mkdir:*)" "Bash(cd:*)" \
  --disallowedTools "Bash(npm install:*)" "Bash(uv:*)" "Bash(pip:*)" "Bash(git commit:*)" "Bash(git push:*)" \
  --output-format json < /dev/null > "$work/.demo-result.json")

python3 - "$work/.demo-result.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
print(f"\ncost ${r.get('total_cost_usd', 0):.2f}, {r.get('num_turns')} turns, {r.get('duration_ms', 0) // 1000}s\n")
print(r.get("result", "(no result)"))
PY

echo; echo "=== check_harness.py"
python3 "$root/skills/project-harness/scripts/check_harness.py" "$work" --no-home || true
echo; echo "=== test_hook.py --skip-real"
python3 "$root/skills/project-harness/scripts/test_hook.py" "$work" --skip-real || true
echo; echo "Output kept in $work"
