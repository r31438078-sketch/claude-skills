#!/usr/bin/env bash
# Checks a built report before it is sent.
# Usage: bash check_report.sh REPORT.pdf [OUT_DIR]
# Prints the page count, flags any page that begins with a lone "Source:" or "Note:" line,
# and writes contact sheets of eight pages each to OUT_DIR (default: render/ beside the PDF).
# Read every sheet: the checks here do not replace looking at the pages.
set -euo pipefail
pdf=${1:?usage: bash check_report.sh REPORT.pdf [OUT_DIR]}
out=${2:-$(dirname "$pdf")/render}
n=$(pdfinfo "$pdf" | awk '/^Pages:/{print $2}')
echo "pages: $n"
for i in $(seq 2 "$n"); do
  # Line 1 of each page is the running header; the first line after it is the page's first text.
  first=$(pdftotext -layout -f "$i" -l "$i" "$pdf" - | sed -n '2,6p' | grep -v '^[[:space:]]*$' | head -1 | sed 's/^ *//' || true)
  case "$first" in
    Source:*|Sources:*|Note:*|Notes:*) echo "page $i begins with a lone note: ${first:0:70}" ;;
  esac
done
mkdir -p "$out"
rm -f "${out:?}"/page-*.png "${out:?}"/sheet-*.png
pdftoppm -r 45 -png "$pdf" "$out/page"
if command -v montage >/dev/null 2>&1; then
  mapfile -t pages < <(ls "$out"/page-*.png | sort)
  k=0
  for ((s = 0; s < ${#pages[@]}; s += 8)); do
    k=$((k + 1))
    montage "${pages[@]:s:8}" -tile 4x2 -geometry +5+5 -background '#888888' "$out/sheet-$k.png"
  done
  ls "$out"/sheet-*.png
else
  echo "ImageMagick's montage is not installed: read the page images in $out one by one"
fi
