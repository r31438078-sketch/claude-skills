"""Compact slide-by-slide text of a .pptx: shape text in reading order, tables, chart series, notes.
Usage: python3 -I pptx_extract.py deck.pptx > out.txt"""
import sys, re
from pptx import Presentation
from pptx.util import Emu

def shape_texts(shapes, out):
    items = []
    for sh in shapes:
        try:
            top, left = int(sh.top or 0), int(sh.left or 0)
        except Exception:
            top, left = 0, 0
        if sh.shape_type == 6 and hasattr(sh, "shapes"):  # group
            sub = []
            shape_texts(sh.shapes, sub)
            for t in sub:
                items.append((top, left, t))
            continue
        if getattr(sh, "has_table", False) and sh.has_table:
            rows = []
            for r in sh.table.rows:
                rows.append(" | ".join(c.text.strip().replace("\n", " ") for c in r.cells))
            items.append((top, left, "[TABLE]\n" + "\n".join(rows)))
            continue
        if getattr(sh, "has_chart", False) and sh.has_chart:
            ch = sh.chart
            parts = ["[CHART " + str(ch.chart_type) + "]"]
            try:
                cats = list(ch.plots[0].categories)
                for s in ch.plots[0].series:
                    parts.append(f"{s.name}: " + ", ".join(f"{c}={v}" for c, v in zip(cats, s.values)))
            except Exception as e:
                parts.append(f"(chart data unreadable: {e})")
            items.append((top, left, "\n".join(parts)))
            continue
        if getattr(sh, "has_text_frame", False) and sh.has_text_frame:
            t = "\n".join(p.text.strip() for p in sh.text_frame.paragraphs if p.text.strip())
            if t:
                items.append((top, left, t))
    items.sort(key=lambda x: (round(x[0] / 300000), x[1]))  # rows of ~0.8 cm, then left to right
    out.extend(t for _, _, t in items)

p = Presentation(sys.argv[1])
for i, s in enumerate(p.slides, 1):
    texts = []
    shape_texts(s.shapes, texts)
    body = " / ".join(t.replace("\n", " / ") for t in texts)
    body = re.sub(r"\s+", " ", body)
    print(f"### S{i}: {body}")
    if s.has_notes_slide:
        n = re.sub(r"\s+", " ", s.notes_slide.notes_text_frame.text).strip()
        if n:
            print(f"NOTES: {n}")
    print()
