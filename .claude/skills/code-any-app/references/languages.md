# Language cards

Each card covers:
- **Toolchain**: how to install and manage it;
- **Check**: format, lint, types and tests;
- **Idioms**: what good code in that language looks like;
- **Pitfalls**: mistakes to avoid.

Versions are in `versions.md`. Formatters and linters always win over personal style.

## TypeScript and JavaScript

- **Toolchain**
  - Node LTS (26 or 24), Bun or Deno.
  - npm, or pnpm for monorepos. Commit the lockfile, and install in CI with
    `npm ci`.
- **Check**
  - `tsc --noEmit` (TypeScript 7: strict by default).
  - Lint with ESLint 10 (flat config) plus typescript-eslint, and format with
    Prettier. Or use Biome alone for both.
  - Test with Vitest, and Playwright for end-to-end.
- **Idioms**
  - ES modules.
  - `const` by default.
  - `unknown` and narrowing, never `any`.
  - Discriminated unions for state.
  - Validate input at every boundary (Zod).
  - `async`/`await`, with errors handled at the edges.
  - Small pure functions.
- **Pitfalls**
  - Unawaited (floating) promises.
  - `==` instead of `===`.
  - Mutating React state.
  - Time zones: use the Temporal API on Node 26, or a date library.
  - Floating-point money: store whole minor units.
  - `JSON.parse` without validating the result.
  - Huge client bundles.

## Python

- **Toolchain**
  - Python 3.13 to 3.15, managed with uv:
    - `uv init` to start a project;
    - `uv add` and `uv remove` for dependencies;
    - `uv run` to run anything;
    - `uv lock` and `uv sync` for the lockfile.
  - Put development tools in `[dependency-groups]`.
  - For one-file scripts, declare dependencies in PEP 723 metadata.
  - Don't activate virtual environments by hand.
- **Check**
  - `ruff check` and `ruff format`.
  - Type check with mypy, pyright or ty.
  - Test with pytest, plus Hypothesis for property-based tests.
- **Idioms**
  - Type hints on all public functions.
  - Dataclasses, or Pydantic models at I/O boundaries.
  - `pathlib`, f-strings and context managers.
  - `logging`, not print, in libraries.
  - A small `main()` entry point.
- **Pitfalls**
  - Mutable default arguments.
  - Late-binding closures in loops.
  - Blocking calls inside async code.
  - Floats for money: use `Decimal`.
  - Naive datetimes: use `zoneinfo` and timezone-aware values.
  - Catching bare `except:`.

## Go

- **Toolchain**
  - `go mod init` to start, `go mod tidy` to clean up.
  - The standard library comes first.
- **Check**
  - `gofmt`, `go vet`, and staticcheck or golangci-lint.
  - `go test -race ./...`, with table-driven tests.
- **Idioms** (from GitHub's Go instructions, MIT licence)
  - Keep it simple and clear.
  - Return early to keep the happy path left-aligned.
  - Make zero values useful.
  - Package names are short, lowercase and singular; avoid `util` and `common`.
  - Don't stutter: `http.Server`, not `http.HTTPServer`.
  - Errors are values. Wrap them with `fmt.Errorf("doing x: %w", err)` and inspect
    them with `errors.Is` and `errors.As`.
  - Pass `context.Context` as the first parameter.
  - Accept interfaces and return structs. Keep interfaces small.
- **Pitfalls**
  - Goroutines that never stop: give each one a context or a done channel.
  - Data races: run tests with `-race`.
  - Writing to a nil map.
  - Ignored errors.
  - `defer` inside long loops.

## Rust

- **Toolchain**
  - rustup and cargo, with edition 2024.
- **Check**
  - `cargo fmt`.
  - `cargo clippy -- -D warnings`.
  - `cargo test`.
- **Idioms**
  - `Result` with `?`. Use `thiserror` in libraries and `anyhow` in applications.
  - serde for data formats.
  - Enums instead of boolean flags.
  - Iterators instead of index loops.
  - `&str` parameters, and borrowing rather than cloning.
  - Split `lib.rs` from `main.rs`.
  - tokio for async I/O, rayon for CPU-bound parallel work.
- **Pitfalls**
  - `unwrap()` or `expect()` on production paths.
  - Cloning everything to silence the borrow checker.
  - Blocking calls inside async code.
  - `Rc<RefCell<…>>` everywhere.
  - `unsafe` without a `// SAFETY:` comment.

## Kotlin (Android)

- **Toolchain**
  - Android Studio.
  - Gradle with Kotlin DSL and version catalogs.
  - Target API 36 for Google Play.
- **Check**
  - ktlint or detekt.
  - Android Lint.
  - Unit tests on the JVM; Compose UI tests on an emulator.
- **Idioms**
  - Jetpack Compose with Material 3.
  - Immutable UI state in a ViewModel, exposed as a `StateFlow`.
  - Sealed classes for screen states.
  - Coroutines inside `viewModelScope`.
  - Room for local data, and Hilt for dependency injection.
  - `val` over `var`, and null safety (`?.`, `?:`).
- **Pitfalls**
  - The `!!` operator.
  - `GlobalScope`.
  - Disk or network work on the main thread.
  - Leaking an Activity context.
  - Recomposition storms from unstable parameters.

## Swift (iOS, macOS)

- **Toolchain**
  - Xcode 27, which App Store uploads need from April 2027.
  - Swift Package Manager.
- **Check**
  - swift-format or SwiftLint.
  - Swift Testing (`@Test`) or XCTest.
  - Run in the simulator.
- **Idioms** (from GitHub's Swift guide, MIT licence)
  - Swift 6 language mode with complete concurrency checking.
  - `async`/`await`, `TaskGroup` and `AsyncStream`. No new Grand Central Dispatch
    (GCD) code.
  - `@MainActor` on UI code.
  - `@Observable` state.
  - `NavigationStack`.
  - Small `View` structs.
  - Stable identity in `ForEach`.
  - SwiftData migrations through a `SchemaMigrationPlan`.
  - Accessibility labels, and Dynamic Type support.
- **Pitfalls**
  - Force unwraps, `try!` and `as!`.
  - Silencing concurrency errors with `@unchecked Sendable`.
  - Heavy work inside `body`.
  - Creating `UUID()` inside `body`.

## Dart and Flutter

- **Toolchain**
  - Flutter 3.50 with Dart 3.14.
  - `flutter create` to start, `flutter pub add` for packages.
- **Check**
  - `dart format`.
  - `dart analyze`, with the recommended lints.
  - `flutter test` for unit tests, and `integration_test` for app flows.
- **Idioms**
  - Follow Effective Dart naming:
    - `UpperCamelCase` for types;
    - `lowerCamelCase` for members;
    - `snake_case` for file names.
  - Sound null safety.
  - `const` widgets.
  - Small widgets.
  - One state-management approach for the whole app: Riverpod, Bloc or Provider.
- **Pitfalls**
  - Rebuilding large widget trees.
  - Using a `BuildContext` after an `await` without checking `mounted`.
  - Calling `setState` after `dispose`.
  - Doing heavy work in `build`.

## Java

- **Toolchain**
  - JDK 25 LTS.
  - Maven or Gradle.
  - Spring Boot for services.
- **Check**
  - Spotless with google-java-format.
  - Error Prone or SpotBugs.
  - Tests with JUnit Jupiter, AssertJ and Testcontainers.
- **Idioms**
  - Records for data.
  - Sealed interfaces with pattern-matching `switch`.
  - `Optional` for return values only.
  - try-with-resources.
  - Virtual threads for blocking I/O.
  - Immutability.
- **Pitfalls**
  - Null handling.
  - Swallowed exceptions.
  - Mutable statics.
  - N+1 queries in JPA.
  - Blocking calls in reactive code.

## C# and .NET

- **Toolchain**
  - .NET 10 LTS.
  - `dotnet new` to start, NuGet for packages.
- **Check**
  - `dotnet format`.
  - Analyzers on, with `<Nullable>enable</Nullable>` and warnings as errors.
  - Tests with xUnit, NUnit or MSTest.
- **Idioms**
  - Nullable reference types.
  - Records.
  - `async` all the way down.
  - The built-in dependency injection.
  - Minimal APIs.
  - `IOptions<T>` for settings.
  - LINQ, used with care.
- **Pitfalls**
  - `async void`.
  - `.Result` or `.Wait()`, which can deadlock.
  - A new `HttpClient` per request: use `IHttpClientFactory`.
  - EF Core tracking surprises.

## PHP

- **Toolchain**
  - PHP 8.5 or 8.6.
  - Composer.
  - Laravel 13.
- **Check**
  - Pint or PHP-CS-Fixer.
  - PHPStan (Larastan for Laravel).
  - Tests with Pest or PHPUnit.
- **Idioms**
  - `declare(strict_types=1)`.
  - Typed properties and enums.
  - Form requests for validation.
  - Eloquent or prepared statements.
  - Queues for slow work.
- **Pitfalls**
  - `eval`.
  - Building SQL with string concatenation.
  - Mass-assignment holes.
  - Debug mode left on in production.

## Ruby

- **Toolchain**
  - Ruby 4.0.
  - Bundler.
  - Rails 8.1. Rails 8 includes Solid Queue, Solid Cache, Solid Cable, and Kamal for
    deployment.
- **Check**
  - RuboCop.
  - Tests with RSpec or Minitest.
- **Idioms**
  - Convention over configuration.
  - Thin controllers.
  - Strong parameters.
  - Background jobs for slow work.
- **Pitfalls**
  - N+1 queries: use `includes`.
  - Heavy callbacks.
  - Monkey-patching core classes.

## SQL

- Use parameterised queries only.
- Keep the schema in migrations.
- Enforce rules in the database with constraints: `NOT NULL`, `UNIQUE`, foreign keys
  and `CHECK`.
- Index foreign keys and the columns you filter on. Read the `EXPLAIN` output for slow
  queries.
- Use transactions for multi-step changes.
- Store times as UTC timestamps (`timestamptz` in PostgreSQL).
- Avoid `SELECT *` in application code.

## Shell (bash)

- Start scripts with `set -euo pipefail`.
- Quote every variable.
- Check scripts with shellcheck.
- Pass arguments as arrays, never as concatenated strings.
- Past about 50 lines, or once the script needs data structures, switch to Python or Go.

## C and C++

- **Toolchain**
  - CMake, with vcpkg or Conan for packages.
  - C++20 or C++23.
- **Check**
  - clang-format and clang-tidy.
  - AddressSanitizer and UndefinedBehaviorSanitizer in tests.
- **Idioms**
  - RAII.
  - Smart pointers.
  - `std::span` and `std::string_view`.
- **Pitfalls**
  - Raw `new` and `delete`.
  - Unchecked buffers.
  - For new systems code that must be memory-safe, consider Rust.

## HTML and CSS

- Use semantic elements and landmarks, labels on every form field, and real buttons
  and links.
- In CSS:
  - custom properties for design tokens;
  - container queries;
  - logical properties;
  - `prefers-reduced-motion`.
- Give images `width`, `height` and `alt`. Use AVIF or WebP, with responsive `srcset`.
- Self-host fonts, or use system font stacks.
