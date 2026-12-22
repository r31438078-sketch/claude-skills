#!/usr/bin/env node
// md2docx.js: turn a report written in restricted Markdown into a formal A4 Word report:
// letterhead and title page, contents list, numbered headings, captioned tables with
// status colours, callout boxes, signature block, header, and "Page X of Y" footer.
// Usage: node md2docx.js SPEC.md OUT.docx [--pages pages.json] [--headings headings.json]
// The Markdown it understands is described in ../references/spec-format.md.
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
function load(name) {
  try { return require(name); } catch (e) {
    return require(path.join(cp.execSync('npm root -g').toString().trim(), name));
  }
}
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType,
  HeadingLevel, BorderStyle, ShadingType, PageNumber, Footer, Header, LevelFormat, PageBreak,
  Tab, TabStopType, LeaderType, VerticalAlign,
} = load('docx');

// ---- arguments ----
const argv = process.argv.slice(2);
const opt = (name) => { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : undefined; };
const [specPath, outPath] = argv.filter((a, i) => !a.startsWith('--') && !(i > 0 && argv[i - 1].startsWith('--')));
if (!specPath || !outPath) { console.error('usage: node md2docx.js SPEC.md OUT.docx [--pages p.json] [--headings h.json]'); process.exit(2); }
const pagesFile = opt('--pages');
const pages = pagesFile && fs.existsSync(pagesFile) ? JSON.parse(fs.readFileSync(pagesFile, 'utf8')) : {};
let src = fs.readFileSync(specPath, 'utf8').replace(/\r/g, '');

// ---- front matter: "key: value" lines between two "---" lines; repeated keys add lines ----
// org / orgmain / orgsub: letterhead lines in order; title; subtitle (repeatable);
// kv: "Label :: Value" rows of the particulars table; header; footer; toc: true|false;
// toclevels: 1|2; font; size (pt); accent (hex); author.
const meta = { letterhead: [], subtitle: [], kv: [] };
const fm = src.match(/^---\n([\s\S]*?)\n---\n/);
if (fm) {
  for (const line of fm[1].split('\n')) {
    const m = line.match(/^(\w+):\s?(.*)$/);
    if (!m) continue;
    const [, k, v] = m;
    if (['org', 'orgmain', 'orgsub'].includes(k)) meta.letterhead.push({ kind: k, text: v });
    else if (Array.isArray(meta[k])) meta[k].push(v);
    else meta[k] = v;
  }
  src = src.slice(fm[0].length);
}
const FONT = meta.font || 'Arial';
const SIZE = Math.round(parseFloat(meta.size || '11') * 2);
const TSIZE = SIZE - 3;                       // table text
const ACCENT = (meta.accent || '1F3864').replace('#', '');
const HEADER_FILL = 'D9E2F3';
const TOCLEVELS = parseInt(meta.toclevels || '1', 10);
const PAGE_W = 11906, PAGE_H = 16838, MARGIN_LR = 1304;   // A4, 2.3 cm side margins
const CONTENT_W = PAGE_W - 2 * MARGIN_LR;

// ---- inline text: **bold**, *italic* ----
function runs(text, base = {}) {
  const out = [], re = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ ...base, text: text.slice(last, m.index) }));
    const t = m[0];
    out.push(t.startsWith('**') ? new TextRun({ ...base, text: t.slice(2, -2), bold: true })
                                : new TextRun({ ...base, text: t.slice(1, -1), italics: true }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ ...base, text: text.slice(last) }));
  return out;
}
const plain = (t) => t.replace(/\*\*/g, '').replace(/\*/g, '');

// ---- block builders ----
const spacer = (after = 0) => new Paragraph({ spacing: { before: 0, after }, children: [] });
const para = (text, keepNext = false) => new Paragraph({ children: runs(text), alignment: AlignmentType.JUSTIFIED, keepNext, spacing: { after: 120, line: 276 } });
const bullet = (text, level) => new Paragraph({ children: runs(text), numbering: { reference: 'bullets', level }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 264 } });
const numbered = (text, level, instance) => new Paragraph({ children: runs(text), numbering: { reference: 'numbers', level, instance }, alignment: AlignmentType.JUSTIFIED, spacing: { after: 60, line: 264 } });
const callout = (text) => new Paragraph({
  children: runs(text), alignment: AlignmentType.LEFT,
  shading: { type: ShadingType.CLEAR, color: 'auto', fill: 'EEF3FA' },
  border: { left: { style: BorderStyle.SINGLE, size: 18, color: ACCENT, space: 6 } },
  indent: { left: 140, right: 140 }, spacing: { before: 80, after: 160, line: 276 },
});
function heading(level, text) {
  const p = { heading: [HeadingLevel.HEADING_1, HeadingLevel.HEADING_2, HeadingLevel.HEADING_3][level - 1],
              children: runs(text), keepNext: true, keepLines: true };
  if (level === 1) p.border = { bottom: { style: BorderStyle.SINGLE, size: 6, color: ACCENT, space: 2 } };
  return new Paragraph(p);
}
const caption = (n, text) => new Paragraph({
  keepNext: true, keepLines: true, spacing: { before: 160, after: 80 },
  children: [new TextRun({ text: `Table ${n}. `, bold: true, size: SIZE - 2, color: ACCENT }), ...runs(text, { bold: true, size: SIZE - 2 })],
});
const sourceLine = (text) => new Paragraph({ keepLines: true, spacing: { before: 60, after: 160 }, children: runs(text, { size: SIZE - 5, italics: true, color: '595959' }) });

// Status cells ("In place", "Partial", "Gap"...) are tinted green, amber or red.
const STATUS = [
  [/^(in place|done|completed|available|yes|achieved)\b/i, 'E2EFDA'],
  [/^(partial|partly|in progress|ongoing|under way|started)/i, 'FFF2CC'],
  [/^(gap|no arrangement|not available|not started|pending|awaited|no\b)/i, 'F8CBAD'],
];
function cellParas(text, bold, keep = false) {
  const parts = text.split(/<br\s*\/?>/i).map((s) => s.trim()).filter((s) => s.length);
  if (!parts.length) parts.push('');
  return parts.map((s) => {
    const isBullet = s.startsWith('- ');
    return new Paragraph({
      children: runs(isBullet ? s.slice(2) : s, bold ? { size: TSIZE, bold: true } : { size: TSIZE }),
      alignment: AlignmentType.LEFT, spacing: { before: 0, after: 30, line: 252 }, keepNext: keep, keepLines: true,
      ...(isBullet ? { numbering: { reference: 'cellbullets', level: 0 } } : {}),
    });
  });
}
// ---- column widths that fit every word: Word and LibreOffice break a word that is wider
// than its cell ("Understandin|g"). Estimate each column's longest word with Arial widths
// (1/1000 em) and widen a column that is too narrow, taking the space only from columns
// with room to spare. A column that cannot be fitted is reported, not forced.
const CW = { a: 556, b: 556, c: 500, d: 556, e: 556, f: 278, g: 556, h: 556, i: 222, j: 222, k: 500, l: 222, m: 833,
  n: 556, o: 556, p: 556, q: 556, r: 333, s: 500, t: 278, u: 556, v: 500, w: 722, x: 500, y: 500, z: 500,
  A: 667, B: 667, C: 722, D: 722, E: 667, F: 611, G: 778, H: 722, I: 278, J: 500, K: 667, L: 556, M: 833, N: 722,
  O: 778, P: 667, Q: 778, R: 722, S: 667, T: 611, U: 722, V: 667, W: 944, X: 667, Y: 667, Z: 611,
  '.': 278, ',': 278, ':': 278, ';': 278, '-': 333, '–': 556, '(': 333, ')': 333, '/': 278, '%': 889, '&': 667, "'": 191, '’': 222 };
function wordTwips(word, bold) {
  let em = 0;
  for (const ch of word) em += CW[ch] ?? (/[0-9]/.test(ch) ? 556 : 600);
  return (em / 1000) * (bold ? 1.09 : 1) * (TSIZE / 2) * 20;
}
function fitWords(rows, cols, o) {
  const pad = 180 + 30;                                   // cell margins plus a small safety gap
  const need = cols.map((_, j) => Math.ceil(Math.max(0, ...rows.map((r, i) => {
    const bold = (o.header !== false && i === 0) || (o.kv && j === 0) || /\*\*/.test(r[j] || '');
    return Math.max(0, ...String(r[j] || '').split(/<br\s*\/?>/i).map((part) => {
      const bullet = part.trim().startsWith('- ') ? 300 : 0;
      return Math.max(0, ...plain(part).split(/\s+/).filter(Boolean).map((wd) => wordTwips(wd, bold) * 1.03 + pad + bullet));
    }));
  }))));
  const deficit = cols.reduce((a, c, j) => a + Math.max(0, need[j] - c), 0);
  if (!deficit) return cols;
  const slack = cols.map((c, j) => Math.max(0, c - need[j]));
  const total = slack.reduce((a, b) => a + b, 0);
  const head = plain(rows[0].join(' | ')).slice(0, 60);
  if (total < deficit) { console.error(`warning: table "${head}": a column is too narrow for its longest word; widen it in {widths: ...}`); return cols; }
  const out = cols.map((c, j) => (c < need[j] ? need[j] : c - Math.floor((deficit * slack[j]) / total)));
  out[out.length - 1] += CONTENT_W - out.reduce((a, b) => a + b, 0);
  console.error(`note: table "${head}": widened ${cols.map((c, j) => (c < need[j] ? j + 1 : 0)).filter(Boolean).join(', ')} to fit the longest word`);
  return out;
}
function table(rows, widths, o = {}) {
  const ncol = Math.max(...rows.map((r) => r.length));
  rows = rows.map((r) => r.concat(Array(ncol - r.length).fill('')));
  const w = widths && widths.length === ncol ? widths : Array(ncol).fill(1);
  const sum = w.reduce((a, b) => a + b, 0);
  let cols = w.map((x) => Math.floor((CONTENT_W * x) / sum));
  cols[ncol - 1] += CONTENT_W - cols.reduce((a, b) => a + b, 0);
  cols = fitWords(rows, cols, o);
  const line = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' };
  const borders = { top: line, bottom: line, left: line, right: line };
  // Only columns whose header says "Status" (or "Rating") get green/amber/red tints.
  // Tables of up to 16 rows and about 1,700 characters are kept on one page.
  const keepAll = rows.length <= 16 && rows.flat().join('').length <= 1700;
  const statusCols = o.header === false ? [] : rows[0].map((h, j) => (/status|rating/i.test(plain(h)) ? j : -1)).filter((j) => j >= 0);
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA }, columnWidths: cols,
    rows: rows.map((r, i) => {
      const head = o.header !== false && i === 0;
      return new TableRow({
        tableHeader: head, cantSplit: true,
        children: r.map((c, j) => {
          let fill = head ? HEADER_FILL : o.kv && j === 0 ? 'F2F2F2' : undefined;
          const t = plain(c).trim();
          if (!head && statusCols.includes(j) && t.length && t.length < 34) {
            for (const [re, f] of STATUS) if (re.test(t)) { fill = f; break; }
          }
          return new TableCell({
            width: { size: cols[j], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.TOP,
            margins: { top: 50, bottom: 50, left: 90, right: 90 },
            ...(fill ? { shading: { type: ShadingType.CLEAR, color: 'auto', fill } } : {}),
            // keepLast: the last row also keeps with the next paragraph (its Source or Note line).
            children: cellParas(c, head || (o.kv && j === 0), (keepAll && i < rows.length - 1) || (!!o.keepLast && i === rows.length - 1)),
          });
        }),
      });
    }),
  });
}
function splitRow(line) {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|')) s = s.slice(0, -1);
  return s.replace(/\\\|/g, '\u0000').split('|').map((c) => c.replace(/\u0000/g, '|').trim());
}

// ---- body: # ## ### headings; paragraphs; "- " bullets ("  - " level 2); "1. " numbered
// lists; pipe tables, optionally preceded by "Table: caption" and "{widths: 10,30,60}" and
// followed by "Source: ..." or "Note: ..."; "> " callout; \newpage; fenced blocks
// :::kv (Label :: Value rows), :::sign (signature lines, first in bold), :::center ... ::: ----
const body = [], headings = [];
let paraBuf = [], list = null, tbl = null, pendCaption = null, pendWidths = null;
let afterTable = false, numInst = 0, tableNo = 0, fence = null, fenceLines = [];
function emit(el, isSource = false) {
  if (afterTable && !isSource) body.push(spacer(60));
  afterTable = false;
  body.push(el);
}
let lastPara = null;   // [index in body, text] of the last plain paragraph
let lastTable = null;  // the table just emitted, kept so a Source or Note line can stay with it
function flushPara() { if (paraBuf.length) { const t = paraBuf.join(' '); emit(para(t)); lastPara = [body.length - 1, t]; paraBuf = []; } }
function flushTable() {
  if (!tbl) return;
  if (pendCaption !== null) emit(caption(++tableNo, pendCaption));
  emit(table(tbl, pendWidths));
  lastTable = { idx: body.length - 1, rows: tbl, widths: pendWidths, opts: {} };
  tbl = null; pendCaption = null; pendWidths = null; afterTable = true;
}
function endFence(kind, ls) {
  if (kind === 'kv') {
    if (pendCaption !== null) emit(caption(++tableNo, pendCaption));
    const kvRows = ls.filter((l) => l.includes('::')).map((l) => l.split('::').map((s) => s.trim()));
    const kvOpts = { header: false, kv: true, status: false };
    emit(table(kvRows, pendWidths || [30, 70], kvOpts));
    lastTable = { idx: body.length - 1, rows: kvRows, widths: pendWidths || [30, 70], opts: kvOpts };
    pendCaption = null; pendWidths = null; afterTable = true;
  } else if (kind === 'sign') {
    // Keep the signature on the same page as the paragraph before it.
    if (lastPara && lastPara[0] === body.length - 1) body[lastPara[0]] = para(lastPara[1], true);
    ls.filter((l) => l.trim()).forEach((l, i) => emit(new Paragraph({
      alignment: AlignmentType.RIGHT, keepNext: true, keepLines: true,
      spacing: { before: i === 0 ? 720 : 0, after: 0 }, children: runs(l.trim(), i === 0 ? { bold: true } : {}),
    })));
  } else {
    ls.forEach((l) => emit(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: runs(l.trim()) })));
  }
}
for (const raw of src.split('\n')) {
  const line = raw.replace(/\s+$/, '');
  let m;
  if (fence) {
    if (line.trim() === ':::') { endFence(fence, fenceLines); fence = null; fenceLines = []; } else fenceLines.push(line);
    continue;
  }
  if ((m = line.match(/^:::(\w+)/))) { flushPara(); flushTable(); list = null; fence = m[1]; continue; }
  if (line.startsWith('|')) {
    flushPara(); list = null;
    if (/^\|[\s:|-]+$/.test(line) && line.includes('---')) continue;
    (tbl = tbl || []).push(splitRow(line));
    continue;
  }
  if (tbl) flushTable();
  if (!line.trim()) { flushPara(); list = null; continue; }
  if (line.trim() === '\\newpage') { flushPara(); list = null; emit(new Paragraph({ children: [new PageBreak()] })); continue; }
  if ((m = line.match(/^(#{1,3})\s+(.*)$/))) {
    flushPara(); list = null;
    const lvl = m[1].length;
    if (lvl <= TOCLEVELS) headings.push({ text: m[2], level: lvl });
    emit(heading(lvl, m[2]));
    continue;
  }
  if ((m = line.match(/^Table:\s*(.*)$/))) {
    flushPara(); list = null;
    // A lead-in paragraph right before a table stays on the same page as the table.
    if (lastPara && lastPara[0] === body.length - 1) body[lastPara[0]] = para(lastPara[1], true);
    pendCaption = m[1]; continue;
  }
  if ((m = line.match(/^\{widths:\s*([\d.,\s]+)\}$/))) { pendWidths = m[1].split(',').map(Number); continue; }
  if (afterTable && /^(Source|Sources|Note|Notes):\s/.test(line)) {
    // Rebuild the table so its last row keeps with this line: a note never starts a page alone.
    if (lastTable && lastTable.idx === body.length - 1) body[lastTable.idx] = table(lastTable.rows, lastTable.widths, { ...lastTable.opts, keepLast: true });
    emit(sourceLine(line), true); continue;
  }
  if ((m = line.match(/^(\s*)- (.*)$/))) { flushPara(); list = 'b'; emit(bullet(m[2], m[1].length >= 2 ? 1 : 0)); continue; }
  if ((m = line.match(/^(\s*)\d+\. (.*)$/))) {
    flushPara();
    if (list !== 'n') { numInst += 1; list = 'n'; }
    emit(numbered(m[2], m[1].length >= 2 ? 1 : 0, numInst));
    continue;
  }
  if ((m = line.match(/^> ?(.*)$/))) { flushPara(); list = null; emit(callout(m[1])); continue; }
  paraBuf.push(line.trim());
}
flushPara(); flushTable();

// ---- title page: letterhead, title, particulars, contents ----
const cover = [];
for (const { kind, text } of meta.letterhead) {
  cover.push(new Paragraph({
    alignment: AlignmentType.CENTER, spacing: { after: kind === 'orgmain' ? 40 : 0 },
    children: [new TextRun({ text, bold: kind !== 'orgsub', size: kind === 'orgmain' ? 30 : kind === 'orgsub' ? 19 : 22, color: kind === 'orgmain' ? ACCENT : '000000' })],
  }));
}
if (meta.letterhead.length) cover.push(new Paragraph({ border: { bottom: { style: BorderStyle.DOUBLE, size: 6, color: ACCENT, space: 4 } }, spacing: { after: 360 }, children: [] }));
if (meta.title) cover.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 240, after: 160 }, children: [new TextRun({ text: meta.title, bold: true, size: 38, color: ACCENT })] }));
for (const s of meta.subtitle) cover.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 100 }, children: runs(s, { size: 25, color: '404040' }) }));
if (meta.kv.length) {
  cover.push(spacer(200));
  cover.push(table(meta.kv.map((l) => l.split('::').map((s) => s.trim())), [27, 73], { header: false, kv: true, status: false }));
}
if (/^(true|yes|1)$/i.test(meta.toc || '') && headings.length) {
  cover.push(new Paragraph({ keepNext: true, spacing: { before: 320, after: 100 }, children: [new TextRun({ text: 'Contents', bold: true, size: 26, color: ACCENT })] }));
  for (const h of headings) {
    cover.push(new Paragraph({
      spacing: { after: 30 }, indent: { left: h.level === 2 ? 360 : 0 },
      tabStops: [{ type: TabStopType.RIGHT, position: CONTENT_W, leader: LeaderType.DOT }],
      children: [...runs(h.text, { size: SIZE - 2 }), new TextRun({ size: SIZE - 2, children: [new Tab(), String(pages[h.text] ?? 0)] })],
    }));
  }
}

// ---- header and footer ----
const small = { size: 16, color: '595959' };
const makeHeader = () => new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6', space: 4 } }, children: [new TextRun({ ...small, text: meta.header || '' })] })] });
const makeFooter = () => new Footer({ children: [new Paragraph({
  border: { top: { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6', space: 4 } },
  tabStops: [{ type: TabStopType.RIGHT, position: CONTENT_W }],
  children: [new TextRun({ ...small, text: meta.footer || '' }), new TextRun({ ...small, children: [
    new Tab(), 'Page ', PageNumber.CURRENT, ' of ', PageNumber.TOTAL_PAGES] })],
})] });

const children = cover.length ? [...cover, new Paragraph({ children: [new PageBreak()] }), ...body] : body;
const doc = new Document({
  creator: meta.author || '', title: meta.title || '',
  styles: {
    default: {
      document: { run: { font: FONT, size: SIZE } },
      heading1: { run: { font: FONT, size: 28, bold: true, color: ACCENT }, paragraph: { spacing: { before: 360, after: 140 }, keepNext: true } },
      heading2: { run: { font: FONT, size: 24, bold: true, color: ACCENT }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true } },
      heading3: { run: { font: FONT, size: 22, bold: true, italics: true, color: '404040' }, paragraph: { spacing: { before: 180, after: 80 }, keepNext: true } },
    },
  },
  numbering: { config: [
    { reference: 'bullets', levels: [
      { level: 0, format: LevelFormat.BULLET, text: '\u2022', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 280 } } } },
      { level: 1, format: LevelFormat.BULLET, text: '\u2013', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 800, hanging: 280 } } } }] },
    { reference: 'numbers', levels: [
      { level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 320 } } } },
      { level: 1, format: LevelFormat.LOWER_LETTER, text: '(%2)', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 800, hanging: 380 } } } }] },
    { reference: 'cellbullets', levels: [
      { level: 0, format: LevelFormat.BULLET, text: '\u2022', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 200, hanging: 170 } } } }] },
  ] },
  sections: [{
    properties: { titlePage: true, page: { size: { width: PAGE_W, height: PAGE_H }, margin: { top: 1300, bottom: 1200, left: MARGIN_LR, right: MARGIN_LR, header: 600, footer: 560 } } },
    headers: { default: makeHeader(), first: new Header({ children: [new Paragraph({ children: [] })] }) },
    footers: { default: makeFooter(), first: makeFooter() },
    children,
  }],
});
Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(outPath, buf);
  const hOut = opt('--headings');
  if (hOut) fs.writeFileSync(hOut, JSON.stringify(/^(true|yes|1)$/i.test(meta.toc || '') ? headings : []));
  console.log(`${outPath}: ${body.length} blocks, ${tableNo} numbered tables, ${headings.length} contents entries`);
});
