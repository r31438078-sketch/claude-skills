# Stack chooser

Start from what the user already has. These defaults are for a new project.
Each line gives the default, why it is chosen, the alternatives, and the
official way to start. Starter commands change: if one fails, open the
framework's "getting started" page rather than guessing. Versions are in
`versions.md`.

## Web

- **Web app with logins, data and server code:** Next.js (App Router) +
  React + TypeScript + Tailwind CSS.
  - Why: the largest ecosystem, server and client code in one project, and it
    deploys almost anywhere.
  - Start: `npx create-next-app@latest`.
  - Alternatives:
    - SvelteKit (`npx sv create`): less code, fast.
    - Nuxt (`npm create nuxt@latest`): for Vue teams.
    - Angular (`ng new`, from `@angular/cli`): for large enterprise teams.
- **Content site, docs or blog:** Astro (`npm create astro@latest`). It ships
  almost no JavaScript by default and can host islands of React, Svelte or Vue.
- **Small single-page app or tool:** Vite (`npm create vite@latest`) with
  React, Svelte or Vue. A single static HTML file is fine for a one-screen
  tool.
- **Installable or offline web app (PWA):** add `vite-plugin-pwa` (Workbox) for
  the service worker and Dexie (IndexedDB) for local data. Test offline in
  the browser's dev tools.
- **Styling:**
  - Tailwind CSS 4 is configured in CSS (`@import "tailwindcss";` and
    `@theme`), with the `@tailwindcss/vite` plugin. There is no
    `tailwind.config.js` by default.
  - For components, use shadcn/ui: it copies the source into your project.

## Phone apps (iOS and Android)

- **Default:** Expo (React Native) + TypeScript + Expo Router.
  - Why: one codebase for iOS, Android and web, with over-the-air updates.
    EAS builds iOS apps in the cloud without a Mac.
  - Start: `npx create-expo-app@latest`. Add libraries with `npx expo install`
    so that their versions match the SDK.
  - Expo's own skills (expo/skills, MIT licence) cover Router, native UI,
    EAS Build, Submit, Update and SDK upgrades. Install them with
    `skill-autopilot` when doing serious Expo work.
- **Flutter** (`flutter create`), with Dart: one codebase, consistent UI, fast
  rendering. Choose it when the team knows Dart or wants identical pixels on
  every platform.
- **Native:**
  - Swift with SwiftUI (Xcode, needs a Mac), or Kotlin with Jetpack Compose
    (Android Studio, "Empty Activity" template).
  - Choose native for deep platform features, the best performance, widgets
    and watch apps, or a team that is already native.
- **An existing web app turned into a store app:** Capacitor (`@capacitor/core`,
  then `npx cap init`). Expect web-like performance.
- **Store rules:** `platforms.md` gives the Android target API level and the
  iOS SDK deadline. Plan signing, privacy labels and review time from the
  start.

## Desktop

- **Tauri 2** (`npm create tauri-app@latest`): web UI with a Rust core. It
  gives small installers, a permission system, and mobile targets as well.
- **Electron** (`npx create-electron-app@latest`, Electron Forge): a full
  Chromium plus Node. It is bigger, but mature, and has every Node API.
- **Native:** .NET (WinUI 3 or MAUI) on Windows; SwiftUI on macOS; Qt (C++ or
  Python) for cross-platform native widgets.
- **Python desktop tools:** Flet, or Toga with Briefcase (BeeWare) for
  packaging.

## APIs and back ends

- **TypeScript:**
  - Hono (`npm create hono@latest`): small, fast, standard Request and
    Response, and runs on Node, Bun, Deno and edge platforms.
  - NestJS (`nest new`, from `@nestjs/cli`): structured modules for large
    teams.
  - Express 5: the classic, minimal choice.
  - Validate with Zod. For the database, use Drizzle (SQL-first) or Prisma
    (schema-first).
- **Python:**
  - FastAPI: typed, async, OpenAPI docs built in. Start with
    `uv init api && cd api && uv add "fastapi[standard]"`, then run
    `uv run fastapi dev main.py`.
  - Django: admin, auth, ORM and migrations built in. Start with
    `uv init web && cd web && uv add django`, then
    `uv run django-admin startproject config .`. (Django refuses project
    names that clash with Python modules, such as `site` or `test`.)
  - Flask or Litestar for small services. SQLAlchemy 2 + Alembic for the
    database. Pydantic for data models.
- **Go:** `go mod init example.com/app`. The standard library `net/http` with
  its newer routing patterns is often enough. It builds a single binary that
  is easy to deploy.
- **Java:** Spring Boot, created at start.spring.io. Use the newest LTS JDK.
- **C#:** ASP.NET Core (`dotnet new webapi`) on the current LTS .NET.
- **PHP:** Laravel (`composer create-project laravel/laravel app`).
- **Ruby:** Rails (`rails new app`).
- **Real time:** WebSockets or server-sent events. Choose a host that keeps
  connections open, or use a managed service.
- **Auth:** use a maintained library or service: better-auth, Auth.js,
  Supabase Auth, Firebase Auth, Clerk, Django auth or ASP.NET Identity.
  Never write your own password hashing or token signing.

## Data and storage

- **PostgreSQL** by default. For a new production cluster, prefer the newest
  major version that already has a few minor releases.
- **SQLite** for single-user, embedded, offline or edge apps. On phones:
  expo-sqlite, or sqflite or drift in Flutter. In the browser: IndexedDB via
  Dexie.
- **Redis** (or Valkey) for caches and queues. Use a document store such as
  MongoDB only when the data really is document-shaped.
- **Migrations** are always in code (Drizzle Kit, Prisma Migrate, Alembic,
  Django migrations). Never change the schema by hand in production.

## Command-line tools

- **Python:**
  - Typer, or Click.
  - Package with `uv init --package`, then `uv build`.
  - For one-file scripts, declare dependencies in PEP 723 metadata at the top
    of the file and run them with `uv run script.py`.
- **Go:** the standard `flag` package, or Cobra. Builds one static binary per
  platform.
- **Rust:** clap. Fast, with a single binary.
- **Node:** Commander, or the built-in `util.parseArgs`. Publish to npm.
- **Terminal UIs:** Textual (Python), Bubble Tea (Go), Ratatui (Rust).

## Data, ML and dashboards

- Python with uv:
  - pandas or polars for tables;
  - scikit-learn for classic ML, PyTorch for deep learning;
  - Hugging Face `transformers` for pretrained models;
  - Streamlit for quick internal apps.
- Check that the libraries support the Python version you pick:
  `versions.md` lists each package's minimum.
- Notebooks are for exploring. Move code that will be reused into modules with
  tests.

## Games and 3D

- **Godot 4:** free, light, with 2D and 3D. Scripts are in GDScript, or C#.
  Exports to desktop, mobile and web.
- **Unity 6 (LTS):** console, XR and the asset store. Mind the licence terms.
- **In the browser:**
  - Phaser 4 (`npm create @phaserjs/game@latest`) for 2D;
  - three.js for 3D (the `threejs*` skills);
  - PixiJS for fast 2D rendering.
- **Rust:** Bevy (the `bevy` skill).

## Extensions, bots and add-ons

- **Browser extension:** WXT (`npx wxt@latest init`). It builds Manifest V3
  extensions for Chrome, Edge and Firefox from one codebase. Ask for the
  fewest permissions possible.
- **VS Code extension:** `npx --package yo --package generator-code -- yo code`.
- **Chat bots:** use the platform's official SDK (Slack Bolt, discord.js,
  python-telegram-bot). Keep tokens in secrets, and verify webhook signatures.
- **MCP server:** the `mcp-builder` skill. The official SDKs are
  `@modelcontextprotocol/sdk` (TypeScript) and `mcp` (Python).

## Pages inside Claude (artifacts)

When the claude-artifacts tools are present, call their `guide` tool first
(topics: pages, then design). It gives the rules a page must meet and how to
publish. Use `describe_capabilities` before using storage, uploads or
connectors.

## Hosting, in brief

| What | Easy defaults |
|---|---|
| Static site or SPA | GitHub Pages, Cloudflare Pages, Netlify, Vercel |
| Next.js | Vercel (the `vercel:*` skills), or any Node host or container |
| API, container | Fly.io, Render, Railway, Google Cloud Run, a VPS with Docker |
| Python ML demo | Hugging Face Spaces, Streamlit Community Cloud |
| Phone apps | EAS Build and Submit (Expo), Play Console, App Store Connect with TestFlight |
| Database | Neon, Supabase or another managed Postgres; Turso for SQLite at the edge |
