---
name: presentations-and-reports
description: Makes presentations and documents read and look professional - PPT/PPTX decks, reports, concept notes, proposals, policy briefs, SOPs, situation reports, minutes and official letters. Settles the storyline first, writes headline titles and plain language, adds sourced evidence and charts, applies one theme, then renders every page to images and checks it before delivery. Use for any deck, report or formal document, together with the pptx, docx, xlsx or pdf skill that builds the file.
---

# Presentations and reports

The `pptx`, `docx`, `xlsx` and `pdf` skills build the files. This skill decides
what goes in them and checks the result. Outlines for each document type are in
`references/structures.md`; the page-render script is in `scripts/`, next to
this file.

If the user has a template, house style or an earlier example, follow it over
everything below. For conference talks, seminars, research results, thesis,
grant or policy briefings, also follow the `academic-pptx` skill; its stricter
design rules (white slides, one font, three colours, no decoration) win there.

## 1. Purpose and audience

Settle in one line each before writing:
- Who reads or watches it, and what they already know.
- What they must know, decide or do afterwards.
- How much time they have: minutes for a talk, pages for a document.
- Required format: template, logo, fonts, citation style, language.

## 2. Storyline first

- Put the main message in one or two sentences and lead with it: the answer
  first, then the reasons and the evidence.
- Deck: write only the slide titles first, as a list. Read the titles alone;
  they must tell the whole story. Then build the slides.
- Document: outline the headings with a one-line key message under each, then
  write the sections.
- To persuade: situation, problem, proposal, why it works, what it needs,
  next steps.

## 3. Slides

- One message per slide. The title states it as a sentence ("Coverage fell 12%
  after the March stock-out"), not a label ("Coverage").
- The body proves the title: a chart, diagram, photo, table, or at most about
  six short bullets. Detail goes to speaker notes or an annex.
- Titles about 28-40 pt, body at least 18 pt (24 pt for a large room), text
  contrast at least 4.5:1.
- One theme for the whole deck: `theme-factory` or the organisation's colours
  and fonts. Titles, logo and slide numbers in the same place on every slide.
- Charts: one point each, a title that states the finding, labelled axes with
  units, source and date underneath, an accent colour for what matters and
  grey for the rest. Use the `dataviz` skill to design them.
- Vary layouts: section dividers, side-by-side comparison, big number,
  timeline, process diagram, full-bleed photo, table. Not twenty bullet slides.
- Open with the title and purpose; close with key messages and the ask or next
  steps, then contacts and references.
- When the deck will be presented, write speaker notes: what to say, about
  60-150 words per slide.

## 4. Documents

- Executive summary first, at most a page, readable on its own: findings,
  key numbers, recommendations.
- Numbered headings, a table of contents above about six pages, page numbers,
  and a header or footer with the title and date.
- Numbered tables and figures with captions and sources, a list of
  abbreviations, and references in the style the reader expects (Vancouver is
  common in health, APA in social science).
- Plain language: short sentences, active voice, one term per idea, numbers
  with units, n and dates. Spell out each abbreviation at first use.
- Recommendations that are specific, each with an owner and a date.

## 5. Facts

- Every figure has a source and a date: the user's data or an official source.
  Never invent numbers, quotes or references; mark anything unverified.
- Check sums and percentages, and that each number is identical everywhere it
  appears: summary, text, tables and slides.

## 6. Check every page

```bash
bash scripts/render_pages.sh deck.pptx        # or report.docx, sheet.xlsx, file.pdf
```

It converts the file to PDF with LibreOffice, through the `pptx` skill's
sandbox-safe wrapper when that is installed, and writes one PNG per page into
a folder named after the file (`deck.pptx-pages/`). Look at every image, then
fix and render again until:
- no text overflows, is cut off or overlaps; no empty placeholders or leftover
  template text;
- the intended fonts are used (a substituted font changes the layout);
- charts and tables can be read at the size shown;
- headings, numbering, contents and page numbers are right;
- names of people, places and organisations are spelled correctly.

Say in one line what you checked.

## 7. Deliver

- PPTX or DOCX to edit, PDF to send, named plainly with a date, for example
  `2026-12_District-review.pptx`.
- One line: slides or pages, what it covers, and anything the user must add or
  verify (names, signatures, logos, unverified figures).
- Gamma or Canva can make a quick first draft of a deck, but they spend the
  user's credits on those services: use them only when asked.
