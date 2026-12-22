#!/usr/bin/env python3
"""Summarise pre/post test scores for a training report.

Usage:
  python3 -I prepost.py scores.csv [--max 20] [--pass 14] [--out DIR] [--title TEXT]

The CSV needs a header with the columns id, pre and post (any case; other
columns are ignored). A blank pre or post means the person missed that test.
Only people with both scores enter the paired statistics.

Writes to DIR (default: prepost-out):
  prepost-summary.md    a table to paste into the report
  prepost-summary.json  the same numbers for other tools
  prepost-chart.png     each person's change and the means with 95% CI
                        (needs matplotlib; skipped with a note if missing)
"""
import argparse
import csv
import json
import math
import os
import statistics
import sys


def betacf(a, b, x):
    """Continued fraction for the incomplete beta function (Numerical Recipes)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 3e-14:
            break
    return h


def betai(a, b, x):
    """Regularised incomplete beta I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log(1.0 - x)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbt) * betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t, df):
    return betai(df / 2.0, 0.5, df / (df + t * t))


def t_critical(df, alpha=0.05):
    lo, hi = 0.0, 1000.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if t_two_sided_p(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def number(text):
    text = (text or "").strip()
    if text == "":
        return None
    return float(text)


def read_scores(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            sys.exit("the CSV has no header row")
        cols = {name.strip().lower(): name for name in reader.fieldnames}
        missing = [c for c in ("id", "pre", "post") if c not in cols]
        if missing:
            sys.exit("the CSV needs the columns id, pre and post; missing: " + ", ".join(missing))
        rows = []
        for line, row in enumerate(reader, start=2):
            try:
                rows.append((row[cols["id"]].strip(), number(row[cols["pre"]]), number(row[cols["post"]])))
            except ValueError:
                sys.exit(f"line {line}: pre and post must be numbers or blank")
    return rows


def describe(values):
    return {
        "n": len(values),
        "mean": statistics.fmean(values) if values else None,
        "sd": statistics.stdev(values) if len(values) > 1 else None,
        "median": statistics.median(values) if values else None,
        "min": min(values) if values else None,
        "max": max(values) if values else None,
    }


def analyse(rows, max_score=None, pass_mark=None):
    paired = [(i, a, b) for i, a, b in rows if a is not None and b is not None]
    pre = [a for _, a, _ in paired]
    post = [b for _, _, b in paired]
    diffs = [b - a for a, b in zip(pre, post)]
    out = {
        "n_rows": len(rows),
        "n_paired": len(paired),
        "n_pre_only": sum(1 for _, a, b in rows if a is not None and b is None),
        "n_post_only": sum(1 for _, a, b in rows if a is None and b is not None),
        "pre": describe(pre),
        "post": describe(post),
        "gain": describe(diffs),
        "improved": sum(1 for d in diffs if d > 0),
        "same": sum(1 for d in diffs if d == 0),
        "declined": sum(1 for d in diffs if d < 0),
    }
    n = len(diffs)
    if n >= 2:
        mean_d, sd_d = statistics.fmean(diffs), statistics.stdev(diffs)
        df = n - 1
        tcrit = t_critical(df)
        if sd_d > 0:
            t = mean_d / (sd_d / math.sqrt(n))
            p = t_two_sided_p(abs(t), df)
            half = tcrit * sd_d / math.sqrt(n)
            out["paired_t"] = {"t": t, "df": df, "p": p}
            out["gain_ci95"] = [mean_d - half, mean_d + half]
            out["effect_size_dz"] = mean_d / sd_d
        else:
            out["paired_t"] = {"t": None, "df": df, "p": None,
                               "note": "every person changed by the same amount, so a t-test does not apply"}
            out["gain_ci95"] = [mean_d, mean_d]
    if max_score:
        mp, mq = out["pre"]["mean"], out["post"]["mean"]
        if mp is not None and mq is not None:
            out["max_score"] = max_score
            out["pre_percent"] = 100.0 * mp / max_score
            out["post_percent"] = 100.0 * mq / max_score
            if max_score - mp > 0:
                out["normalised_gain"] = (mq - mp) / (max_score - mp)
    if pass_mark is not None and n:
        out["pass_mark"] = pass_mark
        out["passed_pre"] = sum(1 for a in pre if a >= pass_mark)
        out["passed_post"] = sum(1 for b in post if b >= pass_mark)
    return out, paired


def fmt(x, digits=1):
    return "-" if x is None else f"{x:.{digits}f}"


def p_text(p):
    if p is None:
        return "p not defined"
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def markdown(s, title):
    n = s["n_paired"]
    lines = [f"**{title}** (n = {n} with both tests"
             + (f"; {s['n_pre_only']} pre only, {s['n_post_only']} post only" if s["n_pre_only"] or s["n_post_only"] else "")
             + ")", "",
             "| | Pre-test | Post-test | Change |", "|---|---|---|---|"]
    pre, post, gain = s["pre"], s["post"], s["gain"]
    lines.append(f"| Mean (SD) | {fmt(pre['mean'])} ({fmt(pre['sd'])}) | {fmt(post['mean'])} ({fmt(post['sd'])}) "
                 f"| {fmt(gain['mean'])} ({fmt(gain['sd'])}) |")
    lines.append(f"| Median (min-max) | {fmt(pre['median'])} ({fmt(pre['min'])}-{fmt(pre['max'])}) "
                 f"| {fmt(post['median'])} ({fmt(post['min'])}-{fmt(post['max'])}) | {fmt(gain['median'])} |")
    if "max_score" in s:
        lines.append(f"| Mean % of {s['max_score']:g} | {fmt(s['pre_percent'])}% | {fmt(s['post_percent'])}% "
                     f"| {fmt(s['post_percent'] - s['pre_percent'])} points |")
    if "pass_mark" in s:
        lines.append(f"| Scored {s['pass_mark']:g} or more | {s['passed_pre']} of {n} | {s['passed_post']} of {n} | |")
    lines.append("")
    if "paired_t" in s:
        pt = s["paired_t"]
        ci = s["gain_ci95"]
        if pt["t"] is None:
            lines.append(f"- Mean gain {fmt(gain['mean'])}; {pt['note']}.")
        else:
            lines.append(f"- Mean gain {fmt(gain['mean'])} (95% CI {fmt(ci[0])} to {fmt(ci[1])}); paired t-test "
                         f"t({pt['df']}) = {pt['t']:.2f}, {p_text(pt['p'])}.")
        if s.get("effect_size_dz") is not None:
            lines.append(f"- Effect size (Cohen's dz): {s['effect_size_dz']:.2f}.")
    if "normalised_gain" in s:
        lines.append(f"- Normalised gain: {s['normalised_gain']:.2f} (share of the possible improvement achieved).")
    lines.append(f"- Improved: {s['improved']} of {n}; no change: {s['same']}; lower: {s['declined']}.")
    if n < 10:
        lines.append("- n is small: read the p-value with caution and rely on the medians as well.")
    return "\n".join(lines) + "\n"


def chart(paired, s, path, title, max_score):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return "matplotlib is not installed, so no chart was drawn (pip install matplotlib)"
    fig, ax = plt.subplots(figsize=(6.4, 4.8), dpi=200)
    for _, a, b in paired:
        colour = "#2e7d32" if b > a else ("#c62828" if b < a else "#9e9e9e")
        ax.plot([0, 1], [a, b], color=colour, alpha=0.35, linewidth=1)
    means = [s["pre"]["mean"], s["post"]["mean"]]
    errs = []
    for key in ("pre", "post"):
        d = s[key]
        if d["n"] > 1 and d["sd"] is not None:
            errs.append(t_critical(d["n"] - 1) * d["sd"] / math.sqrt(d["n"]))
        else:
            errs.append(0.0)
    ax.errorbar([0, 1], means, yerr=errs, color="#0d47a1", linewidth=2.5, marker="o", markersize=8, capsize=6,
                label="Mean with 95% CI")
    for x, m, dx, ha in ((0, means[0], -14, "right"), (1, means[1], 14, "left")):
        ax.annotate(f"{m:.1f}", (x, m), textcoords="offset points", xytext=(dx, 0), va="center", ha=ha,
                    fontsize=11, color="#0d47a1", fontweight="bold")
    ax.set_xticks([0, 1], ["Pre-test", "Post-test"])
    ax.set_xlim(-0.35, 1.35)
    if max_score:
        ax.set_ylim(0, max_score * 1.05)
    ax.set_ylabel("Score" + (f" (out of {max_score:g})" if max_score else ""))
    ax.set_title(f"{title}\n(n = {s['n_paired']}; green = improved, red = lower)", fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower right", frameon=False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("csv")
    parser.add_argument("--max", type=float, help="highest possible score, for percentages and normalised gain")
    parser.add_argument("--pass", dest="pass_mark", type=float, help="pass mark in score units")
    parser.add_argument("--out", default="prepost-out", help="folder for the outputs")
    parser.add_argument("--title", default="Pre- and post-test scores")
    args = parser.parse_args()

    rows = read_scores(args.csv)
    summary, paired = analyse(rows, args.max, args.pass_mark)
    if summary["n_paired"] == 0:
        sys.exit("nobody has both a pre and a post score")
    os.makedirs(args.out, exist_ok=True)
    text = markdown(summary, args.title)
    with open(os.path.join(args.out, "prepost-summary.md"), "w", encoding="utf-8") as handle:
        handle.write(text)
    with open(os.path.join(args.out, "prepost-summary.json"), "w", encoding="utf-8") as handle:
        json.dump(summary, handle, indent=2)
    note = chart(paired, summary, os.path.join(args.out, "prepost-chart.png"), args.title, args.max)
    print(text)
    print(note or f"chart: {os.path.join(args.out, 'prepost-chart.png')}")


if __name__ == "__main__":
    main()
