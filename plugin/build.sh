#!/usr/bin/env bash
# Packs the skills written for this repo as the my-skills plugin, in a new folder that
# Claude Code can save to claude.ai. Usage: bash plugin/build.sh [new-folder]
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-$(mktemp -d)/my-skills}
if [ -e "$out" ]; then echo "already exists: $out" >&2; exit 1; fi
mkdir -p "$out/.claude-plugin" "$out/skills"
cp "$repo/plugin/plugin.json" "$out/.claude-plugin/plugin.json"
for s in youtube-research skill-autopilot medical-learning-app video-render-quality capacity-building-kit \
  presentations-and-reports credit-saver poe-review-reports code-any-app cine-studio; do
  cp -r "$repo/.claude/skills/$s" "$out/skills/$s"
done
find "$out" -name __pycache__ -type d -prune -exec rm -rf {} +   # Python caches from running the scripts
echo "$out"
