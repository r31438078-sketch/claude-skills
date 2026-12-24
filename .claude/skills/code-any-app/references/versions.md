# Current versions (checked 24 December 2026)

This file is a snapshot. Versions move every week, so treat it as a starting
point and check before you pin anything.

**To refresh:**
1. Run `python3 scripts/versions.py` from this skill's folder.
2. Replace the tables under "Latest versions" with its output.
3. Update the date in the title, and check the notes below still hold.

To check single tools, name them: `python3 scripts/versions.py npm:next pypi:django eol:postgresql flutter go`.

## Notes the script cannot see

- **Pin what the platform pins.** Expo SDK 58 ships React Native 0.88, even though npm's
  newest `react-native` is 0.89. Add packages with `npx expo install`. Flutter pins its Dart
  version. Next.js pins its React version range.
- **Newest is not always the production pick.**
  - Java: JDK 27 is current, but JDK 25 is the LTS.
  - .NET: .NET 11 is current, but .NET 10 is the LTS.
  - Node.js: odd-numbered releases are short-lived; use an even-numbered LTS.
  - PostgreSQL: a new major version is safest after a few minor releases.
- **Python minimums.** Check each library's minimum Python version in the table: numpy and
  scikit-learn need 3.12 or later, while pandas, FastAPI and PyTorch need 3.11 or later.
- **Alpha versions (0.x).** Packages such as drizzle-orm and wxt are still on 0.x versions.
  A minor release there can break things, so pin the exact version.
- **"Latest" is what the registry calls latest.** The script reads npm's `latest` tag and
  PyPI's newest release. It skips prereleases unless a project tags one as latest.
- **Store and SDK rules** (Android target API, the iOS SDK deadline) are in `platforms.md`.

## Latest versions

### Runtimes and languages

| Tool | Latest | Notes |
|---|---|---|
| nodejs | 26.15.1 | LTS; newest other LTS: 24.24.0; also supported: 22 |
| python | 3.15.3 | also supported: 3.14, 3.13, 3.12 |
| go | 1.27.5 | also supported: 1.26.12 |
| rust | 1.100.1 |  |
| kotlin | 2.5.0 | also supported: 2.4 |
| eclipse-temurin | 27.0.1.1+4 | newest other LTS: 25.0.5.1+2; also supported: 21, 17 |
| dotnet | 11.0.1 | newest other LTS: 10.0.16 |
| flutter | 3.50.4 | Dart 3.14.4; released 2026-12-21 |
| php | 8.6.1 | also supported: 8.5, 8.4, 8.3 |
| ruby | 4.0.10 | also supported: 3.4, 3.3 |
| deno | 2.9.10 |  |
| bun | 1.5.0 |  |

### Web

| Tool | Latest | Notes |
|---|---|---|
| next | 16.5.3 |  |
| react | 19.3.1 |  |
| vite | 8.4.6 |  |
| typescript | 7.1.2 |  |
| tailwindcss | 4.3.5 |  |
| astro | 7.5.3 |  |
| svelte | 5.63.0 |  |
| @sveltejs/kit | 3.7.0 |  |
| vue | 3.5.48 |  |
| nuxt | 4.7.1 |  |
| @angular/core | 22.3.4 |  |

### Mobile and desktop

| Tool | Latest | Notes |
|---|---|---|
| expo | 58.1.5 |  |
| react-native | 0.89.1 |  |
| @capacitor/core | 9.2.1 |  |
| electron | 45.8.2 |  |
| @tauri-apps/cli | 2.13.1 |  |
| android | 17 | also supported: 16, 15, 14 |
| ios | 27.3.1 | also supported: 26, 18, 16 |

### Back end

| Tool | Latest | Notes |
|---|---|---|
| hono | 5.0.5 |  |
| express | 5.3.0 |  |
| @nestjs/core | 12.7.6 |  |
| fastapi | 0.168.4 | Python >=3.11 |
| django | 6.1.4 | newest other LTS: 5.2.20; also supported: 6.0 |
| flask | 3.1.3 | Python >=3.9 |
| spring-boot | 4.2.1 | also supported: 4.1, 4.0 |
| laravel | 13.49.0 | also supported: 12 |
| rails | 8.1.4.1 | also supported: 8.0 |

### Data and storage

| Tool | Latest | Notes |
|---|---|---|
| postgresql | 19.0 | also supported: 18, 17, 16 |
| sqlite | 3.55.0 |  |
| redis | 8.12.2 | also supported: 8.10, 8.8, 8.2 |
| prisma | 8.0.1 |  |
| drizzle-orm | 0.45.4 |  |
| sqlalchemy | 2.1.10 | Python >=3.11 |
| pydantic | 2.14.4 | Python >=3.10 |
| zod | 4.6.7 |  |
| dexie | 4.4.7 |  |
| mysql | 26.10.0 | newest other LTS: 9.7.4; also supported: 8.4 |
| mongodb | 9.0.9 | also supported: 8.3, 8.0, 7.0 |

### Testing and tooling

| Tool | Latest | Notes |
|---|---|---|
| vitest | 5.1.2 |  |
| @playwright/test | 1.66.1 |  |
| eslint | 10.17.0 |  |
| @biomejs/biome | 2.6.12 |  |
| prettier | 3.10.3 |  |
| pytest | 9.2.0 | Python >=3.10 |
| ruff | 0.17.8 | Python >=3.7 |
| uv | 0.14.0 | Python >=3.8 |
| gradle | 9.9.4 | also supported: 8 |

### Data science and ML

| Tool | Latest | Notes |
|---|---|---|
| numpy | 2.5.5 | Python >=3.12 |
| pandas | 3.1.2 | Python >=3.11 |
| polars | 2.2.0 | Python >=3.11 |
| scikit-learn | 1.10.0 | Python >=3.12 |
| torch | 2.16.0 | Python >=3.11 |
| streamlit | 1.69.0 | Python >=3.11 |

### Games and graphics

| Tool | Latest | Notes |
|---|---|---|
| godot | 4.8 | newest other LTS: 3.6.3; also supported: 4.7, 4.6 |
| unity | 6000.7.1f1 | LTS; newest other LTS: 6000.3.31f1 |
| phaser | 4.3.0 |  |
| three | 0.188.0 |  |
| pixi.js | 8.24.0 |  |

### Extensions, CLIs and auth

| Tool | Latest | Notes |
|---|---|---|
| wxt | 0.21.5 |  |
| typer | 0.29.5 | Python >=3.11 |
| textual | 8.2.8 | Python <4.0,>=3.9 |
| better-auth | 1.7.32 |  |
| @supabase/supabase-js | 2.121.0 |  |
| firebase | 13.5.1 |  |

### AI and agents

| Tool | Latest | Notes |
|---|---|---|
| @anthropic-ai/sdk | 1.25.0 |  |
| anthropic | 2.25.0 | Python >=3.10 |
| @modelcontextprotocol/sdk | 1.32.3 |  |
| mcp | 2.4.1 | Python >=3.11 |

### Infrastructure

| Tool | Latest | Notes |
|---|---|---|
| docker-engine | 29.10.2 |  |
| kubernetes | 1.38.0 | also supported: 1.37, 1.36, 1.35 |
| ubuntu | 26.10 | newest other LTS: 26.04.1; also supported: 24.04, 22.04 |

