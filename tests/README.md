# Testing the skill

Three small sample repos and a scripted user for each, so you can watch the skill work end to end and see where its instructions are unclear.

| Sample | Fixture | Persona |
|---|---|---|
| `web` | Next.js + Supabase recipe app | solo dev, wants a brand, no Figma |
| `mobile` | Expo trail-running app with location | two-person team, Figma + brand guide coming, designer uses Cursor |
| `api` | FastAPI multi-tenant invoicing API | team of three, Stripe webhooks, GDPR, one Codex user |

```bash
tests/run_demo.sh api            # Sonnet, $2 cap
tests/run_demo.sh web opus 4     # another model and budget
```

Each run copies the fixture to a temp folder, runs the skill headless (`claude -p` with this repo loaded as a plugin), and prints:
- the run's report: questions it would have asked and the answers it used, the recommendation table, the files it wrote, and **SKILL FRICTION**, every instruction it found unclear, contradictory or impossible;
- `check_harness.py` and `test_hook.py` on what it produced.

Expect the harness to be **staged** in `harness-staging/`: headless Claude Code refuses writes to `.claude/` and `.mcp.json`, and the staged path is part of what's tested. To check the live path, move the files as `harness-staging/README.md` says and run both scripts again.

Notes:
- A Sonnet run costs about $0.60-1.00 and takes 2-5 minutes; Opus about 3x that.
- Dependencies aren't installed, so lint/typecheck/test commands show as unverified. That's expected.
- Run one sample after a change that touches only its catalog; run all three when templates or SKILL.md change.
- Your own Claude Code hooks still run in headless mode. If a run stalls, a permission-approval hook may be waiting for an answer: `dontAsk` mode prevents the permission prompt itself, not every hook.
