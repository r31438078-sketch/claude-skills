---
name: code-any-app
description: Builds, extends, ports, upgrades or fixes any kind of app in any mainstream language - web apps and sites, iOS and Android apps, desktop apps, APIs and back ends, command-line tools, data and ML tools, games, browser extensions, bots and AI features. Picks the stack, checks current versions and official docs instead of trusting memory, reuses open-source code only under licences that allow it, routes to specialist skills, and proves the work builds, passes tests and runs before calling it done. Use for any coding request, even when only one feature, file or language is named.
---

# Code any app

Three rules come before any code:

1. **Current facts, not memory.** Versions, defaults and APIs change faster than
   training data. Check `references/versions.md` (dated) or run
   `scripts/versions.py`, and read the official docs for anything
   version-specific.
2. **Reuse, but legally and safely.** Prefer official templates, well-kept
   libraries and permissively licensed code. Record where each borrowed piece
   came from. Never copy code that has no licence.
3. **Evidence before claims.** Say "builds", "passes" or "fixed" only after you
   have run the command in this turn and read its output.

## 1. Understand the job

- If a project already exists, read it first: its manifests, README, CLAUDE.md
  or AGENTS.md, CI config and a few core files. Follow its stack and
  conventions. Never switch frameworks unasked.
- For a new app, settle these, asking only what the request leaves open and
  defaulting the rest:
  - who uses it, and on which devices (phone, desktop, browser);
  - whether it must work offline or sync;
  - what data it holds, and how sensitive that data is;
  - who hosts it, and at what cost;
  - whether it must go into the app stores;
  - which languages and accessibility needs apply.
- Write the plan in a few lines: features, screens or endpoints, data model,
  stack, and how each part will be checked.

## 2. Pick the stack

Prefer what the user or team already knows and runs. Otherwise start from these
defaults. They are current as of `references/versions.md`; the reasons and
alternatives are in `references/stack-chooser.md`.

| App | Default | Choose instead when |
|---|---|---|
| Web app | Next.js + React + TypeScript + Tailwind | Content site: Astro. Small SPA: Vite + React, Svelte or Vue. |
| Phone app (iOS and Android) | Expo (React Native) + TypeScript | Flutter, if the team knows Dart. Native Swift/SwiftUI or Kotlin/Compose for deep platform features. |
| Desktop app | Tauri 2 (web UI + Rust core) | Electron, when Node APIs or its ecosystem matter more than size |
| API or back end | TypeScript (Hono, or NestJS for large teams) or Python (FastAPI; Django when admin, auth and ORM are built in) | Go for small fast services. Java with Spring Boot, or C# with .NET, in shops that use them. |
| Database | PostgreSQL; SQLite for single-user, offline or embedded | Use the hosted Postgres the platform offers |
| Command-line tool | Python (Typer) or Go | Rust for speed or a single small binary |
| Data, ML, dashboards | Python with uv, pandas or polars, scikit-learn or PyTorch; Streamlit for quick apps | |
| Game | Godot (2D and 3D); Phaser or three.js in the browser | Unity for console or XR; Bevy for Rust |
| Browser extension | WXT (Manifest V3) | |
| Page inside Claude (artifact) | One HTML file. Read the artifacts guide first. | |
| AI features | Load the `claude-api` skill before writing any model call | |

## 3. Get current facts before coding

1. **Versions.**
   - If `references/versions.md` is more than about 3 months old, run
     `python3 scripts/versions.py`. To check just a few tools:
     `python3 scripts/versions.py npm:next pypi:fastapi eol:python flutter go`.
   - Pin what you install, and use the platform's own installer where one
     exists, for example `npx expo install`, which picks versions that match
     the SDK.
2. **Breaking changes.** Read `references/platforms.md`. It lists what changed
   recently: TypeScript 7 defaults, ESLint 10's flat config, Next.js 16,
   Vite 8, Expo SDK 58, Android API 36 and the iOS 27 SDK requirement, Python
   3.15, Node 26. For anything else, read the official "what's new" page and
   the migration guide for each major version you cross.
3. **APIs.**
   - Use `find-docs` for current library docs and examples.
   - Use `source-driven-development` to cite the docs behind each choice.
   - Read a package's real source in `node_modules` or `site-packages`, or
     with a shallow clone, when the docs are thin.
   - Use `ast-grep` for safe structural search and rewrite.
4. **A language or framework you know poorly.**
   1. Read its official tour or tutorial.
   2. Read its card in `references/languages.md`.
   3. Build the smallest working slice and test it.
   4. Use the free books in `references/reading-list.md` for depth.

## 4. Reuse code safely

The full rules are in `references/reuse-and-licences.md`. In short:

- **Where to look, in order:**
  1. official templates and examples;
  2. well-kept packages from the registry;
  3. GitHub repositories that are active, tested and licensed;
  4. small snippets.
- **Licences:**
  - MIT, BSD, ISC, Apache-2.0, Zlib, 0BSD and CC0 are fine. Keep the notice;
    for Apache, also keep the NOTICE file and mark your changes.
  - MPL-2.0 is fine per file.
  - GPL and AGPL code may go in only if the whole app can carry the same
    licence. AGPL also covers network use.
  - Code with no licence is all rights reserved: read it for ideas, but don't
    copy it.
- **Record provenance.** Add each borrowed piece to `THIRD_PARTY_NOTICES.md`
  with its repository, commit, licence and what you changed.
- **Read before running.** Read install scripts and build hooks from unknown
  sources before running them. Audit dependencies with `npm audit`,
  `pip-audit`, `osv-scanner`, `cargo audit` or `govulncheck`.

## 5. Build in small, checked steps

- Scaffold with the official starter (see `references/stack-chooser.md`), then
  commit.
- Build one feature at a time:
  1. write a test or a runnable check;
  2. watch it fail;
  3. write the code;
  4. watch it pass;
  5. run the app and use the feature.
- Keep files focused and small. Validate inputs at every boundary. Keep
  secrets in environment variables or the platform's secret store, never in
  code.
- **When something breaks, debug systematically:**
  1. reproduce it;
  2. read the whole error;
  3. check recent changes;
  4. trace the data;
  5. test one hypothesis at a time;
  6. fix the root cause and add a regression test.
- After three failed fixes, stop and question the design rather than trying a
  fourth.

## 6. Definition of done

Report each item as passed, failed or not checked, with the evidence.
`references/quality.md` has the commands per stack.

- [ ] Build: exit code 0. Type check: 0 errors. Lint: 0 errors.
- [ ] Tests pass, with counts shown. New behaviour has a test that failed
      before the change.
- [ ] The app was run and the changed feature was used. For a UI, a
      screenshot was taken and looked at (`run`, `agent-browser` or
      Playwright).
- [ ] UI: keyboard use, labels, contrast (WCAG 2.2 AA), and a phone-width
      layout.
- [ ] Security: the OWASP Top 10:2025 checks in `references/security.md`, no
      secrets in the repo, and authorisation on every server action.
- [ ] Dependencies are pinned and audited. Borrowed code is listed in
      `THIRD_PARTY_NOTICES.md`.
- [ ] README says how to install, run, test and deploy.

## 7. Hand off to specialist skills when installed

| Need | Skill |
|---|---|
| Library docs; citing sources | `find-docs`, `source-driven-development` |
| Structural search and refactor | `ast-grep` |
| Plan or architecture review | `engineering:system-design`, `engineering:architecture`, `grilling` |
| UI design and polish | `frontend-design`, `emil-design-eng`, `web-design-guidelines`, `design:accessibility-review` |
| React and Next.js | `vercel-react-best-practices`, `vercel-composition-patterns`, `vercel-react-view-transitions`, `shadcn`, `tailwind-design-system` |
| Deploy on Vercel | `vercel:*` skills |
| Animation | `gsap-*`, `framer-motion` |
| 3D, games, XR | `threejs*`, `bevy`, `unity:using-unity`, `meta-vr:*` |
| Charts and dashboards | `dataviz`, `d3-viz`, `data:*` |
| MCP servers | `mcp-builder` |
| Claude or LLM features | `claude-api` |
| Medical learning apps | `medical-learning-app` |
| Home-screen widgets | `anthropic-skills:android-widget-builder`, `anthropic-skills:iphone-widget-builder` |
| Review, tests, debugging | `code-review`, `security-review`, `simplify`, `engineering:testing-strategy`, `engineering:debug` |
| Running the app and taking screenshots | `run`, `agent-browser` |
| Expertise no installed skill covers | `skill-autopilot` |

## References

- `references/stack-chooser.md`: stacks by app type, with official starter
  commands.
- `references/versions.md`: current versions, dated, with how to refresh them.
- `references/platforms.md`: recent breaking changes and store rules.
- `references/languages.md`: one card per language: toolchain, tests, idioms,
  pitfalls.
- `references/reuse-and-licences.md`: finding code on GitHub, licences,
  provenance, supply chain.
- `references/security.md`: OWASP Top 10:2025, ASVS 5.0, MASVS, secrets.
- `references/quality.md`: tests, CI, accessibility, performance, and the
  commands behind the definition of done.
- `references/reading-list.md`: free books, official docs, and GitHub
  collections worth fetching.
- `scripts/versions.py`: prints current versions from npm, PyPI,
  endoflife.date, Flutter and go.dev.
