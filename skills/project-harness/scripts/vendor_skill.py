#!/usr/bin/env python3
"""Vendor a skill from GitHub into a repo, pinned to a commit and hash-checked.

Usage: python3 vendor_skill.py <owner/repo> <path-in-repo> <dest-dir> [--ref BRANCH_OR_SHA]
  e.g. vendor_skill.py vercel-labs/agent-skills skills/web-design-guidelines .claude/skills/web-design-guidelines

Uses the `gh` CLI (read-only API calls). Steps:
  1. resolve --ref (default: the repo's default branch) to a commit SHA
  2. download every file under <path-in-repo> at that commit
  3. check each file's git blob hash against GitHub's before writing it
  4. write the files under <dest-dir> and print a provenance line for .claude/skills/README.md
  5. list lines that look like self-updating or phoning home (curl, wget, fetch, "latest"),
     for you to review and remove by hand; record what you removed in the README
Nothing is executed from the downloaded files.
"""
import base64, hashlib, json, os, re, subprocess, sys


def gh(path, jq=None):
    cmd = ["gh", "api", path] + (["--jq", jq] if jq else [])
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"gh api {path} failed: {p.stderr.strip()}")
    return p.stdout.strip()


def blob_sha(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


argv = sys.argv[1:]
ref = None
if "--ref" in argv:
    i = argv.index("--ref")
    ref = argv[i + 1] if i + 1 < len(argv) else sys.exit("--ref needs a value")
    del argv[i:i + 2]
if len(argv) != 3:
    sys.exit(__doc__)
repo, src, dest = argv
ref = ref or gh(f"repos/{repo}", ".default_branch")
sha = gh(f"repos/{repo}/commits/{ref}", ".sha")
tree = json.loads(gh(f"repos/{repo}/git/trees/{sha}?recursive=1"))
prefix = src.rstrip("/") + "/"
files = [t for t in tree["tree"] if t["type"] == "blob" and t["path"].startswith(prefix)]
if not files:
    sys.exit(f"nothing under {src} at {sha[:7]}")

suspicious = re.compile(r"\b(curl|wget|fetch\(|urllib|requests\.get|http\.get|npx -y|@latest|self-update|auto-update)\b|latest (rules|version)", re.I)
flags = []
for t in files:
    rel = t["path"][len(prefix):]
    raw = base64.b64decode(json.loads(gh(f"repos/{repo}/git/blobs/{t['sha']}"))["content"])
    if blob_sha(raw) != t["sha"]:
        sys.exit(f"hash mismatch for {t['path']}: refusing to write")
    out = os.path.join(dest, rel)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "wb") as f:
        f.write(raw)
    for n, line in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
        if suspicious.search(line):
            flags.append(f"{out}:{n}: {line.strip()[:120]}")
    print(f"wrote {out}  (blob {t['sha'][:10]}, verified)")

print(f"\nREADME row: | {os.path.basename(dest.rstrip('/'))} | github.com/{repo}/tree/{sha[:7]}/{src} | {sha} | <what you removed> |")
if flags:
    print("\nReview these lines (self-update / network); remove what phones home and record it:")
    print("\n".join(flags))
