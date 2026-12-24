# Release checklist

Report each line as passed, failed or not checked.

## Medical accuracy
- [ ] Every claim, question and algorithm node has a source, and no `[needs source]` remains.
- [ ] Each source resolves (PMID, DOI or URL) and was checked within the last year.
- [ ] Guidelines are the current versions for the learners' region, with differences flagged.
- [ ] Doses, thresholds and units match the source exactly. SI and conventional units are right.
- [ ] Every published item has a clinician review with name and date.
- [ ] Calculators pass tests built from the original paper's worked examples.
- [ ] Every algorithm path has been walked in tests and matches the published flowchart.

## Assessment quality
- [ ] The question bank passes `nbme-item-writing` review and `item_flaws.py` warnings were handled.
- [ ] Correct answers are spread across positions A-E.
- [ ] Every option has an explanation.
- [ ] Learning design checked against the feature checklist in `learning-science.md`; open items listed.

## Media and licences
- [ ] Every asset is in the media manifest with licence and credit text.
- [ ] Credits are visible in the app (a credits screen counts).
- [ ] No AI-generated image depicts anatomy, pathology or signs learners must recognise.
- [ ] Videos pass `video-render-quality`, with captions in sync.

## Accessibility and performance
- [ ] WCAG 2.2 AA: keyboard, screen reader, contrast, captions, alt text, reduced motion.
- [ ] Nothing flashes more than 3 times per second.
- [ ] Works offline for downloaded lessons. Progress survives a reload.
- [ ] Lighthouse mobile score of 90 or more on key screens.

## Privacy and labelling
- [ ] "For education, not for clinical decisions" is shown at first run and on calculators.
- [ ] No health data or real patient data is collected or shipped.
- [ ] Analytics are minimal and disclosed.
