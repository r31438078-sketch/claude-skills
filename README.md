# claude-skills

Agent skills for Claude Code, stored in `.claude/skills/`.

| Skill | Source | What it does |
| --- | --- | --- |
| `find-skills` | [vercel-labs/skills](https://github.com/vercel-labs/skills) (MIT, commit `fbf1a44`) | Finds and installs skills from [skills.sh](https://skills.sh/) with `npx skills`. |
| `hyperframes` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes) (Apache-2.0, commit `c5637d3`) | Makes, edits and renders videos with HyperFrames (HTML rendered to video). |
| `hyperframes-cli` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes-cli) (Apache-2.0, commit `c5637d3`) | Runs the HyperFrames CLI: scaffold, check, preview, render and project history. |
| `hyperframes-registry` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/hyperframes-registry) (Apache-2.0, commit `c5637d3`) | About 450 ready-made blocks: transitions, titles, captions, charts and effects. |
| `media-use` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/media-use) (Apache-2.0, commit `c5637d3`) | Music, sound effects, voiceover, images, avatars and colour grading, with HeyGen or free tools. |
| `figma` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/figma) (Apache-2.0, commit `c5637d3`) | Uses Figma designs, brand tokens and components in a HyperFrames video. |
| `remotion-to-hyperframes` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/remotion-to-hyperframes) (Apache-2.0, commit `c5637d3`) | Ports Remotion, Lottie, Three.js and other animation work into HyperFrames. |
| `reverse-any-video` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/reverse-any-video) (Apache-2.0, commit `c5637d3`) | Rebuilds an existing video as an editable HyperFrames project. |
| `slideshow` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/slideshow) (Apache-2.0, commit `c5637d3`) | Live HyperFrames slideshows with presenter mode. |
| `style-sampling` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/style-sampling) (Apache-2.0, commit `c5637d3`) | New episodes in one of five proven explainer styles. |
| `agent-wrapped` | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes/tree/main/skills/community/agent-wrapped) (Apache-2.0, commit `c5637d3`) | Optional community skill: a personal Wrapped video from local agent history. |
| `agent-browser` | [vercel-labs/agent-browser](https://github.com/vercel-labs/agent-browser/tree/main/skills/agent-browser) (Apache-2.0, commit `4afc37c`) | Browser automation through the `agent-browser` CLI. Needs `npm i -g agent-browser`. |
| `find-docs` | [upstash/context7](https://github.com/upstash/context7/tree/main/skills/find-docs) (MIT, commit `4045419`) | Current docs and code examples for almost any library, through the Context7 CLI (`npx ctx7`). |
| `source-driven-development` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/main/skills/source-driven-development) (MIT, commit `6d9652e`) | Checks the official docs before writing framework code, and cites them. |
| `shadcn` | [shadcn-ui/ui](https://github.com/shadcn-ui/ui/tree/main/skills/shadcn) (MIT, commit `b37b8de`) | Adds, customizes and fixes shadcn/ui components. Runs `npx shadcn@latest info --json` when it loads. |
| `emil-design-eng` | [emilkowalski/skills](https://github.com/emilkowalski/skills/tree/main/skills/emil-design-eng) (MIT, commit `82d613b`) | UI polish and animation details from Emil Kowalski. |
| `algorithmic-art` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/algorithmic-art) (Apache-2.0, commit `c82f95b`) | Generative art with p5.js. |
| `canvas-design` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/canvas-design) (Apache-2.0, commit `c82f95b`) | Posters and visual art as PNG or PDF. Its fonts are under the SIL Open Font License; see its THIRD_PARTY_NOTICES.md. |
| `slack-gif-creator` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/slack-gif-creator) (Apache-2.0, commit `c82f95b`) | Animated GIFs sized for Slack. Needs Pillow. |
| `mcp-builder` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/mcp-builder) (Apache-2.0, commit `c82f95b`) | Guide to building MCP servers. |
| `grill-me` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) (MIT, commit `6634aff`) | `/grill-me` asks you hard questions about a plan to sharpen it. Uses `grilling`. |
| `grilling` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/grilling) (MIT, commit `6634aff`) | The questioning method behind `/grill-me`. |
| `handoff` | [mattpocock/skills](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) (MIT, commit `6634aff`) | `/handoff` writes a summary so a new session can pick up the work. |
| `raea` | [shinyobjectz/raea](https://github.com/shinyobjectz/raea/tree/main/skills/raea) (FSL-1.1-ALv2, commit `dc6f1bb`) | Video, motion graphics, games and 3D scenes written in React and TypeScript, rendered with the `raea` engine. |
| `video-decompiler` | [shinyobjectz/raea](https://github.com/shinyobjectz/raea/tree/main/skills/video-decompiler) (MIT, commit `dc6f1bb`) | Short product films (a launch, a demo, a brand film) made as raea code, from a brief or a film to follow. Needs `raea`. |
| `swipe-graph` | [shinyobjectz/raea](https://github.com/shinyobjectz/raea/tree/main/skills/swipe-graph) (FSL-1.1-ALv2, commit `dc6f1bb`) | Maps what a niche's TikTok, Reels, Shorts or Meta ad accounts post and which formats work. Uses raea's paid API. |
| `bevy` | [shinyobjectz/raea](https://github.com/shinyobjectz/raea/tree/main/skills/bevy) (MIT, commit `dc6f1bb`) | Bevy 0.20 game-engine work in Rust: ECS, rendering, shaders, physics and UI. By Chris Gliddon. |
| `blender` | [shinyobjectz/raea](https://github.com/shinyobjectz/raea/tree/main/skills/blender) (MIT, commit `dc6f1bb`) | Blender 5.2+ through Python: modelling, materials, rigging, animation and rendering. By EL4CTEO. |
| `threejs` | [shinyobjectz/raea](https://github.com/shinyobjectz/raea/tree/main/skills/threejs) (Apache-2.0, commit `dc6f1bb`) | Plain three.js scenes: setup, glTF loading, materials, lights and shadows, with fixes for common faults. |
| `acestep` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/acestep) (AGPL-3.0, commit `4daa056`) | Music with ACE-Step 1.5: background tracks, vocals, covers and stems. Runs on RunPod through OpenMontage's code. |
| `agents` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/agents) (MIT per its SKILL.md, commit `4daa056`) | Voice AI agents with ElevenLabs. Needs an ElevenLabs key. |
| `ai-video-gen` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/ai-video-gen) (AGPL-3.0, commit `4daa056`) | AI video clips from text or a picture, through HeyGen, fal.ai or Gemini. Needs one of their keys. |
| `avatar-video` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/avatar-video) (AGPL-3.0, commit `4daa056`) | HeyGen avatar videos with chosen avatars, voices, scripts and scenes. Needs a HeyGen key. |
| `azure-speech-to-text` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/azure-speech-to-text) (MIT per its SKILL.md, commit `4daa056`) | Transcription with Azure AI Speech. Needs an Azure Speech key. |
| `azure-text-to-speech` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/azure-text-to-speech) (MIT per its SKILL.md, commit `4daa056`) | Narration with Azure neural voices. Needs an Azure Speech key. |
| `beautiful-mermaid` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/beautiful-mermaid) (AGPL-3.0, commit `4daa056`) | Renders Mermaid diagrams as SVG and PNG. Installs its npm package on first use. |
| `bfl-api` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/bfl-api) (AGPL-3.0, commit `4daa056`) | Black Forest Labs' FLUX image API: endpoints, polling, rate limits and webhooks. Needs a BFL key. |
| `create-video` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/create-video) (AGPL-3.0, commit `4daa056`) | A video from a text prompt with HeyGen's Video Agent. Needs a HeyGen key. |
| `d3-viz` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/d3-viz) (AGPL-3.0, commit `4daa056`) | Custom interactive charts, networks and maps with d3.js. |
| `elevenlabs` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/elevenlabs) (AGPL-3.0, commit `4daa056`) | Voiceovers, sound effects and music with ElevenLabs. Needs an ElevenLabs key. |
| `faceswap` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/faceswap) (AGPL-3.0, commit `4daa056`) | Swaps a face into a video with HeyGen. Needs a HeyGen key, and the consent of the person whose face it is. |
| `ffmpeg` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/ffmpeg) (AGPL-3.0, commit `4daa056`) | Converting, resizing, compressing and extracting audio with FFmpeg. |
| `flux-best-practices` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/flux-best-practices) (AGPL-3.0, commit `4daa056`) | Prompting guide for the FLUX image models. |
| `framer-motion` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/framer-motion) (AGPL-3.0, commit `4daa056`) | Disney's 12 animation principles with Framer Motion in React. |
| `heygen` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/heygen) (AGPL-3.0, commit `4daa056`) | Older combined HeyGen skill, marked deprecated: use `create-video` or `avatar-video`. |
| `lottie-bodymovin` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/lottie-bodymovin) (AGPL-3.0, commit `4daa056`) | Disney's 12 animation principles with Lottie animations from After Effects. |
| `ltx2` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/ltx2) (AGPL-3.0, commit `4daa056`) | Video clips with LTX-2.3 from text or a picture. Runs on a rented Modal GPU. |
| `manim-composer` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/manim-composer) (AGPL-3.0, commit `4daa056`) | Plans a 3Blue1Brown-style explainer scene by scene before any Manim code. |
| `manimce-best-practices` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/manimce-best-practices) (MIT, commit `4daa056`) | Manim Community Edition: scenes, animations, LaTeX, 3D and the CLI. |
| `manimgl-best-practices` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/manimgl-best-practices) (CC BY-NC-SA 4.0, commit `4daa056`) | ManimGL, 3Blue1Brown's own version of Manim. Non-commercial use only. |
| `music` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/music) (MIT per its SKILL.md, commit `4daa056`) | Music with the ElevenLabs Music API. Needs an ElevenLabs key. |
| `playwright-recording` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/playwright-recording) (AGPL-3.0, commit `4daa056`) | Records browser sessions as video with Playwright, for demos and walkthroughs. |
| `remotion-best-practices` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/remotion-best-practices) (AGPL-3.0, commit `4daa056`) | Best practices for Remotion, video made in React. |
| `remotion` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/remotion) (AGPL-3.0, commit `4daa056`) | Remotion patterns from claude-code-video-toolkit: transitions, shared components and conventions. |
| `setup-api-key` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/setup-api-key) (MIT per its SKILL.md, commit `4daa056`) | Sets up and checks an ElevenLabs API key. |
| `sound-effects` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/sound-effects) (MIT per its SKILL.md, commit `4daa056`) | Sound effects from a description with ElevenLabs. Needs an ElevenLabs key. |
| `speech-to-text` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/speech-to-text) (MIT per its SKILL.md, commit `4daa056`) | Transcription with ElevenLabs Scribe. Needs an ElevenLabs key. |
| `tailwind-design-system` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/tailwind-design-system) (AGPL-3.0, commit `4daa056`) | Design systems with Tailwind CSS v4 and design tokens. |
| `text-to-speech` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/text-to-speech) (AGPL-3.0, commit `4daa056`) | Speech from text with HeyGen's voices. Needs a HeyGen key. |
| `threejs-animation` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-animation) (AGPL-3.0, commit `4daa056`) | three.js keyframe, skeletal and morph-target animation. |
| `threejs-fundamentals` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-fundamentals) (AGPL-3.0, commit `4daa056`) | three.js scene setup, cameras, renderer and transforms. |
| `threejs-geometry` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-geometry) (AGPL-3.0, commit `4daa056`) | three.js shapes, BufferGeometry and instancing. |
| `threejs-interaction` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-interaction) (AGPL-3.0, commit `4daa056`) | three.js raycasting, camera controls and mouse or touch input. |
| `threejs-lighting` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-lighting) (AGPL-3.0, commit `4daa056`) | three.js lights, shadows and environment lighting. |
| `threejs-loaders` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-loaders) (AGPL-3.0, commit `4daa056`) | Loading glTF models, textures and HDR environments in three.js. |
| `threejs-materials` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-materials) (AGPL-3.0, commit `4daa056`) | three.js PBR, basic, Phong and shader materials. |
| `threejs-postprocessing` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-postprocessing) (AGPL-3.0, commit `4daa056`) | three.js bloom, depth of field and other screen effects. |
| `threejs-shaders` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-shaders) (AGPL-3.0, commit `4daa056`) | GLSL shaders and ShaderMaterial in three.js. |
| `threejs-textures` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/threejs-textures) (AGPL-3.0, commit `4daa056`) | three.js textures, UV mapping and environment maps. |
| `vercel-react-best-practices` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/vercel-react-best-practices) (MIT per its SKILL.md, commit `4daa056`) | Vercel's React and Next.js performance rules. |
| `video-download` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/video-download) (AGPL-3.0, commit `4daa056`) | Downloads video, audio and subtitles from YouTube and other sites with yt-dlp. Mind each site's terms. |
| `video-edit` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/video-edit) (AGPL-3.0, commit `4daa056`) | Local video editing with FFmpeg: trim, join, resize, speed up and compress. |
| `video-translate` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/video-translate) (AGPL-3.0, commit `4daa056`) | Translates and dubs videos with HeyGen. Needs a HeyGen key. |
| `video-understand` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/video-understand) (AGPL-3.0, commit `4daa056`) | Works out what a video contains, locally: key frames with FFmpeg and speech with Whisper. |
| `video-toolkit` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/video_toolkit) (AGPL-3.0, commit `4daa056`) | Videos made with claude-code-video-toolkit: voiceovers, images, music and Remotion. Uses Modal or RunPod GPUs. |
| `visual-style` | [OpenMontageInc/OpenMontage](https://github.com/OpenMontageInc/OpenMontage/tree/main/.claude/skills/visual-style) (AGPL-3.0, commit `4daa056`) | Creates, extracts and applies portable `visual-style.md` design systems. |
| `caveman` | [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman/tree/main/skills/caveman) (Apache-2.0, older parts MIT; commit `c5fea1e`) | Terse replies that keep every technical fact: answer first, no filler, fewer output tokens. Starts with `/caveman` or "be brief", stops with "normal mode". |
| `ultracave` | [juliusbrussee/caveman](https://github.com/juliusbrussee/caveman/tree/main/skills/ultracave) (Apache-2.0, older parts MIT; commit `c5fea1e`) | `/ultracave`: caveman at maximum compression. Runs only when you type it. |
| `gsap-core` | [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-core) (MIT, commit `aed9cfd`) | Official GSAP skill: tweens, easing, stagger, and responsive or reduced-motion animation. |
| `gsap-timeline` | [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-timeline) (MIT, commit `aed9cfd`) | Official GSAP skill: timelines, sequencing and playback. |
| `gsap-plugins` | [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-plugins) (MIT, commit `aed9cfd`) | Official GSAP skill: plugins such as Flip, Draggable, SplitText, ScrollSmoother, the SVG plugins and CustomEase. |
| `gsap-performance` | [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-performance) (MIT, commit `aed9cfd`) | Official GSAP skill: smooth animation with transforms, batching and no layout thrashing. |
| `gsap-react` | [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-react) (MIT, commit `aed9cfd`) | Official GSAP skill: GSAP in React and Next.js with `useGSAP`, refs and cleanup. |
| `gsap-scrolltrigger` | [greensock/gsap-skills](https://github.com/greensock/gsap-skills/tree/main/skills/gsap-scrolltrigger) (MIT, commit `aed9cfd`) | Official GSAP skill: scroll-linked animation, pinning, scrub and parallax. |
| `socratic-tutor` | [janestreet/agent_skills](https://github.com/janestreet/agent_skills/tree/master/socratic-tutor) (MIT, commit `45a7e47`) | Teaches a topic to mastery when you ask to be taught or quizzed: a placement check, a skill map, spaced review and a final test. |
| `nbme-item-writing` | [ovij/nbme-item-writing](https://github.com/ovij/nbme-item-writing) (MIT, commit `2251b1b`) | Writes and reviews board-style multiple-choice questions against the NBME item-writing flaws. Its script flags flaws for a person to check. |
| `context-engineering` | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/tree/main/skills/context-engineering) (MIT, commit `6d9652e`) | Sets up the context an agent works from (rules files, specs, the right source files) and manages the context budget. |
| `video-prompting` | [square-zero-labs/video-prompting-skill](https://github.com/square-zero-labs/video-prompting-skill/tree/main/video-prompting) (Apache-2.0, commit `d70bcc8`) | Prompts for video models (MiniMax H3, Seedance 2, 2.5 and 2.6, Veo 3 and 3.1, LTX-2, Wan, Ovi), and character-sheet prompts that keep people consistent across shots. |
| `academic-pptx` | [Gabberflast/academic-pptx-skill](https://github.com/Gabberflast/academic-pptx-skill) (MIT, commit `9f2b703`) | Conference, seminar, thesis, grant and policy talks: a structured argument, action titles, one exhibit per slide, citations, and ending on the conclusions. Works with the `pptx` skill. |
| `theme-factory` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/theme-factory) (Apache-2.0, commit `c82f95b`) | Ten ready colour and font themes, or a new one, for slides, documents and web pages. |
| `internal-comms` | [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/internal-comms) (Apache-2.0, commit `c82f95b`) | Status reports, leadership updates, newsletters, FAQs and incident reports in set formats. |
| `youtube-research` | Written for this repo | Searches YouTube for videos that help with the task, checks them and reports the best with links. Search is free; paid transcript tools only after you say yes. |
| `skill-autopilot` | Written for this repo | Finds, vets and installs a skill when a task needs one: skills.sh search, its security audits, and a read of every file. Asks before anything risky or permanent. |
| `medical-learning-app` | Written for this repo | Builds medical learning apps: cited lessons, board-style questions, spaced-repetition cards, licensed illustrations, algorithm flowcharts and video lessons, behind a clinician review step. |
| `video-render-quality` | Written for this repo | Best-quality video renders: engine choice (including Seedance, Veo and MiniMax for photoreal footage), delivery export settings, loudness normalisation, and a script that checks the final file. |
| `capacity-building-kit` | Written for this repo | Training and capacity-building programmes: needs, objectives, agenda, session plans, methods, slides, facilitator guide, handbook, pre- and post-tests with a scoring script, certificates and the training report. |
| `presentations-and-reports` | Written for this repo | Decks, reports, concept notes, proposals, policy briefs, SOPs, situation reports and minutes: storyline first, headline titles, sourced charts, and a script that renders every page for checking. |
| `credit-saver` | Written for this repo | The same or better results for fewer Claude tokens and fewer paid credits: quote first, draft cheaply, free local tools first, reuse, a lean context. |
| `poe-review-reports` | Written for this repo | Formal government-style reports as Word and PDF from one Markdown file (letterhead, contents with page numbers, sourced tables with status colours, signature, annexes), and the workflow for reviews of WHO point-of-entry guidance, from individual reviews to the Head of Office's consolidated report. |
| `code-any-app` | Written for this repo | Builds or fixes any kind of app in any mainstream language (web, phone, desktop, back end, command line, data and ML, games, extensions, AI features): picks the stack, checks current versions and official docs, reuses open-source code within its licence, and proves the work builds, passes tests and runs. Includes a script that prints current versions from npm, PyPI, endoflife.date, Flutter and go.dev. |
| `cine-studio` | Written for this repo | Turns one photo into a cinematic camera shot on the CPU, free: 68 named moves (dolly, crash zoom, dolly zoom, crane, orbit, bullet time, FPV, rack focus, handheld), 26 colour looks and 34 effects, with real parallax from depth and cut-out layers, and reels with transitions and music. Also writes each move as camera wording for AI video models (Hailuo, Kling, LTX, Wan LoRAs, Veo, Seedance, Nova). Its open models (about 490 MB) download on first use. |

Skills in `.claude/skills/` load automatically in Claude Code sessions opened in this repository.
To use one in every project, copy its folder to `~/.claude/skills/`.
Each commit listed is the version that was reviewed. The setup script of the Claude Code cloud environment installs
each skill from the same commit, so to update one, review the upstream change, copy it here, and change the commit in both.

`agent-browser` is a pointer to the `agent-browser` CLI and needs it installed. To use a browser that is
already installed instead of the one `agent-browser install` downloads, set `AGENT_BROWSER_EXECUTABLE_PATH`.

`find-docs` works without an account, but its free monthly quota is shared and can run out. A free API key from
[context7.com/dashboard](https://context7.com/dashboard) lifts the limit.

`raea` and `video-decompiler` need the `raea` engine (`curl -fsSL https://raea.io/install | sh`). Without a GPU, as in
Claude Code cloud sessions, it renders on the CPU through Mesa's Vulkan driver (`apt-get install mesa-vulkan-drivers`).
`raea` and `swipe-graph` have no licence file of their own, so their folders carry the raea repo's LICENSE
(FSL-1.1-ALv2) and NOTICE; raea's plugin manifest lists its skills as Apache-2.0. `video-decompiler`'s fonts, pictures and sounds
keep their own licences (see its NOTICE): the piano and string samples are CC BY 3.0 and need credit wherever a film
made with them is published.

The OpenMontage skills carry OpenMontage's LICENSE (AGPL-3.0), except the two Manim skills, which have their own
LICENSE.txt. Eight declare MIT in their SKILL.md. `manimgl-best-practices` is CC BY-NC-SA 4.0: non-commercial use only.
Many need paid API keys, and seven (`ai-video-gen`, `avatar-video`, `create-video`, `faceswap`, `heygen`,
`text-to-speech`, `video-translate`) pre-approve the tools of an MCP server named `heygen`. OpenMontage's copies of
`vercel-composition-patterns` and `web-design-guidelines` aren't included: they duplicate Vercel's (see below).

`caveman` and `ultracave` carry caveman's LICENSE (Apache-2.0) and NOTICE, and its LICENSE-MIT, which covers parts
written before caveman 3.0.0. `gsap-scrolltrigger` has a typo in one example: `Max.max` should be `Math.max`.

The ten skills marked "Written for this repo" have no licence file. `youtube-research` searches with `yt-dlp`, run
through `uvx` when it isn't installed. `capacity-building-kit`'s `prepost.py` draws its chart with matplotlib, and
`presentations-and-reports`' `render_pages.sh` needs LibreOffice and Poppler's `pdftoppm`. `poe-review-reports` needs Node.js
with the `docx` package, LibreOffice and Poppler, and `python-pptx` to read decks. `code-any-app`'s `versions.py` needs only Python's standard library and network access. `cine-studio` needs Python with NumPy, OpenCV, ONNX Runtime and Pillow, and ffmpeg; its model files (Apache-2.0 and MIT) are downloaded with checksums to `~/.cache/cine-studio`, not stored here.
The setup script of the Claude Code cloud environment installs them from this repo's `main` branch, so a change pushed
here reaches every new cloud session. `bash plugin/build.sh` packs them as the `my-skills` plugin for claude.ai; an
uploaded plugin did not reach cloud sessions when tested, so the setup script is what they rely on.

Not copied here because their repos have no license file; get them from upstream:
`ast-grep` ([ast-grep/agent-skill](https://github.com/ast-grep/agent-skill), needs `npm i -g @ast-grep/cli`), and
`web-design-guidelines`, `vercel-composition-patterns` and `vercel-react-view-transitions`
([vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)).

`academic-pptx`'s SKILL.md says `license: Proprietary`, a line apparently copied from Anthropic's `pptx` skill; its
repo's LICENSE and README say MIT. The `pptx` skill of a claude.ai account expects `pptxgenjs`, `react`, `react-dom`,
`react-icons` and `sharp` installed globally with npm; the setup script installs them.

Also installed by the setup script but not copied here, because they have no licence: `doc-coauthoring`
([anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/doc-coauthoring), commit `c82f95b`; unlike the
other Anthropic skills here it has no LICENSE.txt), and `sd25-pe`, ByteDance's Seedance 2.5 prompt skill, downloaded
from [BytePlus's skill index](https://arkdocs-en.tos-ap-southeast-1.volces.com/skills/.well-known/agent-skills/index.json)
(version 0.1.1, checked by its checksum) without its step that updates itself from the internet.

`opensrc` ([vercel-labs/opensrc](https://github.com/vercel-labs/opensrc)) is left out: its CLI trusts only its own
built-in certificates, so it can't download through the HTTPS proxy in Claude Code cloud sessions.
