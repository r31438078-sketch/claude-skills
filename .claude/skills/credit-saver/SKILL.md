---
name: credit-saver
description: Gets the same or better result for fewer Claude tokens and fewer paid credits (vidIQ, Firecrawl, Gamma, Canva, Adobe and other paid tools) - quote before spending, draft cheaply then finish once, prefer free local tools, reuse work, and keep the context lean. Use before any paid generation or search, on long or repetitive tasks, and when the user asks to save tokens, credits, usage or cost.
---

# Credit saver

Spend where it changes the result, nowhere else. Never lower the quality the
user asked for to save credits; say so when a saving would cost quality, and
let the user choose.

## 1. Before any paid call

- Get the price first. vidIQ generation and voiceover tools take
  `quoteOnly: true`; `vidiq_generation_models_list` lists prices;
  `vidiq_balance` shows what is left; Gamma has `check_gamma_credits`. Tell
  the user the total for the whole job, not one call, and wait for a yes,
  unless they have already approved that spend.
- Choose the cheapest model that meets the need, and say what the dearer one
  would add.
- Get the prompt right before paying: `sd25-pe` for Seedance 2.5,
  `video-prompting` for MiniMax H3, Seedance, Veo, LTX and Wan. A clear first
  prompt saves more than any discount.
- Lock the look with cheap steps first: a storyboard or a still image of the
  key frame, approved by the user, then animate it.

## 2. Draft cheap, finish once

- Video: preview at the shortest useful length and lowest resolution (for
  example one scene before the whole plan), approve, then render the final at
  full quality. Change one thing per retake, and only the scene that needs it.
- Voiceover: approve the script text before generating audio.
- Search and scraping (Firecrawl): free discovery first
  (`alexandria_library_search`, `firecrawl_find_tools`, searches with only the
  alexandria source); `lane: "instant"` for ordinary searches, the default
  "ultra" lane only when you need its extra results; scrape only the pages you
  will use; set `maxCredits` on agent jobs.
- Decks and designs (Gamma, Canva, Adobe): agree the outline and content in
  text first, then generate once.

## 3. Free and local first

These cost no service credits; use them when they reach the quality needed:
- Motion graphics, explainers, captions, slides to video: HyperFrames,
  Remotion, Manim, ffmpeg (rendered here).
- Documents and decks: the `pptx`, `docx`, `xlsx` and `pdf` skills.
- YouTube research: the `youtube-research` skill (yt-dlp) before paid
  transcript tools.
- Charts and diagrams: `dataviz`, `beautiful-mermaid`, `d3-viz`.

Photoreal, Seedance-like footage needs a paid model; do not pretend a local
renderer can match it.

## 4. Fewer Claude tokens

- Turn on `caveman` for routine back-and-forth when the user wants it short.
  Never use it for documents, reports or anything someone else will read.
- Read only what you need: search with `grep`, read line ranges, look at the
  head of large outputs, and do not re-read a file you already have.
- Keep big outputs out of the conversation: write them to a file and report a
  summary and the path.
- Ask every question you need in one message, not one at a time.
- Make independent tool calls together in one step.
- Do not start subagents unless the user asks: each starts from nothing and
  costs more.
- Tell the user about these Claude Code commands when they help: `/context`
  shows what fills the context; `/usage` shows usage; `/compact` summarises a
  long session at a milestone; `/clear` starts fresh between unrelated tasks;
  `/model` switches to a smaller model for simple, high-volume work.
- Every installed skill, plugin and connected connector adds text to each
  session. Suggest removing the ones the user never uses (connectors are
  turned off in claude.ai settings).

## 5. Reuse

- Save what will be needed again in the working folder: prompts that worked,
  brand themes, templates, character sheets, approved scripts, research notes.
- Reuse generated assets (images, clips, voice) instead of generating again;
  check the folder first.

## 6. Report

After paid work, give one line: credits spent, what they bought, and what is
left (for vidIQ, `vidiq_balance`).
