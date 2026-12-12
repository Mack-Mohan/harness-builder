# Catalog: web app

Last verified: 2026-12-12. Re-verify each row before recommending it (`recommend.md` › 3). Also read `common.md`; if the app has its own API, read `api-backend.md` too.

## Interview additions
- Framework and rendering: SSR (Next, Nuxt, Remix), SPA (Vite), static/content (Astro)?
- Hosting: Vercel, Netlify, Cloudflare, Render, Railway, own server?
- Auth: provider (Clerk, Auth0, WorkOS, Supabase, Firebase) or own? Recommend a provider.
- Data: which DB / backend (Supabase, Neon, Firebase, own API)? Supabase or Firebase with row policies *is* a backend: also apply `api-backend.md` › Security checks and Enforcement.
- Does SEO matter? Which browsers? Does i18n launch on day one? Defaults if there's no room to ask: SEO matters for public pages only; the last 2 versions of evergreen browsers; i18n is offered as a non-goal for v1.
- Design and brand: run `design-brand.md`.

## Plugins

| Plugin | Job | When |
|---|---|---|
| `typescript-lsp` | Types and navigation | TS/JS projects. |
| `playwright` | Drive a real browser | **Prefer the pinned `.mcp.json` entry below**: the plugin starts `@playwright/mcp@latest` (checked 2026-12-12). |
| `chrome-devtools-mcp` | Performance traces, network and console debugging | Performance work or hard front-end bugs. Pick it **instead of** Playwright only if debugging matters more than flows. |
| `frontend-design` | Distinctive UI when the look isn't decided | New UI with no design source. One design skill only. |
| `modern-web-guidance` (GoogleChrome) | Current web-platform practice | Optional; overlaps with the vercel-labs rules below for React. |
| `figma` | Read frames, tokens, components | The design lives in Figma. |
| Host: `vercel`, `netlify-skills`, `cloudflare`, `render`, `railway` | Deploys, logs, env vars | Matches the chosen host. CLI is often enough; the plugin adds skills. |
| Data: `supabase`, `neon`, `prisma`, `firebase`, `planetscale`, `mongodb` | DB work | Matches the chosen DB. Read-only and dev-scoped (see api-backend.md). |
| Auth: `auth0`, `workos` | Provider setup | Matches the chosen provider. |
| Monitoring: `sentry`, `posthog` | Errors; analytics and feature flags | Once something is deployed. |

## MCP servers (pinned, in `.mcp.json`)

| Server | Package | Job |
|---|---|---|
| Playwright | `@playwright/mcp@<version>` (0.0.87 on 2026-12-12) | Browser checks without the plugin. |
| Chrome DevTools | `chrome-devtools-mcp@<version>` (1.16.0) | As above. |

CLI instead of MCP: `gh`, `vercel`, `netlify`, `wrangler`, `supabase`, `psql`, `npx playwright test`.

## Skills

| Skill | Source | Job |
|---|---|---|
| `webapp-testing` | anthropics/skills | Write and run Playwright scripts that check the local app. Needs Playwright in the dev dependencies; until then the Playwright MCP covers ad-hoc checks. |
| `react-best-practices`, `composition-patterns` | vercel-labs/agent-skills | React/Next rules for builders (put the relevant rules in the builder's reading list, not the whole skill). |
| `web-design-guidelines` | vercel-labs/agent-skills | The rule set ui-reviewer checks against. |
| `frontend-design` | anthropics/skills (or the plugin) | Same as the plugin row; install one. |

Don't use: mobile UI kits, a second design skill, a second browser tool.

## Agents
- **planner**, **web-dev** (builder template). Add **api-dev** only if the API is a real, separate boundary (own folder, own deploy).
- **ui-reviewer**: `{{PLATFORM_GUIDELINES}}` = "WCAG 2.2 AA and the web-design-guidelines rules"; usage check = keyboard-only use, 320px to wide screens, slow network.
- **ui-designer**: only if the look isn't decided (see design-brand.md).
- **security-reviewer**: if there's auth, user data or payments. Otherwise **code-reviewer**.
- **release**: rarely needed; preview deploys per PR cover most of it.

## Enforcement
- Pre-commit: `lint` + `tsc --noEmit` (or the framework's typecheck). Next 15.5 deprecated `next lint`: use `eslint .` with a flat config (`eslint.config.mjs`); with no config yet, lint comes out of the hook *and* CI (placeholders.md › Hook checks) and HANDOFF gets "add `eslint.config.mjs`, switch the lint script to `eslint .`, restore lint in the hook and CI". CI may call `npx eslint .` directly once a config exists, even if the manifest script still says `next lint`.
- `permissions.ask`: production deploys and rollbacks (`vercel --prod*`, `vercel deploy --prod*`, `npx vercel*`, `vercel promote*`, `vercel rollback*`, `netlify deploy --prod*`, `wrangler deploy*`), DB push/reset (`supabase db push*`, `supabase db reset*`), `gh pr merge*`, `npm publish*`.
- `permissions.allow`: lint, typecheck, `npx playwright test*`, git read commands.
- Optional PostToolUse format hook with `npx prettier --write` (common.md).

## Known skill-default clashes
- vercel-labs `web-design-guidelines` asks for Title Case headings and buttons; most casual brands use sentence case. If BRAND.md's voice says so, write it in CLAUDE.md › Design as a project deviation.

## UI and design defaults
- Design system: Tailwind + shadcn/ui for React; the framework's equivalent elsewhere. Tokens as CSS variables in one file (`{{THEME_FILE}}`, e.g. `app/globals.css`).
- WCAG 2.2 AA: contrast, focus states, keyboard paths, labels, reduced motion.
- Responsive from 320px. Decide dark mode once (yes / no / later) and write it in DESIGN.md.
- Performance budget in GOAL.md › Success: LCP < 2.5 s, INP < 200 ms, CLS < 0.1 on a mid phone.
- Loading, empty, error and offline states for every data view.

## Testing
- Unit: Vitest (Vite) or Jest; Testing Library for components.
- E2E: Playwright, a smoke set on every PR, the full set before release.
- Accessibility: `@axe-core/playwright` in the e2e smoke set.

## CI
See `ci-snippets.md` › Node. `next build` needs the public env vars at build time: set harmless placeholders in `JOB_ENV` (e.g. `NEXT_PUBLIC_SUPABASE_URL: http://localhost:54321`), never real keys. Supabase: run a DB in CI only when migrations live in the repo (`supabase/migrations/`), with `supabase start` (snippet), not a plain Postgres container.

## Security
- Anything prefixed `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_` or `EXPO_PUBLIC_` ships to the browser: never secrets.
- Every server action and API route checks the session *and* ownership, not just login.
- Security headers / CSP; cookies `HttpOnly`, `Secure`, `SameSite`.
- Dependabot or Renovate for dependencies.
- Analytics: a consent banner if EU users are tracked; prefer privacy-friendly analytics.

## Release and monitoring
- Preview deploy per PR; production deploy needs the user's OK each time.
- Rollback: the host's "promote previous deployment"; write the steps in HISTORY.md.
- Sentry (or similar) for errors, with source maps uploaded in CI.

## Non-goal candidates to offer
Native apps; offline mode; i18n at launch; legacy browsers; custom auth; admin panel in v1; real-time collaboration; a public API.

## "Just pick" defaults
typescript-lsp plugin; Playwright MCP pinned in `.mcp.json` (unless the user already has a browser MCP loaded at user scope and works solo); web-design-guidelines skill; planner, web-dev, ui-reviewer, plus security-reviewer if there's user data (solo: that's the limit of 4, so no ui-designer unless the look is open and there's no code reviewer). Host and DB plugins only once chosen.
