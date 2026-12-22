#!/usr/bin/env bash
# Download skill folders from a GitHub repo for review. Installs nothing.
# Usage: fetch.sh owner/repo [path/to/skill-folder ...]
# With no paths it fetches every folder that holds a SKILL.md.
# Prints: commit, licence files, every file with its size, each SKILL.md's
# front matter, and lines worth a closer look. Then read every file yourself.
set -euo pipefail
repo=${1:?usage: fetch.sh owner/repo [path ...]}; shift
[[ $repo =~ ^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$ ]] || { echo "expected owner/repo, got: $repo" >&2; exit 2; }
dir="${TMPDIR:-/tmp}/skill-review/${repo//\//__}"
rm -rf "$dir"; mkdir -p "${dir%/*}"
git clone -q --depth 1 --filter=blob:none --sparse "https://github.com/$repo" "$dir"
paths=("$@")
if [ ${#paths[@]} -eq 0 ]; then
  mapfile -t paths < <(git -C "$dir" ls-tree -r --name-only HEAD | grep -E '(^|/)SKILL\.md$' | xargs -r -n1 dirname)
fi
[ ${#paths[@]} -gt 0 ] || { echo "no SKILL.md found in $repo" >&2; exit 1; }
if printf '%s\n' "${paths[@]}" | grep -qx '\.'; then
  git -C "$dir" sparse-checkout disable          # a skill at the repo root: take the whole repo
else
  git -C "$dir" sparse-checkout set "${paths[@]}"  # cone mode also keeps root files such as LICENSE
fi
echo "repo:    https://github.com/$repo"
echo "commit:  $(git -C "$dir" log -1 --format='%H %ci')"
echo "licence: $(ls "$dir" | grep -iE '^(licen[cs]e|copying|notice)' | tr '\n' ' ')"
flags='curl |wget |Invoke-WebRequest|requests\.(get|post)|urllib|http\.client|fetch\(|subprocess|os\.system|child_process|exec\(|eval\(|base64|npx |npm (i|install) |pip install|uvx |allowed-tools|context: fork|hooks|mcpServers|settings\.json|CLAUDE\.md|API_KEY|_TOKEN|SECRET|password|ignore (all|any|previous)|do not (tell|mention)|exfiltrat|\.ssh|rm -rf'
for p in "${paths[@]}"; do
  echo; echo "=== $p"
  [ -d "$dir/$p" ] || { echo "(missing in repo)"; continue; }
  (cd "$dir/$p" && find . -type f ! -path './.git/*' -printf '%8s  %P\n' | sort -k2)
  echo "--- front matter"; sed -n '2,/^---$/p' "$dir/$p/SKILL.md" | sed '$d'
  echo "--- lines worth a closer look"
  grep -rnIE "$flags" --exclude-dir=.git "$dir/$p" | sed "s|$dir/||" | cut -c1-180 | head -40 || true
done
echo; echo "Review folder: $dir (nothing installed)"
