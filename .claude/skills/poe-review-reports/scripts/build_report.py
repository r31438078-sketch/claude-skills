#!/usr/bin/env python3
"""Build a formal report as DOCX and PDF from a restricted-Markdown spec.

Usage: python3 build_report.py SPEC.md OUT.docx [--no-pdf]

When the spec asks for a contents list (toc: true), the report is built twice:
first to lay it out, then again with the page number of every heading, read
from the PDF that LibreOffice makes of the first build. The PDF of the final
build is written next to OUT.docx."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def build(spec, out, pages=None, headings=None):
    args = ["node", os.path.join(HERE, "md2docx.js"), spec, out]
    if pages:
        args += ["--pages", pages]
    if headings:
        args += ["--headings", headings]
    if not shutil.which("node"):
        sys.exit("Node.js is needed to build the DOCX (with the docx package: npm install -g docx)")
    if subprocess.run(args).returncode:
        sys.exit("md2docx.js failed: see the error above. The old output, if any, was left as it was.")
    # Drop the ZIP's folder entries: Word has refused files that have them.
    subprocess.run(["zip", "-q", "-d", out, "*/"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def soffice():
    """LibreOffice, through the docx skill's wrapper when it is installed (it copes with
    sandboxed sessions), otherwise the soffice or libreoffice command."""
    for pattern in ("~/.claude/skills/synced/*/docx/scripts/office/soffice.py",
                    "~/.claude/skills/docx/scripts/office/soffice.py"):
        hits = sorted(glob.glob(os.path.expanduser(pattern)))
        if hits:
            return ["python3", hits[0]]
    for exe in ("soffice", "libreoffice"):
        if shutil.which(exe):
            return [exe]
    sys.exit("LibreOffice is needed for the PDF and the contents page numbers (or build with --no-pdf)")


def to_pdf(docx, outdir):
    cmd = soffice() + ["--headless", "--convert-to", "pdf", "--outdir", outdir, docx]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, timeout=300)
    pdf = os.path.join(outdir, os.path.splitext(os.path.basename(docx))[0] + ".pdf")
    if not os.path.exists(pdf):
        sys.exit("PDF conversion failed")
    return pdf


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ").replace("*", "")).strip().lower()


def heading_pages(pdf, headings):
    info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    n = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    pages = []
    for i in range(1, n + 1):
        text = subprocess.run(["pdftotext", "-layout", "-f", str(i), "-l", str(i), pdf, "-"],
                              capture_output=True, text=True).stdout
        pages.append([norm(l) for l in text.splitlines() if l.strip()])
    found, start = {}, 1          # page 1 holds the title page and contents
    for h in headings:
        t = norm(h["text"])
        for i in range(start, n):
            # A heading is a line of its own; a contents entry also carries dots and a number.
            if any(l == t or (len(l) >= 20 and t.startswith(l) and "...." not in l) for l in pages[i]):
                found[h["text"]] = i + 1
                start = i
                break
    return found


def main():
    pos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(pos) != 2:
        sys.exit(__doc__)
    spec, out = (os.path.abspath(p) for p in pos)
    tmp = tempfile.mkdtemp(prefix="report-")
    try:
        hfile = os.path.join(tmp, "headings.json")
        build(spec, out, headings=hfile)
        headings = json.load(open(hfile))
        if headings:
            found = heading_pages(to_pdf(out, tmp), headings)
            missing = [h["text"] for h in headings if h["text"] not in found]
            if missing:
                print("headings not found in the PDF (page shown as 0):", missing, file=sys.stderr)
            pfile = os.path.join(tmp, "pages.json")
            json.dump(found, open(pfile, "w"))
            build(spec, out, pages=pfile)
        if "--no-pdf" not in sys.argv:
            final = os.path.splitext(out)[0] + ".pdf"
            shutil.move(to_pdf(out, tmp), final)
            print(final)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
