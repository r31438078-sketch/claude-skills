---
name: capacity-building-kit
description: Designs and builds complete capacity-building and training programme packages for adult professionals - needs assessment, measurable objectives, agenda, session plans, slide decks, facilitator guide, participant handbook, case studies, job aids, pre/post tests, feedback forms, certificates, and the post-training report with pre/post analysis. Use when the user asks for a training, workshop, ToT, CME/CPD, orientation, sensitisation or capacity-building programme, module or curriculum, any of its materials, or a training report.
---

# Capacity-building kit

Build a training programme the way a good instructional designer would: start
from the performance gap, align every objective with an activity and an
assessment, let adults do most of the work, and measure what changed. Every
deliverable is a real file (PPTX, DOCX, XLSX, PDF) with one look and one set of
terms.

Templates are in `references/templates.md` next to this file. The pre/post
analysis script is in `scripts/`. Run Python helpers with `python3 -I`.

## 1. Brief: one round of questions

Ask once, and only for what you cannot infer (at most six):
1. Who attends: role or cadre, number, experience, languages.
2. What they must do better afterwards, and why now.
3. Format and time: in person, virtual or hybrid; days; hours per day.
4. Standards to follow: national or organisational guidelines, SOPs, curricula.
5. Deliverables (default: the full kit in step 4) and branding: logo, colours,
   organisation names.
6. Constraints: venue, equipment, internet, printing, budget.

If the user wants speed, choose sensible defaults, list them in a few lines,
and start.

## 2. Design backward

1. **Needs.** List the gaps between current and required performance. Separate
   what training can fix (knowledge, skills, confidence) from what it cannot
   (staffing, supplies, policy), and say so in the design note.
2. **Objectives.** For each gap write measurable objectives: who, does what,
   under what condition, to what standard. Use revised Bloom verbs at the
   right level: list, explain (knowledge); demonstrate, perform (skills);
   prioritise, decide, analyse (judgement). Never "understand" or "know".
3. **Assessment before activities.** Decide how each objective will be shown:
   MCQ, short case, skills checklist station, role play, or action plan.
4. **Activities last.** Run each session through the experiential cycle:
   experience, reflect, concept, apply.
5. **Alignment matrix.** Columns: objective, session, method, assessment,
   material. Every objective appears in every column. Cut content that serves
   no objective.

## 3. Programme rules

- Start from participants' own experience and real cases. Keep it
  problem-centred and usable at work next week, and say why each topic matters.
- Facilitator talk takes at most a third of any session. The rest is doing:
  case discussion, demonstration with return demonstration, drills, role play,
  group tasks, quizzes.
- Sessions of 45-90 minutes, a break at least every 90 minutes, demanding
  topics in the morning, something active after lunch, a recap to open each day.
- Pick methods from the menu in `references/templates.md`. Close every session
  with a check for understanding, and every day with an exit question ("what
  is still unclear?").
- End with a personal action plan per participant (what, by when) and a
  follow-up plan: check-in at 30-90 days, supportive supervision, refresher.
- Training of trainers: add teach-back practice with structured feedback and
  a facilitator observation checklist.

## 4. Build the kit

| Deliverable | How |
|---|---|
| Concept note, agenda | `docx` skill. Agenda table: time, session, method, resource person |
| Session plans | One page each; template in `references/templates.md` |
| Slide decks | `pptx` skill as a structured deck; theme from `theme-factory` or the organisation's colours; speaker notes carry the facilitator script. Slide rules: `presentations-and-reports` |
| Facilitator guide | `docx`: purpose, agenda, session plans, materials list, scripts, exercise answers, what to do when things go wrong |
| Participant handbook | `docx`: objectives, key content, cases and exercises with space to write, job aids, glossary, references |
| Job aids | One printable page each: checklists, flowcharts and algorithms (`beautiful-mermaid`), reference tables from cited sources only |
| Pre/post test | One blueprint (objectives x items); the post test reuses or parallels the pre test. MCQs follow `nbme-item-writing`: single best answer, scenario stem, no "all of the above". Answer key with rationale and source |
| Skills checklists | Observable steps; done / not done / needs practice; critical steps marked |
| Feedback form | Likert 1-5 items per session and overall, plus three open questions |
| Registration, attendance, scores | `xlsx` skill, with formulas and a summary sheet |
| Certificates | One design (`canvas-design` or a pptx template); merge names from the attendance list; one PDF each |
| Videos, e-learning | Explainers: `hyperframes` with `video-render-quality`. Interactive practice: `medical-learning-app`, `socratic-tutor` |
| Post-training report | Step 6 |

Gamma (decks) and Canva (templates) are faster alternatives, but they spend the
user's credits on those services: ask first.

## 5. Content accuracy

- Take clinical, legal and procedural content from current official guidelines
  or documents the user provides, and cite them in notes and handbooks. Use
  PubMed and official sites to check. Never invent doses, cut-offs, laws or
  figures.
- List anything you could not verify for the user to check before printing.
- Keep terms, abbreviations and names identical across all files.
- Write in plain language. Offer handouts in the participants' language, with
  key technical terms in both languages.

## 6. Evaluate and report

Measure four levels (Kirkpatrick):
1. **Reaction:** feedback form; mean per item and the main themes of comments.
2. **Learning:** pre/post test. With a CSV of `id,pre,post` (blank = absent):
   ```bash
   python3 -I scripts/prepost.py scores.csv --max 20 --out report-assets
   ```
   It prints and saves n, means, SDs, medians, mean gain with 95% CI, paired
   t-test, effect size, normalised gain and the share who improved, plus a
   chart (`prepost-chart.png`) and a markdown table for the report. Say "n is
   small" when n < 10, and report medians as well as means.
3. **Behaviour:** follow the action plans at 30-90 days with an observation
   checklist or supervision visit.
4. **Results:** name in the design the service indicators the training should
   move, and the baseline.

The report outline is in `references/templates.md`: executive summary first,
numbers with n and dates, recommendations with owners and dates, annexes
(agenda, attendance, tools; photos only with consent).

## 7. QA before delivery

- The alignment matrix is complete and session timings add up to the agenda.
- Every PPTX and DOCX has been rendered to images and each page looked at
  (`presentations-and-reports` has the render script): nothing overflows, no
  empty placeholders, one font and colour set.
- The answer key has been checked item by item; both tests match the blueprint.
- Files are numbered and named plainly (`01_Concept-note.docx`,
  `02_Agenda.docx`, ...), with a `README.md` index in the folder.

Deliver the folder path, the file list, and what the user must still supply or
verify (logos, names, signatures, unverified facts).
