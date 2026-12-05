# UI spec: TopoMap PD0 check

Written before the markup. Every number on the page comes from claims.json (build/project_data.py refuses a case value that is not a claim display value).

## Audience and job

A reader who knows persistent homology or projection methods, for example a visualization researcher, opens the page to learn in one screen what TopoMap promises, what we tested on the Python release, and how the sealed test came out. The job of the page: let that reader pick any saved run, read its PD0 counts, put it beside another run and export a case report that a bundled checker ties back to the result files.

## Research object and visual direction

The object is a 0-dimensional persistence diagram: a list of death times, one per merge of the minimum spanning tree. The guarantee is that the layout has the same list. Our measurement per run is a count: how many of the run's death times are off by more than 1e-5 relative. So the visual direction is a ruled tally of death times, like a lab notebook strip, quiet paper and ink, one dark mulberry accent reserved for the death times that broke the guarantee.

- Character: exact, patient, slightly bookish.
- World: a printed proof with a margin ruler; persistence barcodes.
- Moment: the death-time bar for the selected run, and the one chart.
- Signature: the death-time bar. One ruled horizontal bar per run whose length stands for the run's death count; the violated share is filled in the accent, the kept share in warm grey. The bar shows a count, not the positions of the violated deaths (the runs did not save which deaths were off), and the caption says so.

## Type pairing

- Headings and text: Charter, then Iowan Old Style, Georgia, serif. Weights 400 and 600 only, headings sized for hierarchy, not weight.
- Labels and small controls: Futura, then Avenir Next, Trebuchet MS, sans-serif, sentence case, normal tracking.
- Counts, case ids, tolerances: SF Mono, then Menlo, ui-monospace, with tabular figures.
- All sizes in rem so 200% and 250% text scale the whole page. Body 1.0625rem with line height 1.6, measure capped at 68ch.

## Palette with contrast

Declared in palette.json and checked by `python3 -m prt contrast` (all 20 pairs pass). Light: paper #f6f5f1, sheet #ffffff, ink #26221f (14.46 on paper), muted #5c5650 (6.63), accent #592845 (10.61 on paper, 11.58 on sheet), kept segment #8c847c (3.68 on sheet, ui). Dark: paper #1c1a1b, sheet #262324, ink #ece6e1 (13.99), muted #b2aaa4 (7.57), accent #e3a9c8 (8.88), kept segment #7d756f (3.45, ui). Hairlines are the ink at low opacity and carry no meaning. The accent was claimed in the design registry (CIEDE2000 distance at least 15 from the entries it is compared with).

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64 (as rem: 0.25 to 4). Space inside a group is smaller than between groups: 8 to 12 inside a sheet, 48 between sections. Sheets pad 24, the page edge 24 on phones and 32 above 48rem.

## Layout archetype

Barcode bench. First screen is a split: the question, the paper's claim, our sealed result with its denominator and the control result on the left; two saved Mfeat float64 runs (corrected union and the released-union control) drawn as death-time bars on the right, with one action, "Open the case bench". Below, the paper half beside our half, each under a heading that names its own setting. Then the case bench (case list, evidence sheet, compare picker, variant walk-through, export), then the one measured chart (the 12 sealed runs), then closed disclosures for methods and limits, reproduction, and sources and licenses. Columns stack below 56rem; label/value facts use `.pair-list` so they stack at 250% text.

## Control states

- Case list: native radio buttons styled as rows; idle, hover (sheet tint), focus (2px accent ring offset 2px), checked (accent rule on the left and bold id).
- Compare picker: native select; focus ring as above; "No comparison" is the empty state.
- Buttons (Open the case bench, Step through variants, Pause, Export case report, Retry): 44px min height, accent fill for the one primary action per area, outline for the rest; disabled shown with muted text and no fill.
- Loading: status line with aria-busy. Error: plain sentence and a Retry button.

## Motion

One walk-through: "Step through variants" moves the selection through the 4 variants of the selected data set, 1.2 s per step, then stops. It is user-started, pausable, pauses when the tab is hidden, and under prefers-reduced-motion the play button is hidden and the 4 variants stay reachable as plain radio rows. No other animation; hover is a colour step only.

## Copy tone

Plain and specific, with denominators ("0 of 1999 death times"). Name the setting in every heading (data set, union, storage). The Iris result is told as a difference in setup between the Python release and the paper's C++ code, inside the study section, not on the first screen. No exclamation marks, no hype words, sentence case labels.

## References used and the decision each informed

1. TopoMap, arXiv 2009.01512, Proposition 1 (as summarised in FINDINGS.md): the unit drawn is the PD0 death time, so the signature is a tally of death times, not a scatter of the 2D layout (the runs did not save layouts).
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e): one accent used only for meaning, no gradients or glows, sentence-case labels, one chart with one highlight colour, one primary action per area.
3. The /ui skill's design-lead method and colour rule: avoid the cream-plus-terracotta and purple-gradient defaults; chose a cool warm-grey paper with a single dark mulberry accent.
4. The site starter's base.css: `.pair-list` and `.stack-grid` for facts and rows that must stack at 250% text, and 44px controls.
5. The private design registry: the accent #592845 was picked by a search for the colour farthest from the compared entries (16.7 at the time of the claim).
