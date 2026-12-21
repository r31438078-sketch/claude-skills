# claude-skills

Agent skills for Claude Code, stored in `.claude/skills/`.

| Skill | Source | What it does |
| --- | --- | --- |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) (MIT, commit `fbf1a44`) | Finds and installs skills from [skills.sh](https://skills.sh/) with `npx skills`. |

Skills in `.claude/skills/` load automatically in Claude Code sessions opened in this repository.
To use one in every project, copy its folder to `~/.claude/skills/`.
