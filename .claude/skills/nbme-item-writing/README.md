# nbme-item-writing

A [Claude Code Skill](https://docs.claude.com/en/docs/claude-code/skills) for writing and reviewing single-best-answer / multiple-choice exam questions (medical, dental, nursing, licensing/board-style, or any other MCQ question bank) using the NBME item-writing-flaws framework.

It catches the classic "test-wiseness" construction flaws that let a well-prepared-but-uncertain test-taker guess a question correctly without the knowledge it's meant to test — collectively-exhaustive option pairs, absolute-term cues, clang/word-repeat cues, length/specificity cueing, non-functional distractors, and cross-question leakage in a batch. See [`SKILL.md`](SKILL.md) for the full checklist and [`references/flaws.md`](references/flaws.md) for worked good/bad examples of each flaw.

## Install

Claude Code loads personal skills from `~/.claude/skills/`. Clone this repo directly into that directory, under the same name it already uses:

```bash
git clone https://github.com/ovij/nbme-item-writing.git ~/.claude/skills/nbme-item-writing
```

That's it — no build step, no dependencies. The skill is picked up automatically the next time you start (or restart) a Claude Code session; you don't need to run or activate anything yourself.

**Project-local install (optional):** if you'd rather scope this to a single project instead of making it available everywhere, clone it into that project's `.claude/skills/` directory instead:

```bash
git clone https://github.com/ovij/nbme-item-writing.git .claude/skills/nbme-item-writing
```

**Verify it installed correctly:**

```bash
ls ~/.claude/skills/nbme-item-writing
# should list: README.md  SKILL.md  references/  scripts/
```

## Using it

You don't need to invoke anything by name — Claude will consult this skill automatically whenever you ask it to write, review, or QC single-best-answer exam questions (MCQs, item banks, board-style questions, distractors, etc.), because that's what its description tells Claude to watch for.

If you want to run the mechanical checks yourself outside of a Claude Code session, `scripts/item_flaws.py` is a standalone, dependency-free Python script (stdlib only, works with any Python 3.8+):

```bash
python scripts/item_flaws.py questions.json
```

where `questions.json` is a list of `{"stem": ..., "options": [{"text": ..., "is_correct": ...}, ...]}` objects. See the docstring at the top of the script for the exact format and for how to use its functions as a library instead of a CLI.

## What's in here

```
nbme-item-writing/
├── SKILL.md              # the checklist Claude reads when this skill triggers
├── references/
│   └── flaws.md           # the same checklist with worked flawed/fixed examples
└── scripts/
    └── item_flaws.py       # standalone heuristic scanner for the mechanically-checkable flaws
```

## License

MIT
