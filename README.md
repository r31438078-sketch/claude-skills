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

Skills in `.claude/skills/` load automatically in Claude Code sessions opened in this repository.
To use one in every project, copy its folder to `~/.claude/skills/`.

`agent-browser` is a pointer to the `agent-browser` CLI and needs it installed. To use a browser that is
already installed instead of the one `agent-browser install` downloads, set `AGENT_BROWSER_EXECUTABLE_PATH`.
