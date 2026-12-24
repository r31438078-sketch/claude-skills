# Platform changes and store rules (checked 24 December 2026)

This file lists what changed recently in the main stacks and the rules that block a
release. Read the section for your stack before writing code. When a new major version
appears, add its own section, with the date and the link to its release notes.

To find what changed since your training data:
1. Get the current version (`versions.md`, or `scripts/versions.py`).
2. Open the official "what's new" page and the migration guide for each major version
   in between.
3. Note anything that is removed or newly on by default.
4. Build a minimal example before you change real code.

## TypeScript 7 (current 7.1)

Source: [Announcing TypeScript 7.0](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/)

**What changed**
- The compiler is now a native port written in Go. Full builds are typically 8 to 12
  times faster.
- Editors use it through the language server protocol.
- It installs as before: `npm install -D typescript`, then `npx tsc`.

**New defaults**
- `strict` is on.
- `module` is `esnext`.
- `target` is the newest stable ECMAScript version.
- `noUncheckedSideEffectImports` is on.

**Removed** (each is now a hard error)
- `target: es5` and `downlevelIteration`.
- `moduleResolution: node` (node10) and `classic`. Use `bundler` with a bundler, or
  `nodenext` for Node.
- The old module formats. Use `esnext` or `preserve`.
- `baseUrl`. Write `paths` relative to the project root instead.
- Setting `esModuleInterop` or `allowSyntheticDefaultImports` to false, or setting
  `alwaysStrict` to false.

**Behaviour to watch**
- If `tsconfig.json` sits outside `src`, set `rootDir: "./src"` to keep the output
  layout.
- Running `tsc file.ts` in a folder that has a tsconfig needs `--ignoreConfig`.

## ESLint 10

Source: [ESLint v10.0.0 released](https://eslint.org/blog/2026/02/eslint-v10.0.0-released/)

- Only the flat config is supported: `eslint.config.js`, `.mjs` or `.ts`. The old
  eslintrc system is gone:
  - `.eslintrc.*` and `.eslintignore` files are ignored. Put ignore patterns in
    `ignores` inside the config.
  - `/* eslint-env */` comments are now errors.
  - `ESLINT_USE_FLAT_CONFIG` has no effect.
- The config is looked up from each file's own folder, not from the current
  working directory.
- Node.js 20.19 or later is required. Versions 21 and 23 are not supported.
- JSX references are now tracked in scope analysis.
- Rule authors: use `context.cwd` and `context.filename`. The old `getCwd()` and
  `getFilename()` methods are removed.

## Next.js 16

Source: GitHub's [Next.js instructions](https://github.com/github/awesome-copilot)
(January 2026, written for 16.1). Confirm details in the Next.js upgrade guide.

- **Async request APIs.** `cookies()`, `headers()` and `draftMode()` are async, and
  `params` and `searchParams` are Promises. Always `await` them.
- **Caching.** Prefer Cache Components: `cacheComponents` together with the
  `'use cache'` directive, plus cache tags and lifetimes. In Server Actions, call
  `updateTag()` when the next read must see the write.
- **Removed.**
  - `next lint`. Run the ESLint CLI instead.
  - `serverRuntimeConfig` and `publicRuntimeConfig`. Use environment variables.
- **Security.** Check permissions on the server for every Server Action and Route
  Handler. Never trust client input.

## Vite 8

Source: [Announcing Vite 8](https://vite.dev/blog/announcing-vite8)

- Rolldown, a Rust bundler, replaces both esbuild and Rollup, for development and for
  production builds. Builds are up to 10 to 30 times faster.
- The plugin API stays compatible, and most plugins work unchanged. Check the Vite 8
  migration guide for edge cases.

## Node.js

Source: [Node.js 26.0.0](https://nodejs.org/en/blog/release/v26.0.0); endoflife.date.

- Node 26 is the newest LTS. Node 24 and 22 are still supported.
- Run production on an even-numbered LTS version. Odd-numbered versions are
  short-lived.
- New in Node 26:
  - the Temporal date and time API is on by default;
  - V8 14.6 and Undici 8;
  - several old stream and http internals were removed.

## Python 3.15

Source: [What's new in Python 3.15](https://docs.python.org/3.15/whatsnew/3.15.html)

**New features**
- Explicit lazy imports (PEP 810).
- Built-in `frozendict` (PEP 814) and `sentinel` (PEP 661) types.
- A `profiling` package with the Tachyon sampling profiler (PEP 799).
- Frame pointers on by default (PEP 831).
- Unpacking in comprehensions (PEP 798).
- Package startup configuration files (PEP 829).
- A stable ABI for free-threaded builds (PEP 803).
- A new `math.integer` module, an upgraded experimental JIT, and better error messages.

**Before you choose a Python version**
- Check every library's minimum. numpy 2.5 and scikit-learn 1.10 need Python 3.12 or
  later. FastAPI, pandas and PyTorch need 3.11 or later.
- For new projects, 3.13 to 3.15 are safe choices once their wheels exist.

## Expo SDK 58 and React Native 0.88

Source: [Expo SDK 58 changelog](https://expo.dev/changelog/sdk-58)

**What SDK 58 includes**
- It is built for iOS 27 and includes React Native 0.88.
- npm's latest `react-native` is 0.89, but Expo pins 0.88. Always add packages with
  `npx expo install`.

**iOS 27**
- iOS 27 requires the UIScene life cycle, and makes iPhone apps resizable.
- `npx expo prebuild` now generates `SceneDelegate.swift`. Migrate any custom
  `AppDelegate` code.

**Strict TypeScript API** (default since React Native 0.87)
- Deep imports from `react-native/Libraries/*` are type errors.
- Refs use instance types such as `ViewInstance`.
- A temporary opt-out exists through `customConditions`, but it goes away after
  React Native 0.89.

**Removed from React Native**
- `InteractionManager`. Use `requestIdleCallback`.
- The root `Touchable` export.
- The `NativeMethods` types.
- The Modal `animated` prop.
- Several `StatusBar` props.
- `ImageBackground` is deprecated: use a View with an absolutely positioned Image.

**Tooling**
- Node 22.13 or later on the 22 line, 24.3 or later on the 24 line, or Node 26.
- Compatible with the Android Gradle Plugin 9.
- SDK 58 does not support macOS yet.

## Android and Google Play

Source: [Target API level requirements](https://developer.android.com/google/play/requirements/target-sdk)

- **New apps and app updates** must target Android 16 (API level 36) or higher.
  Wear OS and Android Automotive apps need API 35 or higher. TV and XR apps have their
  own minimums.
- **Existing apps** must target API 35 or higher to stay available to new users on
  devices that run a newer Android version than the app targets.
- Build with Kotlin, Jetpack Compose, and Gradle with Kotlin DSL and version catalogs.
  Upload builds as Android App Bundles (.aab).

## Apple platforms

Sources: [Apple developer news, September 2026](https://developer.apple.com/news/?id=k1mtkt1k);
[Upcoming requirements](https://developer.apple.com/news/upcoming-requirements/)

- **SDK rules for uploads.** From April 2027, uploads to App Store Connect must be built
  with the iOS and iPadOS 27 SDK (Xcode 27). The tvOS, visionOS and watchOS 27 SDKs
  are required the same way. Since April 2026 the minimum has been Xcode 26 with the
  26 SDKs.
- **macOS.** macOS 27 runs only on Apple silicon. macOS 26 was the last version for
  Intel Macs.
- **Swift.** GitHub's Swift guide (MIT licence) sets these rules:
  - Use Swift 6 language mode with complete concurrency checking.
  - Mark UI code `@MainActor`.
  - Use `@Observable`, not `ObservableObject`.
  - Use `NavigationStack`.
  - Move SwiftData schema changes through `VersionedSchema` and a
    `SchemaMigrationPlan`.
  - Gate new APIs with `if #available`.
- **Building.** Building and signing iOS apps needs a Mac with Xcode, or a cloud
  builder such as EAS Build or Xcode Cloud.

## Flutter

- The current stable release is Flutter 3.50 with Dart 3.14 (released 21 December
  2026).
- Before upgrading, read Flutter's "breaking changes" page and run `dart fix --apply`.

## Long-term support picks (December 2026)

| Platform | Use for production |
|---|---|
| Node.js | 26 or 24 LTS |
| Java | JDK 25 LTS (Temurin). JDK 27 is not LTS. |
| .NET | .NET 10 LTS. .NET 11 is current but shorter-lived. |
| Django | 6.1 for new projects, 5.2 LTS for long support |
| Ubuntu (servers) | 24.04 or 26.04 LTS |
| Unity | 6000.7 LTS |
| PostgreSQL | 18, or 19 once it has had a few minor releases |
