#!/usr/bin/env bash
# Render a PPTX, DOCX, XLSX, ODP, ODT or PDF to one PNG per page, to look at
# every page before delivery.
# Usage: bash render_pages.sh FILE [OUT_DIR] [DPI]    (defaults: FILE-pages, e.g. deck.pptx-pages; 80 dpi)
set -euo pipefail
in=${1:?usage: render_pages.sh FILE [OUT_DIR] [DPI]}
[ -f "$in" ] || { echo "no such file: $in" >&2; exit 1; }
out=${2:-$in-pages}
dpi=${3:-80}
mkdir -p "$out"
name=$(basename "${in%.*}")
case "${in,,}" in
  *.pdf) pdf=$in ;;
  *)
    pdf="$out/$name.pdf"
    rm -f "$pdf"
    # The pptx skill's wrapper works in sandboxes and drops links to outside
    # files before LibreOffice draws the document. Use it when installed.
    wrapper=$(ls -d "$HOME"/.claude/skills/synced/*/pptx/scripts/office 2>/dev/null | head -1 || true)
    if [ -n "$wrapper" ] && [ -f "$wrapper/soffice.py" ]; then
      timeout 300 python3 -I -c '
import sys
sys.path.insert(0, sys.argv[1])
from soffice import run_soffice
r = run_soffice(["--headless", "--convert-to", "pdf", "--outdir", sys.argv[2], sys.argv[3]],
                capture_output=True, text=True)
sys.exit(r.returncode)' "$wrapper" "$out" "$in"
    else
      profile=$(mktemp -d)
      SAL_USE_VCLPLUGIN=svp timeout 300 soffice "-env:UserInstallation=file://$profile" --headless \
        --norestore --convert-to pdf --outdir "$out" "$in" >/dev/null 2>&1 || true
      rm -rf -- "${profile:?}"
    fi
    [ -s "$pdf" ] || { echo "LibreOffice could not convert $in to PDF" >&2; exit 1; } ;;
esac
rm -f "$out"/page-*.png
pdftoppm -r "$dpi" -png "$pdf" "$out/page"
count=$(find "$out" -maxdepth 1 -name 'page-*.png' | wc -l)
echo "$count page(s) in $out (PDF: $pdf)"
