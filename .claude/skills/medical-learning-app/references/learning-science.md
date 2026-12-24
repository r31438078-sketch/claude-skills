# Learning science for medical learning apps

What to build, and why, ranked by strength of evidence. Use this file:
- with section 3 of SKILL.md when designing lessons, questions, cards and cases;
- when auditing an existing app against the feature checklist at the end.

Evidence labels:
- **Strong** or **moderate** means the IES practice guide's own rating (Pashler et al. 2007).
- **High**, **moderate** or **low utility** means Dunlosky et al. (2013).

The sources are listed at the end.

## 1. Retrieval and spacing: build these first

- **Practice testing with feedback.** IES: strong. Dunlosky: high utility. Medical education: Larsen et al. 2008.
  - End every chunk with retrieval questions.
  - In the question bank, explain every option, the right one and the wrong ones.
  - Recall beats recognition. For key facts, let the learner type the answer before the options appear.
  - Feedback is essential: show it straight away, with the reason.
- **Spacing.** IES: moderate. Dunlosky: high utility, from 254 studies with more than 14,000 participants.
  - Review at least twice, weeks to months apart.
  - In 148 medical students, spaced modules with formative tests gave an effect size of 1.33 at 24 weeks and 0.48 at 72 weeks (Chugh & Tripathi 2020).
  - In 11 residents, a spaced-repetition question-bank app gave +2.92 percentage points on the in-service exam, more with more use (Kuperstock et al. 2019; small, observational).
- **What to build:**
  - FSRS scheduling for cards (`ts-fsrs` in JavaScript, `fsrs` in Python);
  - spaced re-tests of questions that were missed or answered with low confidence. Use expanding gaps such as 1 day, 1 week and 1 month, or schedule question items with FSRS too;
  - cumulative mixed tests that draw on everything studied so far.

## 2. Moderate evidence: build these next

- **Interleaving.** Dunlosky: moderate utility.
  - Mix problem types in one session, after each type has first been learned on its own.
  - It teaches learners to tell look-alikes apart. One study found 43% higher accuracy.
  - Learners with less prior knowledge gain the most.
  - Build a "mixed review" mode across all chapters already studied.
- **Worked examples, then fading, then solo problems.** IES recommendation 2: moderate.
  - Alternate worked cases with cases to solve, and remove worked steps over time.
  - Worked cases with a planted error to find build diagnostic knowledge.
  - Let learners choose how much feedback detail to open. In Heitzmann et al. (2015) this helped, while extra self-explanation prompts did not.
- **"Why" questions.** Asking deep questions has strong evidence (IES 7). Elaborative interrogation and self-explanation are moderate utility.
  - Prompt "why is this true?" and "which mechanism explains this finding?".
- **Pictures with words, abstract with concrete.** IES 3 and 4: moderate.
  - Pair each principle with a concrete patient example, and each example with the principle it shows.

## 3. Clinical reasoning, by learner stage

Source: Schmidt & Mamede (2015). Their review found:
- Cases revealed step by step (serial cue) are the most common format but lack evidence.
- Whole-case, knowledge-focused practice has some evidence.
- Teaching general "thinking steps" alone was largely ineffective.

Match the case format to the learner's stage:

| Stage | Case format | What the learner does |
|---|---|---|
| Novice | Explain the findings | Links each finding to its mechanism |
| Intermediate | Compare and contrast (deliberate reflection) | For two to four candidate diagnoses, marks which findings fit or argue against each one, then sees the expert's table |
| Advanced | Serial cue | Information is revealed step by step; the learner chooses the next question, examination or test |

Notes for the compare-and-contrast format:
- Cueing the learner towards the relevant diseases beats unguided reflection. In Mamede et al. (2019), 80 students scored 0.58 with cued reflection against 0.41 with free reflection, two weeks later.
- An expert's worked reflection works about as well as cued reflection (Mamede 2019; Fernandes 2021).
- Choose adjacent diseases: ones that present alike, or one disease in its atypical form.
- Do not expect transfer to diseases that were not practised. Cover each important differential explicitly.

## 4. Help learners judge what they know

Both IES 6a and 6b rest on low evidence, but they are cheap to build.
- Add a sure, unsure or guessed tap on every answer.
- Show calibration: confidence plotted against accuracy.
- Ask for judgements of learning after a delay, not straight after study.
- Count correct-but-guessed answers as not yet learned when scheduling re-tests.

## 5. Multimedia: Mayer's principles

Typical effect sizes (d). They are largest for learners new to the topic.

| Principle | Rule | d |
|---|---|---|
| Multimedia | Words plus a relevant picture, not words alone | 1.67 |
| Temporal contiguity | Narrate a picture while it is shown | 1.30 |
| Redundancy | Don't also print the full narration on screen | 0.87 |
| Spatial contiguity | Labels on the picture, not in a legend | 0.79 |
| Personalisation | Conversational style | 0.79 |
| Voice | Natural human voice | 0.74 |
| Modality | Spoken words with pictures, not printed text | 0.72 |
| Coherence | No decoration, background music or side stories | 0.70 |
| Segmenting | Short parts the learner advances | 0.70 |
| Signalling | Arrows, headings and outlines show the structure | 0.46 |
| Pre-training | Teach key names and parts first | 0.46 |
| Embodiment | A presenter who gestures | 0.36 |

## 6. Questions written and checked like exam questions

Source: the NBME item-writing guide. The `nbme-item-writing` skill covers item flaws.

- **Vignette order:**
  1. age and sex;
  2. site of care;
  3. presenting complaint and its duration;
  4. history;
  5. examination;
  6. investigations;
  7. initial treatment and later findings.
- **One closed lead-in.** The item must be answerable with the options covered.
- **Tag every item:**
  - its task competency: mechanism, diagnosis, investigation, management or next step, prognosis, prevention, or ethics and communication;
  - its objective;
  - its difficulty.
- **Item analysis** once enough learners have answered:
  - P-value: the proportion who answer correctly. Items above 0.95 or below 0.30 tell little.
  - Point-biserial: the correlation between the item and the total score. Near zero means it measures something else. A negative value points to a flaw or a wrong key.
  - Option analysis: rewrite distractors that nobody chooses. Check any distractor that beats the key.
  - Compare the top and bottom 27% of learners.
  - Send flagged items to an editorial review queue.

## 7. Flashcards

- **Five properties of a good prompt** (Matuschak 2020): focused, precise, consistent, tractable, effortful.
- **Wozniak's rules (1999):**
  - understand first;
  - keep each card to the minimum of information;
  - use cloze deletions;
  - image occlusion works as well as cloze;
  - avoid sets and enumerations, or use overlapping clozes;
  - separate look-alikes;
  - give sources;
  - date-stamp facts that change;
  - prioritise.
- **Card features:**
  - a "flag this card" button during review, and a list of flagged cards to fix;
  - cloze and image-occlusion card types.
- **FSRS:**
  - The desired retention trades workload against knowledge (FSRS wiki, *The Optimal Retention*).
  - Allow one target per deck, for example higher for doses and red flags.
  - Store the review log in the optimiser's format, so that parameters can later be fitted to the learner's own history. `fsrs-browser` (BSD-3-Clause) runs the optimiser in the browser.

## 8. Digital delivery for health workers

Source: WHO 2020.
- Digital education is at least as effective as traditional education, but the evidence is of low certainty.
- For skills, mobile learning, virtual patients and VR look most promising.
- Blended formats suit hands-on skills.
- Offline access matters where connectivity is poor.
- Measure retention with deferred tests, and use learning analytics to target reinforcement.
- CPD credit and low data use help working clinicians keep going.

## 9. Measure and improve

Source: learning engineering (Goodell & Kolodner 2023).
- Define what learners must decide and do, by cognitive task analysis of expert clinicians.
- Instrument the app: record attempts, time, confidence and review logs.
- Re-test at 1 and 3 months.
- Compare each new feature with the old version before keeping it.

## 10. Do not build

These techniques are rated low utility (Dunlosky):
- highlighting tools;
- summary writing;
- re-reading modes;
- keyword mnemonics;
- imagery-for-text exercises.

Turn reading time into question time instead.

## Feature checklist for auditing an app

Each item is labelled **Core**, **Next** or **Later**.

- [ ] Questions with an explanation for every option. **Core**
- [ ] Typed-recall mode for key facts. **Next**
- [ ] FSRS cards with a review log in the optimiser's format. **Core**
- [ ] Missed and low-confidence questions re-tested on a spaced schedule. **Core**
- [ ] A mixed or cumulative review mode. **Core**
- [ ] A confidence rating on every answer, with a calibration view. **Core**
- [ ] Worked, faded and solo case sequence; worked cases with planted errors. **Next**
- [ ] Compare-and-contrast (cued deliberate reflection) cases built from differential-diagnosis tables. **Next**
- [ ] Serial-cue cases for advanced learners; virtual-patient branching. **Later**
- [ ] Cloze and image-occlusion cards; a flag-this-card button. **Next**
- [ ] Retention target per deck; an on-device FSRS optimiser. **Next**
- [ ] Items tagged by task competency, objective and difficulty. **Next**
- [ ] Item analysis (p-value, point-biserial, options) feeding a review queue. **Later**
- [ ] Videos checked against Mayer's principles: segmented, narrated, labels on the picture. **Next**
- [ ] Offline-first build with sync. **Later**
- [ ] Analytics: retention curves, calibration, deferred re-tests. **Later**

## Sources

- Pashler H, et al. *Organizing Instruction and Study to Improve Student Learning*. IES practice guide, NCER 2007-2004. <https://files.eric.ed.gov/fulltext/ED498555.pdf>
- Dunlosky J, et al. Improving students' learning with effective learning techniques. Psychol Sci Public Interest 2013;14(1):4-58. <https://doi.org/10.1177/1529100612453266>
- Larsen DP, Butler AC, Roediger HL. Test-enhanced learning in medical education. Med Educ 2008;42(10):959-966. <https://doi.org/10.1111/j.1365-2923.2008.03124.x>
- Chugh PK, Tripathi C. Spaced education and student learning. Clin Teach 2020;17(6):655-660. <https://doi.org/10.1111/tct.13180>
- Kuperstock JE, et al. Mobile app technology is associated with improved otolaryngology resident in-service performance. Laryngoscope 2019;129(1):E15-E20. <https://doi.org/10.1002/lary.27299>
- Schmidt HG, Mamede S. How to improve the teaching of clinical reasoning. Med Educ 2015;49(10):961-973. <https://doi.org/10.1111/medu.12775>
- Mamede S, et al. Fostering novice students' diagnostic ability: the value of guiding deliberate reflection. Med Educ 2019;53(6):628-637. <https://doi.org/10.1111/medu.13829>
- Fernandes RA, et al. Adding guidance to deliberate reflection improves medical student's diagnostic accuracy. Med Educ 2021;55(10):1161-1171. <https://doi.org/10.1111/medu.14563>
- Heitzmann N, et al. Enhancing diagnostic competence with self-explanation prompts and adaptable feedback. Med Educ 2015;49(10):993-1003. <https://doi.org/10.1111/medu.12778>
- Mayer RE. Using multimedia for e-learning. J Comput Assist Learn 2017;33(5):403-423. <https://doi.org/10.1111/jcal.12197>
- Paniagua MA, Swygert KA (eds). *Constructing Written Test Questions for the Basic and Clinical Sciences*. NBME. Current edition: <https://www.nbme.org/educators/item-writing-guide>
- Matuschak A. How to write good prompts. 2020. <https://andymatuschak.org/prompts/>
- Wozniak P. Twenty rules of formulating knowledge. 1999. <https://www.supermemo.com/en/blog/twenty-rules-of-formulating-knowledge>
- Open Spaced Repetition. The Optimal Retention. <https://github.com/open-spaced-repetition/fsrs4anki/wiki/The-Optimal-Retention>
- WHO. *Digital education for building health workforce capacity*. 2020. <https://www.who.int/publications/i/item/9789240000476>
- Goodell J, Kolodner J (eds). *Learning Engineering Toolkit*. Routledge, 2023. <https://doi.org/10.4324/9781003276579>
