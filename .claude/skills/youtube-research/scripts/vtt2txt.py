#!/usr/bin/env python3
"""Turn a YouTube WebVTT caption file into clean, timestamped text.

Usage: python3 -I vtt2txt.py captions.vtt [--every SECONDS]

Auto-generated YouTube captions repeat each line two or three times as the
text scrolls, and carry inline word timings. This drops the timing tags and
the repeats, then prints one paragraph per block of about --every seconds
(default 30), each starting with its [h:mm:ss] start time.
"""
import re
import sys

TIME = re.compile(r"(\d+):(\d{2}):(\d{2})\.(\d{3})\s+-->")
TAG = re.compile(r"<[^>]+>")


def seconds(match):
    h, m, s, ms = (int(g) for g in match.groups())
    return h * 3600 + m * 60 + s + ms / 1000


def stamp(t):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}"


def cues(text):
    start = None
    for line in text.splitlines():
        m = TIME.match(line)
        if m:
            start = seconds(m)
            continue
        line = TAG.sub("", line).strip()
        if start is None or not line or line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
            continue
        yield start, line


def main(argv):
    if not argv:
        sys.exit(__doc__)
    every = 30.0
    if "--every" in argv:
        i = argv.index("--every")
        every = float(argv[i + 1])
        del argv[i:i + 2]
    with open(argv[0], encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    seen, para, para_start = [], [], None
    for start, line in cues(raw):
        if line in seen[-3:]:
            continue  # rolling-caption repeat
        seen.append(line)
        if para_start is None:
            para_start = start
        elif start - para_start >= every and para:
            print(f"[{stamp(para_start)}] {' '.join(para)}\n")
            para, para_start = [], start
        para.append(line)
    if para:
        print(f"[{stamp(para_start)}] {' '.join(para)}")


if __name__ == "__main__":
    main(sys.argv[1:])
