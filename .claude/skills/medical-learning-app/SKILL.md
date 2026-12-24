---
name: medical-learning-app
description: Builds meticulous medical learning apps and content - evidence-cited lessons, board-style questions, spaced-repetition flashcards, clinical cases, accurate illustrations and diagrams, clinical algorithm flowcharts, calculators and video lessons - behind a medical-accuracy review gate. Use for any medical, nursing, dental or health-science education app, course, question bank, lecture or teaching visual, even when the user names only one piece of it.
---

# Medical learning app

Accuracy beats volume. Every clinical statement traces to a source, and a
qualified clinician signs it off before learners see it. Build the content
pipeline first, then the app around it.

The content model, the release checklist and `learning-science.md` (what to
build, ranked by evidence, with a feature checklist for auditing an app) are in
`references/` next to this file.

## 1. Safety rules (always)

- Cite every clinical claim: a guideline with its year and version, a textbook
  edition, or a PubMed ID or DOI. A claim with no source gets `[needs source]`
  and does not ship. Never invent a reference: check that each one resolves.
- Copy doses, thresholds, interactions and algorithm steps exactly from the
  source. Record the guideline's version and region, and flag where national
  guidelines differ.
- Each content item moves draft -> clinician-reviewed (name, date) ->
  published. Only reviewed items ship. Re-review when a guideline changes.
- Label the app "for education, not for clinical decisions". Calculators show
  their formula, source and limits.
- Vignettes are fictional. Never use real patient data; de-identify any case
  material.
- Never use AI-generated images for anatomy, pathology or clinical signs that
  learners must recognise: generators invent anatomy. Decorative use only, labelled.

## 2. Research the content

Use connected tools: PubMed (search, full text), Consensus, Clinical Trials,
ChEMBL (drug mechanisms), ICD-10 codes, and web fetch for guideline pages. Rank
evidence: current guidelines, then systematic reviews, then trials, then
reviews and textbooks. Note publication years and any retraction notices. Keep
a source list per topic. Expert lectures found with `youtube-research` are
pointers to sources, not sources.

## 3. Design the learning

- Start from learning objectives at stated Bloom levels (recall, apply,
  analyse), mapped to the learner's exam blueprint or curriculum.
- Per topic: short chunks, one idea per screen; a diagram beside the text; a
  worked case, then a partly worked case, then an independent case; retrieval
  questions after each chunk; interleave topics in review.
- Questions: single-best-answer vignettes following `nbme-item-writing`, with
  an explanation for every option. Tag each by objective, system, discipline
  and difficulty. Run that skill's `scripts/item_flaws.py` over the bank.
- Flashcards: one fact per card, cloze for lists, image occlusion for anatomy.
  Schedule reviews with FSRS (npm `ts-fsrs`, MIT licence).
- Tutor mode: use the `socratic-tutor` pattern (diagnostic, skill map 0-5,
  spaced review, strict mastery checks) for an in-app tutor or study sessions.
- Give immediate feedback that explains why, and track mastery per objective.
- Retrieval and spacing first: re-test missed and low-confidence questions on a
  spaced schedule, add a mixed review across studied topics, and let learners
  type key answers before seeing options. Add a sure/unsure/guessed rating to
  every answer and show calibration.
- Cases by learner stage: explain-the-findings for novices, compare-and-contrast
  of look-alike diagnoses (cued deliberate reflection) for intermediates,
  step-by-step cases for advanced learners. Details, evidence and sources:
  `references/learning-science.md`.
- Skip highlighting, summary and re-reading features: low utility.

## 4. Illustrations

In order of preference:
1. Licensed medical art:
   - BioRender connector: icons and drafted figures. Check that the user's
     BioRender plan licenses use in an app before publishing.
   - Servier Medical Art: CC BY 4.0. Credit "Image provided by Servier Medical
     Art (https://smart.servier.com/), licensed under CC BY 4.0" on a visible
     credits screen. It may not be redistributed as an image library.
   - NIH BioArt Source: the licence differs per image. Check each one.
2. Hand-built SVG for mechanisms and pathways. Use one style (stroke widths,
   palette, type), labels with leader lines, `<title>`, `<desc>` and alt text.
   Pair colour with shape or pattern for colour-blind learners. Animate with
   GSAP: DrawSVG for flow along vessels or nerves, MotionPath for moving
   particles, MorphSVG for state changes.
3. Photos, radiology and histology only under an explicit licence (Wikimedia
   Commons per file, open-access CC BY articles), with consent where needed.

Record every asset in a media manifest: source, licence, credit text and changes.

## 5. Diagrams, algorithms and calculators

- Clinical algorithms: write them as data first (see
  `references/content-model.md`), with the source and version on each node.
  Render a static flowchart with Mermaid (`beautiful-mermaid`) and an
  interactive step-through in the app (React Flow `@xyflow/react`, MIT, or a
  simple stepper). Test every path against the published algorithm.
- Physiology graphs, such as pressure-volume loops or dissociation curves:
  plot from published equations or data with d3 (`d3-viz`, `dataviz`), or
  animate them with Manim. Cite the data.
- Calculators and scores: pure functions, tested against worked examples from
  the original paper. Show units (SI and conventional), formula,
  interpretation bands and source, and reject impossible inputs. For drug-dose
  or interaction logic, `skill-autopilot` can fetch
  `affaan-m/ecc` `healthcare-cdss-patterns`.

## 6. Video lessons

- Micro-lectures of 2-6 minutes, one objective each. Write and cite the
  script first, then storyboard.
- HyperFrames with GSAP for explainers, Manim for graphs and equations,
  Remotion for data-driven scenes, raea for 3D. Reuse the reviewed
  illustrations rather than stock or AI anatomy.
- Narration: text-to-speech skills. Quote the cost of paid voices first.
  Always caption.
- Export and check with `video-render-quality`.

## 7. Build the app

Default stack, adapted to what the user already has: Next.js (App Router),
TypeScript, Tailwind and shadcn/ui. Keep content as MDX or JSON in the repo,
validated by zod schemas built from `references/content-model.md`.
- Offline first (service worker and IndexedDB) for learners with poor
  connectivity. Keep progress local, with optional sync.
- Support the learners' languages.
- Meet WCAG 2.2 AA: keyboard use, screen-reader labels, captions, contrast,
  and reduced motion via `gsap.matchMedia()`.
- Performance: aim for a Lighthouse mobile score of 90 or more.
- For a mobile app, use Expo; `skill-autopilot` can fetch Expo's official skills.
- Helpful skills: `frontend-design`, `shadcn`, `web-design-guidelines`,
  `vercel-react-best-practices`, `gsap-react`.
- Do not collect health data. A learning app rarely needs it. Keep analytics minimal.

## 8. Before release

Work through `references/release-checklist.md`, then report what passed and
what is still open.
