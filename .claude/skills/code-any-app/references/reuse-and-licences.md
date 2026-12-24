# Reusing code: finding it, licences, provenance, supply chain

The best code is often code someone already wrote, tested and maintains. Reuse it,
but check two things first: that you may use it (the licence), and that you can
trust it (its health and its supply chain).

## 1. Where to look, in order

1. **The framework's own starters, templates and examples.** For example:
   create-next-app examples, Expo templates, Flutter samples, Django's tutorial
   project, FastAPI's full-stack template. They follow the current API.
2. **A well-kept package from the registry** (npm, PyPI, crates.io, pkg.go.dev,
   Maven Central, NuGet, pub.dev). A dependency is better than copied code,
   because fixes arrive with updates.
3. **GitHub repositories.** Search by topic and language, then sort by recent
   activity rather than stars alone:
   - `gh search repos "<topic>" --language=<lang> --sort=updated`, or the website's
     search with `stars:>100 pushed:>2026-01-01`;
   - `gh search code "<api or function name>" --language=<lang>` to see how others
     call an API.
4. **Small snippets** from official docs, or from an answer you understand line by
   line. Credit them when the licence asks.

**Signs of a healthy repository**
- It has a licence file.
- It had commits or releases in the past year.
- Its CI passes and it has tests.
- Issues get answers.
- It has more than one maintainer.
- It has a security policy.
- Its open pull requests are not piling up.

Stars only measure popularity; check the other signs too.

## 2. Fetch just what you need

Clone into its own empty folder, outside your project. Fetch only the part you
want, and record the exact commit:

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/OWNER/REPO.git /tmp/src/REPO
cd /tmp/src/REPO && git sparse-checkout set path/to/folder
git rev-parse HEAD          # write this commit into THIRD_PARTY_NOTICES.md
cat LICENSE* COPYING* 2>/dev/null | head -40
```

- Read the code before you run any of it: install scripts, `postinstall` hooks,
  `setup.py`, Makefiles and CI files.
- Run Python from a download with `python3 -I`, so a planted module cannot load.
- To read a package's real source without cloning, open it in `node_modules/<pkg>`
  or `site-packages/<pkg>`, or download it with `npm pack <pkg>` or
  `pip download <pkg> --no-deps`.

## 3. Licences

Check the licence of the exact files you take. Monorepos can mix licences, and a
README badge can be out of date.

| Licence | Can you copy it into an app (including a commercial or closed one)? | What you must do |
|---|---|---|
| MIT, ISC, BSD-2-Clause, BSD-3-Clause, Zlib, 0BSD | Yes | Keep the copyright and licence text (0BSD needs nothing). BSD-3: don't use their name to endorse your product. |
| Apache-2.0 | Yes | Keep the licence and any NOTICE file, and say which files you changed. It includes a patent grant. |
| Unlicense, CC0-1.0 | Yes | Nothing required. Credit them anyway. |
| MPL-2.0 | Yes, per file | Files you copy or change stay MPL. Publish their source if you distribute the app. Your other files can carry any licence. |
| LGPL-2.1, LGPL-3.0 | Yes, as a separate library you link to | Users must be able to replace the library. Changes to the library itself are LGPL. Copying its code into your own files makes your files LGPL. |
| EPL-2.0 | Yes, per module | Modified EPL files stay EPL. |
| GPL-2.0, GPL-3.0 | Only if the whole distributed app is GPL-compatible and released under the GPL | The whole program's source goes to everyone you distribute it to. |
| AGPL-3.0 | Only if the whole app can be AGPL | As GPL, and users who reach it over a network get the source too. Avoid it in closed web services. |
| No licence file | No | All rights reserved. Read it for ideas, write your own code, or ask the author for a licence. |
| CC BY 4.0 (docs, media, lists) | Yes for content. It is not suited to code. | Credit the author, link the licence, and say what you changed. |
| CC BY-SA 4.0 | Only into content released under BY-SA | Credit, and share alike. Paraphrase ideas in your own words instead of copying text. |
| CC BY-NC, BY-ND | Not in commercial work (NC), and not modified (ND) | Usually avoid. |
| SSPL, BSL, Elastic, "Commons Clause" | Read the terms. These are source-available, not open source. | Often banned for hosted or competing services. |

**Rules of thumb**
- Ideas, algorithms and APIs are not copyrighted. Specific code and text are.
  Reimplementing an idea in your own code is fine.
- AI-written code that closely matches a licensed project counts as copying that
  project. If a generated block looks familiar, find the source and follow its
  licence.
- Keep a project's licence file in the repository root. Choose one deliberately:
  MIT or Apache-2.0 for most open projects.

## 4. Record provenance

Create `THIRD_PARTY_NOTICES.md` at the repository root and add one entry for
everything you copied or vendored. Dependencies installed from a registry are
covered by their own packages, but list them too when you bundle them into a
shipped binary or a single file.

```markdown
## <name>
- Source: https://github.com/OWNER/REPO (path/to/folder)
- Commit: <full sha>, fetched <YYYY-MM-DD>
- Licence: MIT. The full text is below, or in `licenses/<name>.txt`.
- Used in: src/lib/<file>.ts
- Changes: ported to TypeScript, removed the jQuery dependency, renamed `foo` to `bar`.

<licence text>
```

At the top of each copied file, add a header that names the source and its
licence.

## 5. Supply-chain checks (OWASP A03:2025)

**Before you add a package:**
- Check the exact spelling, to avoid typosquats such as `reqeusts`.
- Check that the registry page links to the real repository.
- Check its weekly downloads, its age and its maintainers. Be wary of a
  brand-new package, or a sudden change of owner.
- Check that it has few transitive dependencies, and no install scripts unless
  they are needed.

**Lock and pin:**
- Commit the lockfile.
- Install in CI from the lockfile: `npm ci`, `uv sync --locked` or
  `pip install --require-hashes`.
- Pin GitHub Actions to full commit SHAs.
- Let Dependabot or Renovate propose updates, and review them.

**Audit regularly:**

| Stack | Command |
|---|---|
| npm, pnpm or Yarn | `npm audit --omit=dev` (or `pnpm audit`) |
| Python | `uvx pip-audit` |
| Any lockfile, any language | `osv-scanner scan source -r .` |
| Rust | `cargo audit` |
| Go | `govulncheck ./...` |
| Java | OWASP Dependency-Check, or `osv-scanner` on the lockfile |
| Containers | `trivy image <image>` or `grype <image>` |
| GitHub Actions | `actionlint`, then `zizmor .` for workflow security |
| Secrets | `gitleaks detect`, or `detect-secrets scan` |

- **Untrusted packages.** Install them with `npm install --ignore-scripts` (or
  `pnpm`, which skips them by default) when you only want to read the code.
- **Provenance.** Prefer packages published with provenance: npm's `--provenance`
  flag, PyPI's trusted publishing or Sigstore signatures. Produce an SBOM
  (`syft`, CycloneDX) for apps that you ship to others.
