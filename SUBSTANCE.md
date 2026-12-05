# Substance

## What an expert learns

The Python TopoMap release at commit a7efc44 breaks the PD0 guarantee on Iris (5 of 149 deaths) through a UnionFind size update that adds an index instead of a size, and on 3 larger UCI sets float32 storage of the layout, not that update, goes with the remaining violations.

## Strongest objection

The sealed cohort never triggered the defect (0 hull truncations on 3 of 3 data sets), so the causal claim rests on one development data set, Iris, examined before the seal. The float32 observation was not a sealed test, and the Seeds gap between released (164 of 209) and sizefix32 (0 of 209) without a counted truncation is unexplained, which means the truncation counter may not capture everything the size update changes.

## Auditor verdict
Accept. 9 of 9 claims resolve to their evidence and match the site text; the result is inconclusive on the sealed cohort and the site and email say so, with the control beside it. The Iris fix rests on one development data set examined before the seal, which FINDINGS.md and the site state as a limit.
