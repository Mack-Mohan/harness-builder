# CI snippets

Fill `assets/templates/ci.yml` from these. Each placeholder sits alone on a line at column 0: replace the whole line with the snippet exactly as indented here (steps at 6 spaces, `services:` and `env:` at 4), or delete the line. Migrations go in `{{PRE_TEST_STEPS}}` (before tests); build and e2e in `{{EXTRA_CI_STEPS}}`.

Pin actions to a commit SHA with the tag in a comment. SHAs below were checked on 2026-12-12; re-check with `gh api repos/<owner>/<action>/releases/latest --jq .tag_name` and `gh api repos/<owner>/<action>/commits/<tag> --jq .sha`.

`{{CHECKOUT_REF}}` = `3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1`

## Before you write CI: will it pass on day one?

Step 1 records these. If one fails, keep the step in CI and add the fix to HANDOFF › Next instead of shipping a CI that's red on the first push:
- **Lockfile** present (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `uv.lock`, `go.sum`)? No lockfile → `npm ci` and `cache:` fail. HANDOFF: "run the install once and commit the lockfile".
- **Lint config** present (`eslint.config.*`, `[tool.ruff]`, `.golangci.yml`)? `next lint` and `expo lint` prompt interactively without one, which also hangs the commit hook.
- **Tests** exist? `vitest run` and `jest` exit 1 with no test files: in ci.yml use `npm test -- --passWithNoTests` (not in package.json, which is app code) until the first test lands, and say so in HANDOFF.
- **Test runner configured**? `jest-expo` installed but no `"jest": {"preset": "jest-expo"}` (or `jest.config.*`) means the first real test fails. HANDOFF item.
- **Migrations** configured (`alembic.ini`, `prisma/schema.prisma`)? If not, leave the migration step out and add it to HANDOFF.

## Node (npm / pnpm / yarn)
```yaml
      - uses: actions/setup-node@8fccf151e3ba8038c300f83b40c8fd1e94f9c5ce # v7.2.0
        with:
          node-version-file: .nvmrc   # or node-version: 22
          cache: npm                  # pnpm / yarn to match the lockfile
      - run: npm ci
```
pnpm: add `- uses: pnpm/action-setup@<sha>` before setup-node and use `pnpm install --frozen-lockfile`.
Extra steps for web apps: `- run: npm run build`. Playwright smoke: `- run: npx playwright install --with-deps chromium` then `- run: npx playwright test --project=chromium --grep @smoke`.

## Python (uv)
```yaml
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
        with:
          enable-cache: true
      - run: uv sync --locked --all-groups
```
Commands then run as `uv run ruff check .`, `uv run mypy app`, `uv run pytest`. In the **commit hook** and the documented commands use `uv run --no-sync …` so they never sync or install (CI's `uv sync --locked` step has already installed).

## Python (pip)
```yaml
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -e ".[dev]"
```

## Go
```yaml
      - uses: actions/setup-go@d8cbb8045d7f43706b9177cceb36c1f91a6644d5 # v7.1.0
        with:
          go-version-file: go.mod
```
Commands: `go vet ./...`, `go test ./...`; lint with golangci-lint's action if the repo uses it.

## Database service (APIs)
```yaml
    services:
      postgres:
        image: postgres:17
        env:
          POSTGRES_PASSWORD: postgres
          POSTGRES_DB: app_test
        ports: ["5432:5432"]
        options: >-
          --health-cmd "pg_isready -U postgres" --health-interval 5s --health-timeout 5s --health-retries 10
```
`{{JOB_ENV}}`:
```yaml
    env:
      DATABASE_URL: postgresql://postgres:postgres@localhost:5432/app_test
```
Use a DB service only when migrations live in the repo; otherwise leave it out and add it to HANDOFF when they arrive.

**Supabase** (migrations in `supabase/migrations/`): instead of a `services:` block, in `{{PRE_TEST_STEPS}}` use `supabase/setup-cli` (pin its SHA) then `- run: supabase start` and `- run: supabase db reset` (applies migrations to the local stack).
Migration steps (in `{{PRE_TEST_STEPS}}`): run migrations up from empty, then down one and up again if the tool supports it, e.g. `uv run alembic upgrade head`, `uv run alembic downgrade -1`, `uv run alembic upgrade head`; `npx prisma migrate deploy`.

## Mobile
Lint, typecheck and unit tests only, on `ubuntu-latest`. Store builds (EAS, fastlane) run on tags or manually, never on every PR: they cost credits, and macOS runners cost about 10x Linux minutes.
