#!/usr/bin/env python3
"""NBME item-writing-flaws heuristic checker.

Deterministic, best-effort detection of the classic "test-wiseness" cues
that let a well-prepared-but-uncertain test-taker guess a single-best-answer
question correctly without the targeted knowledge. See ../references/flaws.md
for worked examples of each flaw this catches.

These checks are conservative and only ever *flag* issues for human review;
they never auto-edit content. Several of them (word overlap, frequency
language) have legitimate uses that only a human can judge in context, so a
blind auto-fix would just as happily mangle correct usage as catch a real
flaw.

Usage as a library:

    from item_flaws import check_question, check_batch_leakage

    warnings = check_question(
        stem="A 45-year-old presents with...",
        options=[
            {"text": "Option A text", "is_correct": False},
            {"text": "Option B text", "is_correct": True},
            ...
        ],
    )

Usage as a CLI (reads a JSON file: a list of {"stem": ..., "options": [...]}):

    python item_flaws.py questions.json
"""
from __future__ import annotations

import json
import re
import sys
from typing import Dict, List, TypedDict


class OptionDict(TypedDict):
    text: str
    is_correct: bool


ABSOLUTE_TERMS = [
    "always", "never", "only", "all patients", "all cases", "none",
    "every", "invariably", "exclusively",
]

# Opposite-word pairs that, if two of the five options are drawn one from
# each side, make the pair "collectively exhaustive": the correct answer
# must be one of just those two regardless of the underlying scenario, so a
# test-taker can narrow 5 options to 2 on logic alone. Extend this list for
# your own domain (e.g. add "up"/"down", "gain"/"loss" if relevant).
EXHAUSTIVE_PAIRS = [
    ("increase", "decrease"), ("elevated", "reduced"), ("elevated", "low"),
    ("high", "low"), ("more", "less"), ("positive", "negative"),
    ("benign", "malignant"), ("hyper", "hypo"), ("gain", "loss"),
    ("present", "absent"),
]

FREQUENCY_TERMS = [
    "usually", "often", "commonly", "frequently", "rarely",
    "occasionally", "sometimes", "typically", "generally",
]

# Common words that are too generic to count as a meaningful stem/option
# overlap for the clang-cue check. Tune this list for your domain: add
# whatever scaffolding words your stems always use (e.g. "patient",
# "diagnosis") so they don't drown out genuine cues.
STOPWORDS = {
    "the", "and", "with", "that", "this", "from", "have", "which", "there",
    "their", "would", "could", "should", "about", "these", "those", "into",
    "most", "likely", "next", "best", "following", "patient", "presents",
    "history", "shows", "reveals", "given", "what", "step", "management",
}


def _distinctive_words(text: str) -> set:
    words = re.findall(r"[a-zA-Z][a-zA-Z\-]{4,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def check_question(stem: str, options: List[OptionDict]) -> List[str]:
    """Check one single-best-answer question. Silently returns [] if the
    option set isn't exactly one correct among five (a different check
    should already be validating item structure before this runs)."""
    warnings: List[str] = []

    if len(options) != 5:
        return warnings
    correct = [o for o in options if o["is_correct"]]
    if len(correct) != 1:
        return warnings
    correct_text = correct[0]["text"]

    # 1. Absolute terms and vague frequency language in any option.
    for o in options:
        lower = o["text"].lower()
        for term in ABSOLUTE_TERMS:
            if re.search(rf"\b{re.escape(term)}\b", lower):
                marker = "correct" if o["is_correct"] else "incorrect"
                warnings.append(f"Absolute term '{term}' in {marker} option: \"{o['text']}\"")
        for term in FREQUENCY_TERMS:
            if re.search(rf"\b{term}\b", lower):
                warnings.append(f"Vague frequency term '{term}' in option: \"{o['text']}\"")

    # 2. Collectively-exhaustive option pairs.
    option_texts_lower = [o["text"].lower() for o in options]
    for a, b in EXHAUSTIVE_PAIRS:
        has_a = any(re.search(rf"\b{a}\w*\b", t) for t in option_texts_lower)
        has_b = any(re.search(rf"\b{b}\w*\b", t) for t in option_texts_lower)
        if has_a and has_b:
            warnings.append(
                f"Options contain an opposite pair ('{a}' / '{b}'): the correct "
                "answer may be guessable as one of just these two on logic alone."
            )

    # 3. Clang/word-repeat cueing: a distinctive stem word that appears in
    #    the correct option's text but in none of the incorrect options'.
    stem_words = _distinctive_words(stem)
    correct_words = _distinctive_words(correct_text)
    for word in sorted(stem_words & correct_words):
        in_incorrect = any(
            word in _distinctive_words(o["text"]) for o in options if not o["is_correct"]
        )
        if not in_incorrect:
            warnings.append(
                f"Possible clang cue: stem word '{word}' appears in the correct "
                "option but no incorrect option."
            )

    # 4. Option-length/specificity cueing.
    incorrect_lengths = [len(o["text"].strip()) for o in options if not o["is_correct"]]
    avg_incorrect = sum(incorrect_lengths) / len(incorrect_lengths) if incorrect_lengths else 0
    if avg_incorrect and len(correct_text.strip()) > avg_incorrect * 1.15:
        pct = (len(correct_text.strip()) / avg_incorrect - 1) * 100
        warnings.append(
            f"Correct option is {pct:.0f}% longer (by character count) than "
            "the average incorrect option: possible length/specificity cueing."
        )

    return warnings


def check_batch_leakage(questions: List[Dict]) -> List[str]:
    """Flag a question whose correct-answer text appears verbatim inside
    another question's stem or options in the same batch, a common
    accidental leak when a whole batch is generated in one pass. Each item
    in `questions` is {"stem": str, "options": [OptionDict, ...]}."""
    warnings: List[str] = []
    correct_answers = []
    for i, q in enumerate(questions):
        correct = [o["text"] for o in q["options"] if o["is_correct"]]
        if correct:
            correct_answers.append((i, correct[0]))

    for i, q in enumerate(questions):
        haystack = (q["stem"] + " " + " ".join(o["text"] for o in q["options"])).lower()
        for j, answer in correct_answers:
            if j == i or len(answer) < 8:
                continue
            if answer.lower() in haystack:
                warnings.append(
                    f"Question {i + 1} contains question {j + 1}'s correct answer "
                    f"text (\"{answer}\") verbatim: possible cross-question leakage."
                )
    return warnings


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Usage: python item_flaws.py <questions.json>")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)

    any_flagged = False
    for i, q in enumerate(data, start=1):
        warnings = check_question(q["stem"], q["options"])
        if warnings:
            any_flagged = True
            print(f"\nQuestion {i}: {q['stem'][:80]}...")
            for w in warnings:
                print(f"  - {w}")

    batch_warnings = check_batch_leakage(data)
    if batch_warnings:
        any_flagged = True
        print("\nBatch-level:")
        for w in batch_warnings:
            print(f"  - {w}")

    if not any_flagged:
        print("No item-writing flaws detected.")


if __name__ == "__main__":
    main()
