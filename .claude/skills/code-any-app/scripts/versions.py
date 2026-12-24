#!/usr/bin/env python3
"""Print the current stable versions of common app-building tools, from public registries.

Usage:
  python3 versions.py                      # the curated list, as a Markdown table
  python3 versions.py npm:next pypi:fastapi eol:python flutter go
  python3 versions.py --json               # the same data as JSON

Sources: registry.npmjs.org, pypi.org, endoflife.date (v1 API), Flutter's release
feed and go.dev. Standard library only. Each request times out after 20 seconds;
a lookup that fails prints "?" with the reason, and the rest still print.
"""
import concurrent.futures as cf
import datetime as dt
import json
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "versions-check/1.0"}

CURATED = [
    ("Runtimes and languages", ["eol:nodejs", "eol:python", "go", "eol:rust", "eol:kotlin",
                                "eol:eclipse-temurin", "eol:dotnet", "flutter", "eol:php",
                                "eol:ruby", "eol:deno", "eol:bun"]),
    ("Web", ["npm:next", "npm:react", "npm:vite", "npm:typescript", "npm:tailwindcss", "npm:astro",
             "npm:svelte", "npm:@sveltejs/kit", "npm:vue", "npm:nuxt", "npm:@angular/core"]),
    ("Mobile and desktop", ["npm:expo", "npm:react-native", "npm:@capacitor/core", "npm:electron",
                            "npm:@tauri-apps/cli", "eol:android", "eol:ios"]),
    ("Back end", ["npm:hono", "npm:express", "npm:@nestjs/core", "pypi:fastapi", "eol:django",
                  "pypi:flask", "eol:spring-boot", "eol:laravel", "eol:rails"]),
    ("Data and storage", ["eol:postgresql", "eol:sqlite", "eol:redis", "npm:prisma", "npm:drizzle-orm",
                          "pypi:sqlalchemy", "pypi:pydantic", "npm:zod", "npm:dexie",
                          "eol:mysql", "eol:mongodb"]),
    ("Testing and tooling", ["npm:vitest", "npm:@playwright/test", "npm:eslint", "npm:@biomejs/biome",
                             "npm:prettier", "pypi:pytest", "pypi:ruff", "pypi:uv", "eol:gradle"]),
    ("Data science and ML", ["pypi:numpy", "pypi:pandas", "pypi:polars", "pypi:scikit-learn",
                             "pypi:torch", "pypi:streamlit"]),
    ("Games and graphics", ["eol:godot", "eol:unity", "npm:phaser", "npm:three", "npm:pixi.js"]),
    ("Extensions, CLIs and auth", ["npm:wxt", "pypi:typer", "pypi:textual", "npm:better-auth",
                                   "npm:@supabase/supabase-js", "npm:firebase"]),
    ("AI and agents", ["npm:@anthropic-ai/sdk", "pypi:anthropic", "npm:@modelcontextprotocol/sdk",
                       "pypi:mcp"]),
    ("Infrastructure", ["eol:docker-engine", "eol:kubernetes", "eol:ubuntu"]),
]


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
        return json.load(r)


def look(spec):
    kind, _, name = spec.partition(":")
    try:
        if kind == "npm":
            d = fetch("https://registry.npmjs.org/" + urllib.parse.quote(name, safe="@") + "/latest")
            return {"spec": spec, "name": name, "latest": d.get("version", "?"), "note": ""}
        if kind == "pypi":
            d = fetch(f"https://pypi.org/pypi/{name}/json")["info"]
            req = d.get("requires_python") or ""
            return {"spec": spec, "name": name, "latest": d.get("version", "?"),
                    "note": f"Python {req}" if req else ""}
        if kind == "eol":
            rel = fetch(f"https://endoflife.date/api/v1/products/{name}")["result"]["releases"]
            live = [r for r in rel if not r.get("isEol")] or rel[:1]
            top = live[0]
            latest = (top.get("latest") or {}).get("name") or top.get("name")
            notes = []
            if top.get("isLts"):
                notes.append("LTS")
            lts = next((r for r in live if r.get("isLts") and r is not top), None)
            if lts:
                notes.append(f"newest other LTS: {(lts.get('latest') or {}).get('name') or lts['name']}")
            others = [r["name"] for r in live[1:4] if r is not lts]
            if others:
                notes.append("also supported: " + ", ".join(others))
            return {"spec": spec, "name": name, "latest": latest, "note": "; ".join(notes)}
        if spec == "flutter":
            d = fetch("https://storage.googleapis.com/flutter_infra_release/releases/releases_linux.json")
            h = d["current_release"]["stable"]
            r = next(x for x in d["releases"] if x["hash"] == h)
            return {"spec": spec, "name": "flutter", "latest": r["version"],
                    "note": f"Dart {r.get('dart_sdk_version', '?')}; released {r.get('release_date', '')[:10]}"}
        if spec == "go":
            d = fetch("https://go.dev/dl/?mode=json")
            return {"spec": spec, "name": "go", "latest": d[0]["version"].removeprefix("go"),
                    "note": "also supported: " + ", ".join(x["version"].removeprefix("go") for x in d[1:2])}
        return {"spec": spec, "name": spec, "latest": "?", "note": "unknown source: use npm:, pypi:, eol:, flutter or go"}
    except Exception as e:  # keep going: one failed lookup must not hide the rest
        return {"spec": spec, "name": name or spec, "latest": "?", "note": f"lookup failed: {str(e)[:60]}"}


def main(argv):
    as_json = "--json" in argv
    specs = [a for a in argv if not a.startswith("--")]
    groups = [("Requested", specs)] if specs else CURATED
    todo = [s for _, items in groups for s in items]
    with cf.ThreadPoolExecutor(12) as ex:
        found = dict(zip(todo, ex.map(look, todo)))
    if as_json:
        print(json.dumps({g: [found[s] for s in items] for g, items in groups}, indent=2))
        return 0
    print(f"Checked {dt.date.today().isoformat()} from npm, PyPI, endoflife.date, Flutter and go.dev.\n")
    for g, items in groups:
        print(f"### {g}\n\n| Tool | Latest | Notes |\n|---|---|---|")
        for s in items:
            r = found[s]
            print(f"| {r['name']} | {r['latest']} | {r['note']} |")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
