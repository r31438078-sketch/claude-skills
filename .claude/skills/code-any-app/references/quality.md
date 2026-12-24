# Quality: tests, CI, accessibility, performance

The definition of done in `SKILL.md` asks for evidence. This file gives the commands
that produce it.

When you report a result:
- run the command in this turn;
- read its output;
- quote the counts (for example "142 passed, 0 failed", "0 type errors");
- report anything not run as "not checked".

## Commands per stack

| Stack | Type check / lint | Tests | Build / run |
|---|---|---|---|
| TypeScript (web) | `npx tsc --noEmit`; `npx eslint .` (or `npx biome check .`) | `npx vitest run`; `npx playwright test --trace off` | `npm run build`; `npm run dev` |
| Next.js | as above (run ESLint directly: `next lint` is gone in 16) | as above | `npx next build`; `npx next start` |
| Expo | `npx tsc --noEmit`; `npx expo lint`; `npx expo-doctor` | `npx jest` (jest-expo preset) | `npx expo start`; `npx expo export` to check bundling; `eas build` for store builds |
| Python | `uv run ruff check .`; `uv run ruff format --check .`; `uv run mypy .` (or pyright or ty) | `uv run pytest -q` | `uv run <entry>`; `uv build` |
| Go | `go vet ./...`; `staticcheck ./...` | `go test -race ./...` | `go build ./...` |
| Rust | `cargo clippy --all-targets -- -D warnings`; `cargo fmt --check` | `cargo test` | `cargo build --release` |
| Kotlin / Android | `./gradlew lint ktlintCheck` (or `detekt`) | `./gradlew test`; `./gradlew connectedAndroidTest` (needs an emulator) | `./gradlew assembleDebug`; `./gradlew bundleRelease` |
| Swift / iOS | SwiftLint; build with warnings as errors | `swift test`, or `xcodebuild test -scheme <App> -destination 'platform=iOS Simulator,name=<device>'` | Xcode, or `xcodebuild build` (needs a Mac) |
| Flutter | `dart format --set-exit-if-changed .`; `flutter analyze` | `flutter test`; `flutter test integration_test` | `flutter run`; `flutter build apk`, `ipa` or `web` |
| Java | `./mvnw -q verify` (Spotless, Error Prone or SpotBugs) | `./mvnw test` or `./gradlew test` | `./mvnw package` |
| .NET | `dotnet format --verify-no-changes`; analyzers with warnings as errors | `dotnet test` | `dotnet build -c Release`; `dotnet run` |
| PHP / Laravel | `vendor/bin/pint --test`; `vendor/bin/phpstan analyse` | `vendor/bin/pest` (or `php artisan test`) | `php artisan serve` |
| Ruby / Rails | `bundle exec rubocop` | `bin/rails test`, or `bundle exec rspec` | `bin/rails server` |

**What each kind of test is for**
- **Unit tests** cover pure logic: calculators, reducers, parsers, schedulers.
- **Integration tests** cover the database, the API and auth together. Use
  Testcontainers, or a throwaway SQLite or Postgres database.
- **End-to-end tests** cover the main user journeys only. They are slow, so keep
  them few.

**Test the edges:** empty input, maximum sizes, unicode, time zones and daylight
saving changes, offline and slow networks, permission denied, double submits,
and the error paths.

## Minimal CI (GitHub Actions)

```yaml
name: ci
on: [push, pull_request]
permissions: { contents: read }
jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@<full-sha>    # pin actions by commit SHA
      - uses: actions/setup-node@<full-sha>
        with: { node-version: 24, cache: npm }
      - run: npm ci
      - run: npx tsc --noEmit
      - run: npx eslint .
      - run: npx vitest run
      - run: npm run build
```

- Use the same shape for other stacks: set up the toolchain, install from the
  lockfile, then lint, type check, test and build.
- Check workflow files with `actionlint` and `zizmor`.
- Never echo secrets in CI logs.
- Workflows triggered by forks get no secrets.

## Accessibility: WCAG 2.2 level AA

**Must-haves:**
- **Semantics.** Use real elements (`button`, `a`, `label`, headings in order, and
  landmarks), and give every form field a visible label.
- **Keyboard.** Everything works with Tab, Enter, Space, Escape and the arrow
  keys; focus is always visible; focus is not hidden behind sticky headers
  (2.4.11); and there are no keyboard traps.
- **Contrast.** 4.5:1 for normal text; 3:1 for large text, icons and the
  boundaries of controls.
- **Targets.** At least 24×24 CSS pixels (2.5.8). Use 44 or 48 points on touch
  screens as house style.
- **Dragging.** Anything done by dragging has a single-pointer alternative
  (2.5.7).
- **Authentication.** No memory or puzzle tests at login (3.3.8). Allow
  pasting and password managers.
- **Forms.** Don't ask users to type the same information twice in a flow
  (3.3.7). Errors name the field and say how to fix it.
- **Media.** Captions for video, a transcript for audio, alt text for images
  that carry meaning, and `alt=""` for decorative ones.
- **Motion.** Respect `prefers-reduced-motion`. No more than 3 flashes per
  second.
- **Zoom and reflow.** The layout works at 320 CSS pixels wide and at 200% text
  size.

**Tools**
- Automated checks: `@axe-core/playwright` in end-to-end tests, or Lighthouse's
  accessibility audit. These catch only about a third of issues.
- Manual checks:
  - one pass using only the keyboard;
  - one pass with a screen reader: VoiceOver (macOS and iOS), TalkBack
    (Android) or NVDA (Windows).
- On mobile, set `accessibilityLabel` or `contentDescription`, and support
  Dynamic Type and font scaling.

## Performance

**Web: the Core Web Vitals,** measured at the 75th percentile of page loads.

| Metric | Good | Usual fixes |
|---|---|---|
| LCP (largest contentful paint) | 2.5 s or less | Server-render or prerender; preload the hero image; use modern image formats with sizes set; use a CDN |
| INP (interaction to next paint) | 200 ms or less | Ship less JavaScript; split long tasks; move heavy work off the main thread; avoid re-render storms |
| CLS (cumulative layout shift) | 0.1 or less | Set `width` and `height` on media; reserve space for ads and embeds; load fonts with `font-display` and matched fallbacks |

- Measure with Lighthouse (mobile preset), PageSpeed Insights or the
  `web-vitals` library.
- Keep bundles in check with the bundler's analyser.
- Cache with immutable hashed assets.

**Mobile**
- Cold start under about 2 seconds on a mid-range phone.
- Lists scroll smoothly: use a virtualised list such as FlashList or
  `ListView.builder`.
- Images are sized for the screen.
- Check bundle and app size before each release.
- Profile with the platform tools (Xcode Instruments, Android Studio profilers,
  Flutter DevTools, React Native DevTools).

**APIs**
- Set response time targets, such as p95 under 300 ms for reads.
- Add indexes for the queries you actually run, and check them with
  `EXPLAIN ANALYZE`.
- Paginate.
- Use timeouts and retries with backoff.
- Load test the critical paths with k6 or Locust before launch.

## Seeing it work

Tests pass, but does it work? Run the app and use the change:
- **Web.** Use the `run` or `agent-browser` skills, or Playwright: open the page,
  click through the feature, take a screenshot and look at it. Check the
  console for errors.
- **CLI.** Run it with real arguments, a bad argument and `--help`.
- **API.** Call it with `curl`, with and without auth, and with bad input.
- **Mobile.** Use the simulator or emulator, or Expo Go or a development build
  on a device. Where a device is needed and not available, say so.
