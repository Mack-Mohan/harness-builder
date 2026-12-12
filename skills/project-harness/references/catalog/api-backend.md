# Catalog: API / backend

Last verified: 2026-12-12. Re-verify each row before recommending it (`recommend.md` › 3). Also read `common.md`.

## Interview additions
- Style: REST (OpenAPI), GraphQL, gRPC, RPC (tRPC)?
- Consumers: own front end only, partners, public developers? (Public → versioning, docs, rate limits are rules, not extras.)
- Auth: sessions, JWT from a provider, API keys, OAuth? Roles and tenancy (per user, per org)?
- Data: which DB, which migration tool (Prisma, Drizzle, Alembic, Rails, golang-migrate, Supabase)? Shared dev DB or local?
- Background work: queues, cron, webhooks in or out?
- Hosting: serverless, containers, a PaaS? Environments (dev / staging / prod)?
- Sensitive data and compliance: PII, payments (PCI), health (HIPAA), EU users (GDPR)?

## Plugins

| Plugin | Job | When |
|---|---|---|
| `<lang>-lsp` | Types and navigation | One per server language (common.md). |
| `security-guidance` | Risky-edit warnings, diff review | Any API with auth or user data. |
| DB: `supabase`, `neon`, `prisma`, `planetscale`, `mongodb`, `redis-development`, `cockroachdb` | Schema, queries, migrations help | Matches the DB. Read-only and dev-scoped (below). |
| Host: `render`, `railway`, `cloudflare`, `aws-serverless`, `deploy-on-aws`, `vercel` | Deploys, logs | Only if the host's CLI won't do. Read the plugin's `.mcp.json`: most connect a hosted MCP server to your account, which can act on production. Prefer the CLI row below. |
| `apollo-skills` | GraphQL client/server/federation | GraphQL APIs. |
| `postman` | Collections, mocks, API tests | The team already uses Postman. |
| `semgrep` | Static security scanning | Security matters and the team accepts the tool; runs locally. |
| Monitoring: `sentry`, `datadog`, `honeycomb`, `grafana-cloud-mcp`, `logfire` (Python) | Errors, traces, logs | Matches what's deployed. |
| Payments: `stripe` | Stripe docs and API help | Its MCP connects to your Stripe account: test-mode keys only, and say so. The Stripe CLI (`stripe listen`, `stripe trigger`) covers local webhook work. Not the deprecated `@stripe/mcp` npm package. |
| Auth: `auth0`, `workos` | Provider setup | Matches the provider. |

## MCP and CLI

- **Databases: CLI first.** `psql`, `supabase`, `prisma migrate`, `alembic`, `rails db:*`. If a DB MCP is used, make it read-only and scoped at the server, never by instruction alone. For example, Supabase: `@supabase/mcp-server-supabase@<version> --read-only --project-ref=<dev-project>` (0.21.0 on 2026-12-12). Never point an MCP at production.
- Don't use `@modelcontextprotocol/server-postgres` (archived).
- HTTP checks: `curl` / `httpie` against the local server; no MCP needed.
- Containers: `docker`, `docker compose`; infra: `terraform` (the `terraform` plugin adds docs and registry lookup).
- Host and payments: `render`, `railway`, `flyctl`, `wrangler`, `stripe` CLIs. Recommend these as CLI rows before any host or payments plugin.

## Skills

| Skill | Source | Job |
|---|---|---|
| `mcp-builder` | anthropics/skills | Only if the API is an MCP server. |
| `claude-api` | anthropics/skills | Only if the backend calls an LLM. |

Most backend knowledge belongs in CLAUDE.md rules and the reviewer checklists, not in skills.

## Agents
(Within SKILL.md › Choosing agents › Limits.)
- **planner**, **api-dev** (builder template). Tag data/migration tasks in the plan; a separate DB agent is rarely worth its start cost.
- **security-reviewer**: almost always, using the strongest model. Fill `{{SECURITY_CHECKS}}` with:
  - Object-level authorization on every endpoint (OWASP API #1): a user can't read or change another user's or org's rows by changing an ID.
  - Every migration is reversible or has a written rollback; no long locks on large tables; new columns nullable or defaulted (expand → migrate → contract).
  - Row-level security policies, if used, have a test that a non-member is denied.
  - Webhooks in: signature verified, idempotent. Payments: idempotency keys.
  - Rate limits on auth and expensive endpoints; CORS is an explicit allowlist.
  - Logs carry request IDs, not PII, tokens or bodies.
- **code-reviewer**: for review *before* a PR, when there's no human reviewer or the user wants a pre-PR pass. Not together with the `code-review` plugin.
- **release**: if deploys are manual or multi-step.

## Enforcement
- Pre-commit: lint + typecheck (`tsc`, `mypy`/`pyright`, `go vet`, `cargo clippy`).
- `permissions.ask` (add the wrapped forms the project uses: `uv run alembic …`, `npx prisma …`, `poetry run …`): `supabase db push*`, `supabase db reset*`, `prisma migrate deploy*`, `prisma migrate reset*`, `prisma db push*`, `alembic upgrade*`, `alembic downgrade*`, `rails db:drop*`, `rails db:migrate*` (if it can reach shared DBs), `terraform apply*`, `terraform destroy*`, `kubectl apply*`, `kubectl delete*`, `docker push*`; host CLIs as a whole (`render *`, `railway *`, `flyctl *`, `wrangler *`) with their read-only subcommands moved to `allow` once the team names them; `stripe *` with `stripe listen*` and `stripe trigger*` in `allow` (test mode).
- `permissions.deny`: reading real env files. Don't try to block production by matching connection strings in commands (common.md › Permission rules); keep production credentials out of the developer's environment instead.
- Migration naming and the "every DB change ships with a policy/authz test" rule go in CLAUDE.md.

## API design defaults
- The schema is the single source: OpenAPI (REST), SDL (GraphQL) or proto (gRPC), checked into the repo. Generate clients and docs from it.
- Consistent error shape; pagination on every list; versioning decided up front (URL or header) for public APIs.
- Validate input at the boundary (zod, pydantic, validator); parameterized queries only.
- Health check endpoint; graceful shutdown; config from env, validated at start.

## Testing
- Unit tests for logic; integration tests against a real DB (Docker or testcontainers), not mocks, for queries and migrations.
- Authz tests per endpoint: who must be denied, not just who is allowed.
- Contract tests from the OpenAPI schema if there are external consumers.
- Load test (k6) only for endpoints with a stated SLO.

## CI
- Service container for the DB; run migrations up from empty (and down, if supported); lint, typecheck, test.
- Lint the schema (OpenAPI) if public.
- Pin actions to a commit SHA for public repos; `permissions: contents: read`.

## Release and monitoring
- Migrations run before the code that needs them; code stays compatible with the previous schema for one release.
- Deploys and production migrations need the user's OK each time; staging first.
- Structured logs with request IDs; error tracking; latency and error-rate alerts on the main endpoints.
- Backups and a tested restore, written in HISTORY.md.

## Non-goal candidates to offer
A public API in v1; supporting both REST and GraphQL; microservices; multi-region; self-serve API keys; outbound webhooks; admin UI; real-time / websockets.

## "Just pick" defaults
`<lang>-lsp` + `security-guidance` plugins; CLIs for the DB, host and payments (no DB MCP, no host plugin unless the CLI can't do the job); planner, api-dev, security-reviewer.
