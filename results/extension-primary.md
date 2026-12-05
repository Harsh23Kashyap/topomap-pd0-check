# Evaluation result (sealed protocol, first run)

Run directory: results/eval (12 runs, 12 receipts, all exit 0). Command and times: results/extension-run.json.

## Primary endpoint

PD0 death times with relative deviation over 1e-5, per data set:

| Data set | n points | deaths | sizefix64 | float64 (control) | truncations sizefix64 / float64 |
|---|---|---|---|---|---|
| Seeds | 210 | 209 | 0 | 0 | 0 / 0 |
| Cancer | 683 | 682 | 0 | 0 | 0 / 0 |
| Mfeat | 2000 | 1999 | 0 | 0 | 0 / 0 |

Numerical target (0 for sizefix64 on 3 of 3 data sets): met.

## Decision per the analysis plan

All 3 of 3 data sets are ties: float64 and sizefix64 both have 0 violations. The plan says the overall result is inconclusive if all 3 tie. Result: inconclusive. The released union produced 0 hull truncations on all 3 cohort data sets (it produced 2 on the Iris development slice), so the cohort did not exercise the defect named in the hypothesis.

## Secondary measures

| Data set | variant | violations | largest relative deviation | pairs with cophenetic deviation over 1e-5 |
|---|---|---|---|---|
| Seeds | released | 164 of 209 | 5.61e-2 | 76 of 21945 |
| Seeds | sizefix32 | 0 of 209 | 3.14e-6 | 0 of 21945 |
| Seeds | float64 | 0 of 209 | 6.95e-15 | 0 of 21945 |
| Seeds | sizefix64 | 0 of 209 | 5.54e-15 | 0 of 21945 |
| Cancer | released | 9 of 682 | 2.21e-5 | 24321 of 232903 |
| Cancer | sizefix32 | 12 of 682 | 1.34e-5 | 7804 of 232903 |
| Cancer | float64 | 0 of 682 | 2.87e-14 | 0 of 232903 |
| Cancer | sizefix64 | 0 of 682 | 2.78e-14 | 0 of 232903 |
| Mfeat | released | 1421 of 1999 | 1.19e-3 | 1471287 of 1999000 |
| Mfeat | sizefix32 | 1410 of 1999 | 1.21e-3 | 1348974 of 1999000 |
| Mfeat | float64 | 0 of 1999 | 2.33e-13 | 0 of 1999000 |
| Mfeat | sizefix64 | 0 of 1999 | 2.24e-13 | 0 of 1999000 |

Observed, not a sealed test: with 0 truncations in every run, the violations in the shipped code appear only in the float32 variants, and on Cancer and Mfeat the corrected union in float32 still violates (12 of 682, 1410 of 1999). On this cohort, float32 storage of the layout, not the size update, is the variable that goes with the violations. The Seeds released run (164 of 209 at 5.61e-2) is larger than float32 rounding alone would suggest and differs from sizefix32 (0) without any counted truncation; this is not explained here and needs a look at the placement order with the released size values.

Largest absolute layout coordinate: Seeds 15.9 to 20.3, Cancer 230 to 262, Mfeat 1959 to 2133.

Not yet done: validation by a separate agent and the clean rerun (PROTOCOL.md, Rerun tolerance).
