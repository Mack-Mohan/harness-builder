# Catalog: mobile app

Last verified: 2026-12-12. Re-verify each row before recommending it (`recommend.md` › 3). Also read `common.md`; if the app has its own backend, read `api-backend.md` too.

## Interview additions
- Framework: Expo (recommended for React Native), bare React Native, SwiftUI, Kotlin/Compose, Flutter?
- Platforms at launch: iOS, Android, both? Tablets?
- Dev loop: Expo Go, development builds, simulator, real device? Which device does the user test on? Development builds need `expo-dev-client` in the dependencies; if it's missing, add it to HANDOFF › Next.
- Native needs: push notifications, location (**background, with the screen locked?** Run tracking usually needs it, and it changes the security rules and store review), camera, health, payments / in-app purchase, offline.
- Store accounts ready (Apple Developer, Google Play)? Who submits?
- Usage conditions: one hand, outdoors in sunlight, gloves, poor network, older users.
- Design and brand: run `design-brand.md`.

## Plugins

| Plugin | Job | When |
|---|---|---|
| `expo` (expo/skills) | Expo Router, EAS Build/Update/Submit, upgrades, native UI, dev client | Any Expo project. Strongly recommended. |
| `typescript-lsp` | Types and navigation | React Native / Expo. |
| `xcode` (Apple, via `xcrun`) | Build, run and test schemes, SwiftUI previews | Native iOS, on a Mac with an Xcode that provides it. If `xcrun agent` isn't available, use XcodeBuildMCP. |
| `swift-lsp`, `kotlin-lsp` | Types and navigation | Native code. |
| `figma` | Frames, tokens, components | The design lives in Figma. |
| `sentry` | Crash and error reports | Once on TestFlight / internal testing. |
| Backend: `supabase`, `firebase` | Auth, DB, storage | Matches the backend (read-only, dev-scoped). |

## MCP servers (pinned, in `.mcp.json`)

| Server | Package | Job |
|---|---|---|
| mobile-mcp | `@mobilenext/mobile-mcp@<version>` (1.0.21 on 2026-12-12) | Drive iOS simulators, Android emulators and real devices: tap, type, screenshot. One tool for both platforms. |
| XcodeBuildMCP | `xcodebuildmcp@<version>` (2.7.0) | iOS build, run, simulator control, logs, when the `xcode` plugin isn't available. |

Pick one device-driving tool. Screenshots are expensive (~8k tokens each): one reduced contact sheet per check.

CLI instead of MCP: `eas`, `npx expo`, `xcodebuild`, `xcrun simctl`, `adb`, `gradle`, `fastlane`, `maestro`.

Flutter: no verified catalog entries yet. Use the `flutter` and `dart` CLIs, and search the marketplace at run time.

## Skills

| Skill | Source | Job |
|---|---|---|
| `react-native-best-practices`, `upgrading-react-native`, `react-navigation` | callstackincubator/agent-skills | Bare React Native (Expo users get most of this from the expo plugin). |
| `react-native-skills` | vercel-labs/agent-skills | RN performance and patterns; overlaps with the above, so pick one set. |

Don't use: web UI kits (shadcn, Tailwind-only skills), web design skills for native screens.

## Agents
- **planner**, **mobile-dev** (builder template). Add **api-dev** if the backend lives in the same repo.
- **ui-designer**: new screens as comps (HTML at phone viewport, light and dark).
- **ui-reviewer**: `{{PLATFORM_GUIDELINES}}` = "Apple HIG and Material 3"; usage check = the conditions from the interview (one hand, sunlight, gloves), 44pt / 48dp targets, dynamic type to the largest size.
- **security-reviewer**: almost always (location, contacts, health, photos, accounts). `{{SECURITY_CHECKS}}` for mobile:
  - Tokens in Keychain / Keystore (`expo-secure-store`), never AsyncStorage or plain files; nothing secret in the bundle or `EXPO_PUBLIC_*`.
  - Every permission is requested at the moment of need, with a purpose string that matches the real use; denied permission has a working fallback.
  - Location: foreground only unless background is a stated MVP need (then: a visible indicator while tracking, stops when the activity ends, justified in the store listing); precision no higher than the feature needs; not logged; retention stated and enforced.
  - Live sharing (location, activity): links are unguessable (≥128 bits), expire, can be revoked at once, and show the sharer that sharing is on; the viewer sees only what was shared.
  - Deep links and URL schemes validate their input; no auth tokens in URLs.
  - Account deletion removes server data (both stores require it); privacy manifest / Data safety form match the code.
  - With a backend: the api-backend checks (object-level authorization, row policies).
- **release**: EAS / fastlane builds, store metadata, version bumps. `{{RELEASE_CMDS}}` = `eas build`, `eas submit`, `eas update --branch production`, `fastlane`.

## Enforcement
- Pre-commit: `lint` + `tsc --noEmit` (RN/Expo); `swiftlint` (iOS); `ktlint` or `detekt` (Android).
- `permissions.ask`: `eas build*` (spends credits), `eas submit*`, `eas update*`, and their wrapped forms `npx eas*`, `npx eas-cli*`; `fastlane*`, `bundle exec fastlane*`, `xcrun altool*`, `xcrun notarytool*`, store uploads, DB push/reset.
- `permissions.allow`: lint, typecheck, `npx expo start*`, `xcrun simctl list*`, `adb devices*`, git read commands.

## UI and design defaults
- Native/platform components first; follow HIG on iOS and Material 3 on Android unless DESIGN.md says otherwise.
- Touch targets 44pt (iOS) / 48dp (Android); safe areas; dynamic type; dark mode as DESIGN.md decides (interview default: follow the system); reduce motion; VoiceOver/TalkBack labels.
- Tokens in one theme file (`{{THEME_FILE}}`, e.g. `src/theme.ts`); no hardcoded colours or sizes.
- Every screen: loading, empty, error, offline and permission-denied states.
- Write deviations from platform defaults in CLAUDE.md ("project rules win") so agents don't undo them.

## Testing
- Unit: Jest + React Native Testing Library; XCTest; JUnit.
- E2E: Maestro flows (YAML, CLI, both platforms), or Detox for RN; XCUITest / Espresso for native.
- Real-device check before every store build; write the device matrix in HISTORY.md, not device IDs in git.

## CI
- Lint, typecheck and unit tests on Linux runners (cheap).
- Builds: EAS Build triggered on tags or manually, not every PR (credits). macOS runners cost ~10x Linux minutes; use them only for native iOS tests.

## Security and privacy
- Everything in the app bundle is public (`EXPO_PUBLIC_*`, `Info.plist`, JS bundle): only publishable keys.
- Tokens in Keychain / Keystore (`expo-secure-store`), never AsyncStorage.
- Every permission prompt has a purpose string that matches real use; ask at the moment of need.
- iOS privacy manifest (`PrivacyInfo.xcprivacy`) and Play Data safety form match what the app collects.
- Location, health and contacts: collect the minimum, say how long it's kept, make it deletable (account deletion is required by both stores).

## Release and monitoring
- Internal testing first (TestFlight / Play internal track); store submission needs the user's OK each time.
- OTA updates (`eas update`) only for JS-only changes, to a named channel; native changes need a new build.
- Version and build numbers bumped by the release agent; release notes per build.
- Crash reporting with source maps / dSYMs uploaded.

## Non-goal candidates to offer
Tablet layouts; a web version; the second platform at v1; offline sync; widgets, watch and car apps; in-app purchases; social login beyond one provider.

## "Just pick" defaults
Expo: the expo + typescript-lsp plugins, mobile-mcp; planner, mobile-dev, security-reviewer, ui-reviewer. Add ui-designer only if no human designer owns the look; release once store builds start. Native iOS: xcode (or XcodeBuildMCP) + swift-lsp instead of expo.
