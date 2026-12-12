# Installed skills, plugins and MCP servers (reviewed before install)

Before installing or updating a skill: read its SKILL.md and every script; leave out anything that phones home, self-updates, downloads unreviewed binaries or needs paid credits; record it here.

| Skill | Source | Commit | Left out / changes |
|---|---|---|---|
| handoff | written in this repo ({{DATE}}) | - | `/handoff` rewrites `docs/HANDOFF.md`, moves finished work to `docs/HISTORY.md`. |
{{SKILL_ROWS}}

## Plugins

| Plugin | Marketplace | Pinned at | Reviewed | Notes (hooks it adds, what it downloads, services it calls) |
|---|---|---|---|---|
{{PLUGIN_ROWS}}

## MCP servers

| Server | Package / URL | Version | Scope | Read-only? |
|---|---|---|---|---|
{{MCP_ROWS}}

Project rules in CLAUDE.md win over any skill.
