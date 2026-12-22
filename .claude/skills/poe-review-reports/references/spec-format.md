# The report spec

A spec is a Markdown file that starts with front matter. `templates/example-report.md`
uses every feature below.

## Front matter

Lines of `key: value` between two `---` lines. Keys marked "repeatable" may appear more
than once, in order.

| Key | What it sets |
|---|---|
| `org` | A letterhead line, bold (repeatable): ministry, department |
| `orgmain` | The office's name, large and in the accent colour |
| `orgsub` | A small line under it: address or unit |
| `title` | The report's title on the cover |
| `subtitle` | A line under the title (repeatable); `**bold**` and `*italic*` work |
| `kv` | A row of the particulars table on the cover, `Label :: Value` (repeatable); `<br>` breaks a line |
| `header` | Text at the top right of every page after the cover |
| `footer` | Text at the bottom left of every page; "Page X of Y" is added on the right |
| `toc` | `true` for a contents list on the cover, with page numbers |
| `toclevels` | `1` (default) lists `#` headings; `2` adds `##` headings |
| `font` | Body font, default Arial |
| `size` | Body size in points, default 11; table text is 1.5 pt smaller |
| `accent` | Hex colour of the title, headings and captions, default `1F3864` |
| `author` | The document's author property |

## Body

| Write | To get |
|---|---|
| `# 1. Introduction` | A main heading with a rule under it. Number headings yourself, so the contents list and cross-references match |
| `## 1.1 Scope` and `### Detail` | Second- and third-level headings |
| Lines of text | One justified paragraph; a blank line ends it |
| `- item` and `  - item` | Bullets, two levels |
| `1. item` and `  1. item` | A numbered list; the second level is lettered (a), (b) |
| `**bold**` and `*italic*` | Inline emphasis |
| `> text` | A shaded callout box |
| `\newpage` | A page break, for example before the annexes |

## Tables

```
Table: Gaps at the point of entry
{widths: 6, 30, 44, 20}
| No. | Gap | Evidence | Status |
|---|---|---|---|
| 1 | Drinking water | 2 of 5 sites not fit | Gap |
| 2 | Pest control | Contract under review | Partial |
Source: Water test reports; minutes of the sanitation committee.
```

- `Table:` adds a numbered caption ("Table 1."). A paragraph right before it stays on the
  same page as the table.
- `{widths: ...}` gives relative column widths. A column too narrow for its longest word is
  widened from columns that have room; the build prints a `note:` when this happens.
- `Source:`, `Sources:`, `Note:` or `Notes:` right after the table prints a small italic
  line, kept on the same page as the table's last row.
- Cells take `<br>` for a line break and `<br>- ` for a bullet. An empty cell is fine.
- A row whose first cell is empty and whose second is `**bold**` works as a group label.
- In columns whose header contains "Status" or "Rating", short cells are tinted: green for
  In place, Done, Completed, Available, Yes, Achieved; amber for Partial, Partly,
  In progress, Ongoing, Under way, Started; red for Gap, No arrangement, Not available,
  Not started, Pending, Awaited, No. Other columns are never tinted.
- A table of up to 16 rows and about 1,700 characters is kept on one page. A longer one
  breaks between rows, and its header row repeats on the next page.

## Fenced blocks

```
:::kv
Date :: 15 January 2027
Venue :: Conference room
:::

:::sign
Name of the officer
Designation
Office
:::

:::center
A centred line
:::
```

- `:::kv` is a two-column particulars table inside the body, with no header row.
- `:::sign` is a right-aligned signature block; the first line is bold. It stays on the
  same page as the paragraph before it, so end the conclusion with a paragraph, not a list.
- `:::center` centres each line.

## How the build works

`build_report.py` builds the DOCX once, converts it to PDF with LibreOffice, finds the
page of every heading listed in the contents, and builds again with those page numbers.
It writes the final PDF beside the DOCX. If it reports "headings not found", a heading's
text probably also appears word for word at the start of a body line; reword one of them.
