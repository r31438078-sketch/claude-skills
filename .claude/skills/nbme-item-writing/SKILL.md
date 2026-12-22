---
name: nbme-item-writing
description: Write, review, or QC single-best-answer / multiple-choice exam questions (medical, dental, nursing, or any licensing- or board-style question bank) using the NBME item-writing-flaws framework. Use this whenever the user asks to write MCQs, exam items, quiz questions, question banks, distractors, vignette-based questions, USMLE/NBME/board-style items, or asks why a test question is "guessable", "has a giveaway", feels gameable, or needs a quality check on option design, distractor plausibility, or answer cueing, even if they don't name the framework explicitly.
---

# NBME item-writing-flaws framework

Single-best-answer questions can be clinically (or factually) accurate and
still be bad assessment items, because a well-prepared-but-uncertain
test-taker can guess the right answer through test-wiseness cues in how the
item is *constructed*, without the knowledge the item is meant to test.
This skill is a checklist and a set of heuristic checks for catching those
construction flaws, separately from checking whether the content itself is
correct.

Use it in two ways:
1. **While drafting** new single-best-answer items: hold every item to the
   checklist below as you write it, not just at the end.
2. **While reviewing** existing items (someone else's question bank, an
   old export, a batch you already generated): read the checklist and go
   through each item against it, then optionally run the scanner script in
   `scripts/item_flaws.py` for the mechanically-checkable subset.

## The checklist

### Content flaws
- **Unfocused stem**: cover the options and read the stem alone. A
  well-prepared reader should be able to commit to an answer before seeing
  any option. If the stem could plausibly support several different "best"
  answers depending on what options follow, the stem needs more
  information, not better distractors.
- **Window dressing**: every fact in a vignette should either be needed for
  the reasoning or be a genuine distractor lead. Padding a stem with
  clinical-sounding detail that does nothing wastes the reader's time and
  can accidentally introduce a false lead.
- **Testing trivia over judgment**: prefer items that test a clinically or
  professionally important decision over items that test an isolated,
  low-yield fact, unless that fact is itself safety-critical.
- **Negatively phrased stems** ("which of the following is NOT...",
  "...except"): avoid unless there is genuinely no better way to test the
  concept; negatives are read carelessly and test reading, not knowledge.

### Grammatical and logical cues
- **Grammatical mismatch**: if the stem is a completion ("...caused by
  a/an ___"), every option must fit the stem's grammar equally, or the
  reader can eliminate options on grammar alone. (Less relevant if every
  stem is a full question ending "?", which sidesteps this flaw entirely,
  but check it if any stem uses a completion format.)
- **Collectively exhaustive options**: never include two options that are
  direct opposites of each other (increased/decreased, positive/negative,
  high/low, benign/malignant, present/absent, etc.). If two of five options
  cover all logical possibilities, the answer must be one of those two
  regardless of subject knowledge, cutting a 5-option question to a 2-option
  guess.
- **Absolute terms** ("always", "never", "only", "all", "none") in a
  distractor make it trivially eliminable by test-wiseness alone, since
  absolute claims are rarely true in a professional/clinical context. Only
  use one if it applies equally across multiple options so it isn't a
  unique tell.
- **Clang / word-repeat cues**: if a distinctive word or root from the stem
  reappears in only the correct option, that's a giveaway independent of
  knowledge. Either put the term in a distractor too, or rephrase.

### Item-writer's-habit cues
- **Length/specificity cueing**: the correct option should not be
  noticeably longer, more qualified, more technically precise, or more
  "textbook perfect" than the distractors. A common rule of thumb: the
  correct option should not be more than about 10-15% longer by character
  count than the average distractor. If it is, either trim the correct
  option (move extra detail into the explanation, which isn't shown during
  the exam) or add comparable detail to the distractors.
- **Non-random correct-answer position**: across a batch, vary which
  position (A-E) holds the correct answer; don't cluster it.
- **Non-functional distractors**: a distractor that's obviously wrong to
  anyone regardless of subject knowledge isn't testing anything. It
  effectively reduces the option count and increases the guessing rate.
  Every distractor should be a near-miss: a common misconception, a
  related-but-wrong condition/step, or a correct idea applied to the wrong
  scenario.

### Language precision
- **Vague frequency terms** ("usually", "often", "commonly", "rarely",
  "typically") can make more than one option defensibly "correct"
  depending on how the reader weighs the word. Use them only where they
  don't create ambiguity about which single option is best.

### Batch-level (only relevant when generating/reviewing a set together)
- **Cross-question leakage**: one item's stem, options, or explanation
  should never give away, or hint at, the correct answer to a different
  item in the same batch. This is an easy accidental leak when a whole
  batch is drafted in one pass, since the same facts are fresh in mind for
  every item.

## Applying this in a pipeline (not just one-off writing)

If you're building or maintaining an automated or semi-automated question
generation pipeline (an LLM prompt, a script, a batch job), don't rely on
prompt instructions alone for the mechanically-checkable flaws. Two things
are worth doing every time:

1. **Put the checklist in the system prompt / instructions** the model
   sees, in the model's own words if useful, so it self-checks during
   drafting (a "Phase B: QC" step that explicitly re-reads the checklist
   against each item works well).
2. **Run a deterministic scan afterward** for the subset that's mechanically
   detectable: absolute terms, collectively-exhaustive pairs, clang/word
   repeats, option-length cueing, and batch-level leakage. These are cheap,
   reliable regex/heuristic checks that catch what LLM self-review misses,
   and they should be **warnings for human review, not auto-edits** —
   several of them (word overlap, frequency language) have legitimate uses
   that only a human can judge in context, so don't have code silently
   rewrite content based on them.

`scripts/item_flaws.py` is a standalone, dependency-free Python script that
implements check #2 in a form you can drop into any project (import its
functions, or run it as a CLI against a JSON export). Read it before
reimplementing this logic from scratch.

See `references/flaws.md` for the same checklist with worked good/bad
examples for each flaw, useful when you want to show *why* a specific item
is flawed rather than just citing the rule name.
