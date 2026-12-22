---
name: poe-review-reports
description: Builds formal, government-style reports as Word and PDF from one short Markdown file (letterhead, particulars table, contents with page numbers, numbered tables with sources and status colours, signature block, annexes), and runs review exercises on WHO and IHR guidance for points of entry (airports, ports and ground crossings) - individual reviews on the six review points, reports of training sessions from minutes and slide decks, and the Head of Office's consolidated report to headquarters. Use for any official report, tour or inspection report, training or programme report, or consolidated report, and whenever WHO point-of-entry guidance is reviewed.
---

# Point-of-entry review reports

One Markdown file becomes a finished A4 report. `scripts/build_report.py` turns it into a
DOCX (to edit) and a PDF (to send), fills in the page numbers of the contents list, and
keeps tables, notes and signatures on the right pages. This file gives the workflow; the
details are next to it:

- `references/spec-format.md`: the Markdown the builder understands.
- `references/poe-review.md`: the six review points, report outlines, the IHR Annex 1B
  checklist, the WHO documents, and the officers' assessment sheet.
- `templates/example-report.md`: a complete example to copy.

The `presentations-and-reports` skill has the general writing rules (storyline, headline
titles, plain language); this skill builds and checks the file.

## Build a report

```bash
S=~/.claude/skills/poe-review-reports        # or wherever this skill is installed
python3 $S/scripts/build_report.py report.md out/2026-01-15_Short-title_Office.docx
```

- It writes the DOCX and a PDF beside it. `--no-pdf` builds the DOCX only (no contents
  page numbers then).
- It needs Node.js with the `docx` package, LibreOffice and Poppler (`pdftotext`,
  `pdfinfo`, `pdftoppm`). Claude's cloud sessions have them; elsewhere
  `npm install -g docx` and `apt-get install libreoffice poppler-utils`.
- Check the exit status. Never filter the build's output in a way that hides a failure:
  a failed build leaves the old files in place, and they look current.
- `note:` lines say a column was widened so its longest word fits; `warning:` lines say
  it could not be, so set wider `{widths: ...}` for that table.

## Check every page

```bash
bash $S/scripts/check_report.sh out/2026-01-15_Short-title_Office.pdf out/render
```

It prints the page count, flags any page that begins with a lone `Source:` or `Note:` line,
and writes contact sheets of eight pages each. Read every sheet: look for words split
across lines in table headers, tables that run off a page, an executive summary longer
than one page, and a signature cut off from its text. To look closer at one page, render it
alone: `pdftoppm -r 100 -f 5 -l 5 -png report.pdf page`. Then validate the DOCX with the
`docx` skill's `scripts/office/validate.py`. Send both files: DOCX to edit, PDF to send.

## Review exercise on WHO point-of-entry guidance

A directive typically asks each officer to review WHO's documents and report on six
points, the Head of Office to hold sessions and assess the officers, and then to send a
consolidated report. The outlines for each report are in `references/poe-review.md`.

1. **Collect.** The directive, the allotment of documents, each officer's report or deck,
   the minutes, and any tour or inspection reports. Put each download in its own folder.
   Extract decks with `python3 -I $S/scripts/pptx_extract.py deck.pptx > deck.txt` (slide
   text, tables, charts and speaker notes) and PDFs with `pdftotext -layout`.
2. **Read everything in full** before writing, and note the source of every fact.
3. **Map** each source onto the six review points, and record which points it covers
   (the coverage annex).
4. **List the disagreements** between sources: whether a plan or form exists, the name of
   an index, a zoning scheme, a post title, the designation status, names in the minutes.
   Do not choose silently. Use the most authoritative record or neutral wording, put the
   point in a "points to settle" table, and tell the user.
5. **Write the spec** from the outline for the report type, then build and check it.

## Rules that keep the reports credible

- Every number comes from a source, and every table has a `Source:` line.
- Keep what is verified apart from what is still to be verified.
- Scores and assessments belong to the Head of Office: leave those cells blank.
- Every action has a lead and a target date, marked as a proposal until approved.
- Use names and designations as the official record gives them, and flag misspellings
  found elsewhere (minutes often have them).
- Keep acronyms from the directive as written unless their expansion is certain.
- Keep placeholders to a minimum, and say in the cover's status row what is still to come.
- Put the date in every file name: `YYYY-MM-DD_Short-title_Office`.
- Reports about an office stay with the user. Publish nothing and send no e-mail without
  their explicit say-so.

## Files

| File | What it does |
|---|---|
| `scripts/md2docx.js` | Markdown spec to DOCX: letterhead, particulars, contents, headings, tables, callouts, signature, header and footer |
| `scripts/build_report.py` | Builds twice to fill in the contents page numbers, then makes the PDF |
| `scripts/check_report.sh` | Page count, lone notes at the top of a page, contact sheets |
| `scripts/pptx_extract.py` | Compact text of a deck, slide by slide, with speaker notes |
