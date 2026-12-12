# Design and brand

Run this when the project has UI, or when the user wants a brand. It decides who owns the look, where it is written down, and which agents and tools touch it.

## 1. Find the source of truth

Use the answer from interview Round 3 (design source); ask here only if it was skipped. The cases:

| Situation | Source of truth | What the harness creates |
|---|---|---|
| **Figma file exists** | Figma | `figma` plugin; DESIGN.md records the file URL, page names and token names; tokens are copied into the theme file once, then code is the source. The main session (not agents) reads Figma. |
| **Brand guide exists** (PDF, site, doc) | The guide | BRAND.md written from it (section 2); DESIGN.md derived from BRAND.md. Ask for the file; never invent brand values. |
| **Figma and a brand guide** | Figma for the look, the guide for BRAND.md | Both rows above. Where they disagree, ask; don't pick silently. |
| **A guide or Figma is coming later** (alone, or "Figma now, guide later": use the Figma row now plus this one) | Platform defaults until it arrives | Don't write BRAND.md (or the Figma parts of DESIGN.md) yet. Add a HANDOFF › Open items line: "When `<path>` arrives: write BRAND.md from it (harness skill, extend mode)". |
| **Existing app or site with a look** | The code | Extract tokens from the current theme / CSS into DESIGN.md; ui-reviewer enforces consistency. |
| **Nothing yet, user wants a brand** | BRAND.md from the discovery interview (section 3) | BRAND.md + DESIGN.md + theme file; ui-designer makes 2-3 comp directions before any screen is built. |
| **Nothing, user doesn't care about brand** | Platform defaults | DESIGN.md with platform defaults (shadcn neutral, HIG, Material 3) and one accent colour. No BRAND.md. No ui-designer. |
| **No UI** (API, CLI, library) | - | Skip this file. If there's public docs or a CLI, a two-line voice rule in CLAUDE.md is enough. |

Ownership, one file each:
- **BRAND.md**: who we are. Voice, words, logo rules, and the brand palette (hex values with their roles). It's the brand's spec and changes rarely.
- **Theme file** (`src/theme.ts`, `app/globals.css`…): the tokens in code, implementing the palette. The only place screens get values from.
- **DESIGN.md**: how screens look. Token *names* and roles, components, layouts, do's and don'ts. Never hex values or sizes: those drift.
A colour change goes BRAND.md first, then the theme file. The theme file is the one app file the harness may create or edit, and only if the plan says so.

## 2. BRAND.md from an existing guide

Read the guide and fill `assets/templates/BRAND.md`: name and spelling, one-line positioning, audience, voice (three "we are / we are not" pairs), words to use and avoid, colour palette with roles (primary, accent, danger) and hex values, typography, logo usage (clear space, minimum size, don'ts), imagery style. Note the source file and its date. Anything the guide doesn't cover: leave the line out, don't guess.

## 3. Brand discovery (no brand yet)

One AskUserQuestion round of up to 4 questions, offering drafts from GOAL.md to correct rather than blank questions:
1. **Personality**: three adjectives it is, and three it is not (offer sets that fit the audience, e.g. "calm, precise, warm / not playful, not corporate, not loud").
2. **References**: two or three products whose look or tone they like, and one they don't.
3. **Constraints**: existing colours or logo to keep, accessibility needs, where it will be seen (phone in sunlight, office monitor, print).
4. **Voice**: formal or casual; "you" or "we"; emoji yes or no.

Then propose values. Discovery turns the user's words into a palette and typography, which is a proposal, not invention: write "Source: discovery round, <date>; colours proposed" in BRAND.md and keep that label until the user signs them off. Check with `python3 <skill>/scripts/contrast.py FG:BG ...`: every text/background pair (WCAG AA 4.5:1 body, 3:1 large text) and every meaningful UI edge (input borders, focus rings, icons: 3:1, WCAG 1.4.11). Decorative dividers are exempt. Write each ratio next to its colour in BRAND.md › Colour roles. Write the DESIGN.md token-name table, and the theme file if the plan includes it. Show BRAND.md and DESIGN.md for approval before any screen work.

Logos: suggest a text wordmark for v1. Only generate logo images if the user asks and a tool for it is installed (for example the user's own design or brand skills); for a commercial product, say a human designer should do the final mark.

## 4. Design system by platform

| Platform | Default | Guidelines ui-reviewer cites |
|---|---|---|
| React / Next web | Tailwind + shadcn/ui, tokens as CSS variables | WCAG 2.2 AA; vercel-labs `web-design-guidelines` |
| Other web frameworks | Tailwind + the framework's headless kit | WCAG 2.2 AA |
| Expo / React Native | Expo UI / platform components; a `theme.ts` token file | Apple HIG + Material 3 |
| SwiftUI | System components, semantic colours, SF Symbols | Apple HIG |
| Android / Compose | Material 3, dynamic colour decided yes/no | Material 3 |

Ask only if the user has a preference; otherwise use the default and write it in DESIGN.md.

## 5. Workflow it creates

- New screen or redesign: **ui-designer** makes 2-3 comps in `docs/design/<task>/` (only when the look is open or the screen is new). If the agent limit leaves no room for ui-designer (SKILL.md › Choosing agents › Limits), the main session makes the comps with the chosen design skill. The user picks one, the main session updates DESIGN.md, then the builder builds.
- After UI changes: **ui-reviewer** checks platform guidelines, accessibility, token use, and BRAND.md voice in user-facing copy.
- Copy: user-facing text follows BRAND.md voice; error and empty-state messages say what happened and what to do.
- `docs/design/LESSONS.md`: created by the main session the first time a design mistake is caught (not at harness time); one line per mistake, so it isn't repeated.
- Visual checks: one reduced contact sheet per check, light and dark, never a screenshot per state.

## 6. Tools for design

Pick at most one per job (see the catalogs for verification):
- Design source: `figma` plugin (if Figma). Project scope only if another Claude Code user needs it; a designer working in Figma itself doesn't.
- Making comps: `frontend-design` (web), or one of the user's own design skills already installed. Pick one and name it in CLAUDE.md › Tools. A user-scope skill isn't in the repo, so teammates won't have it: for a team, vendor it into `.claude/skills/` (vetted, at a commit) or use a plugin everyone installs.
- Browser or simulator checks: Playwright / Chrome DevTools (web), mobile-mcp or XcodeBuildMCP (mobile).
- Tokens to Figma (optional): only if the user wants design and code kept in sync both ways.

## 7. Write it down

- DESIGN.md: `## Visual world`, `## Tokens` (points to the theme file), `## Usage constraints`, `## Screens` (one section per screen), `## Do's and Don'ts`.
- BRAND.md (if any): positioning, voice, words, colour roles, typography, logo rules, source.
- CLAUDE.md `## Design`: names both files, the platform guidelines, and the project's deviations from skill defaults.
