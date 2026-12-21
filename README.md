# claude-skills

Agent skills for Claude Code, stored in `.claude/skills/`.

| Skill | Source | What it does |
| --- | --- | --- |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) (MIT, commit `fbf1a44`) | Finds and installs skills from [skills.sh](https://skills.sh/) with `npx skills`. |
| `hyperframes` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes) (Apache-2.0, commit `78a0dea`) | Makes, edits and renders videos with HyperFrames (HTML rendered to video). |
| `hyperframes-cli` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes-cli) (Apache-2.0, commit `78a0dea`) | Runs the HyperFrames CLI: scaffold, check, preview, render and project history. |
| `hyperframes-registry` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes-registry) (Apache-2.0, commit `78a0dea`) | About 450 ready-made blocks: transitions, titles, captions, charts and effects. |
| `media-use` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/media-use) (Apache-2.0, commit `78a0dea`) | Music, sound effects, voiceover, images, avatars and colour grading, with HeyGen or free tools. |
| `figma` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/figma) (Apache-2.0, commit `78a0dea`) | Uses Figma designs, brand tokens and components in a HyperFrames video. |
| `remotion-to-hyperframes` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/remotion-to-hyperframes) (Apache-2.0, commit `78a0dea`) | Ports Remotion, Lottie, Three.js and other animation work into HyperFrames. |
| `reverse-any-video` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/reverse-any-video) (Apache-2.0, commit `78a0dea`) | Rebuilds an existing video as an editable HyperFrames project. |
| `slideshow` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/slideshow) (Apache-2.0, commit `78a0dea`) | Live HyperFrames slideshows with presenter mode. |
| `style-sampling` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/style-sampling) (Apache-2.0, commit `78a0dea`) | New episodes in one of five proven explainer styles. |
| `agent-wrapped` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/community/agent-wrapped) (Apache-2.0, commit `78a0dea`) | Optional community skill: a personal Wrapped video from local agent history. |
| `agent-browser` | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) (Apache-2.0, commit `04a1760`) | Browser automation through the `agent-browser` CLI. Needs `npm i -g agent-browser`. |
| `find-docs` | [upstash/context7](https://github.com/upstash/context7/tree/main/skills/find-docs) (MIT, commit `4045419`) | Current docs and code examples for almost any library, through the Context7 CLI (`npx ctx7`). |
| `source-driven-development` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/main/skills/source-driven-development) (MIT, commit `6d9652e`) | Checks the official docs before writing framework code, and cites them. |
| `shadcn` | [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/main/skills/shadcn) (MIT, commit `b37b8de`) | Adds, customizes and fixes shadcn/ui components. Runs `npx shadcn@latest info --json` when it loads. |
| `emil-design-eng` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/main/skills/emil-design-eng) (MIT, commit `82d613b`) | UI polish and animation details from Emil Kowalski. |
| `algorithmic-art` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/algorithmic-art) (Apache-2.0, commit `c82f95b`) | Generative art with p5.js. |
| `canvas-design` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/canvas-design) (Apache-2.0, commit `c82f95b`) | Posters and visual art as PNG or PDF. Its fonts are under the SIL Open Font License. |
| `slack-gif-creator` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/slack-gif-creator) (Apache-2.0, commit `c82f95b`) | Animated GIFs sized for Slack. Needs Pillow. |
| `mcp-builder` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) (Apache-2.0, commit `c82f95b`) | Guide to building MCP servers. |
| `grill-me` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) (MIT, commit `6634aff`) | `/grill-me` asks you hard questions about a plan to sharpen it. Uses `grilling`. |
| `grilling` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) (MIT, commit `6634aff`) | The questioning method behind `/grill-me`. |
| `handoff` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) (MIT, commit `6634aff`) | `/handoff` writes a summary so a new session can pick up the work. |

Skills in `.claude/skills/` load automatically in Claude Code sessions opened in this repository.
To use one in every project, copy its folder to `~/.claude/skills/`.

`agent-browser` is a pointer to the `agent-browser` CLI and needs it installed. To use a browser that is
already installed instead of the one `agent-browser install` downloads, set `AGENT_BROWSER_EXECUTABLE_PATH`.

`find-docs` works without an account, but its free monthly quota is shared and can run out. A free API key from
[context7.com/dashboard](https://context7.com/dashboard) lifts the limit.

Not copied here because their repos have no license file; get them from upstream:
`ast-grep` ([ast-grep/agent-skill](https://github.com/ast-grep/agent-skill), needs `npm i -g @ast-grep/cli`), and
`web-design-guidelines`, `vercel-composition-patterns` and `vercel-react-view-transitions`
([vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)).

`opensrc` ([vercel-labs/opensrc](https://github.com/vercel-labs/opensrc)) is left out: its CLI trusts only its own
built-in certificates, so it can't download through the HTTPS proxy in Claude Code cloud sessions.
