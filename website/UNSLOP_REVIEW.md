# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e (credited in THIRD_PARTY_NOTICES.md). Screenshots looked at as images, 3 of 3 allowed: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png, from the QA run that passed 39 of 39 checks before these fixes.

## Audit, one line per group

- Surfaces and color: one neutral paper and sheet, no gradients, glows, blobs or glass. The accent appears on the violated share of each bar, the primary buttons and the selected case rule. No sign found.
- Type: headings at weight 400, 600 only for h3; sentence-case labels, no wide tracking, no italics for emphasis; counts in one mono format with tabular figures. No sign found.
- Icons: none used; the wordmark mark is a flat two-colour bar drawn in CSS. No sign found.
- Spacing: rem steps on a 4px grid; one row height in the case list and the chart. No sign found.
- Copy: no greetings, exclamation marks or hype words; every count has its denominator. No sign found.
- Components: one chart, one series, one highlight colour; no badges or pills. No sign found.
- Landing and hero: asymmetric split, one primary action. Sign found: the hero figure held a single all-grey bar and left a large empty area beside the question, and the "Saved results loaded" status line sat above the question as stray chrome.
- Visuals: one visual (the death-time bar) carries the idea. No other sign found.
- Motion: one user-started walk-through, no pulse or hover scale; hover is a colour step. No sign found.

## Fixes made

- Hero figure: now shows two saved Mfeat float64 runs beside each other, the corrected union and the released union (the control), both 0 of 1999, so the first screen shows the tie the sealed test found instead of one lone bar.
- Status line: positioned out of the flow and faded once the data has loaded; it stays in the accessibility tree as the live status, and the layout does not shift (Lighthouse CLS 0 on mobile and desktop in the final run).

## After the fixes

QA was rerun after the fixes: 39 of 39 checks passed (qa/qa-report.json; earlier reports in qa/history). The rerun screenshots were not opened as images again because the 3-screenshot budget was used; the passing checks for overflow, squeezed text, axe and contrast are the evidence for the final render.

## Not verified

The phone 250% screenshot is 51637 px tall, so at the size it opens, it confirms only that nothing breaks sideways and no column is squeezed (both QA checks pass); individual lines were not read by eye.
