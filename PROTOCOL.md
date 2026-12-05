# Protocol: does a one-line UnionFind size correction restore TopoMap's PD0 guarantee in the released Python code?

## Status at registration

UNRUN; locally frozen. Sealed 2026-12-01 with `python3 -m prt seal`. Before the seal only the Iris development slice was run (results/dev, results/dev-2, results/exposure-ledger.md).

## Question

Does the TopoMap layout produced by the released Python code (VIDA-NYU/TopoMap-pp commit a7efc44, approach="mlpack") have the same 0-dimensional persistence diagram as its input, as Proposition 1 of arXiv 2009.01512v1 states, and if not, is the UnionFind size update the cause?

## Hypothesis

The released union adds a point index to the component size, which makes compute_union_hull return a 2-point hull for components with more than 2 points (a hull truncation); later placements against the truncated hull put points closer than the EMST edge, which shortens PD0 death times. Correcting the size update removes truncations and with them every PD0 violation.

## Data

UCI files pinned by sha256 in FEASIBILITY.md: Seeds (210 x 7 numeric features), Cancer (Wisconsin original, 699 rows, the 16 rows with '?' dropped, 683 x 9 features after removing id and class), Mfeat (mfeat-kar, 2000 x 64). Raw feature values, no scaling. Iris is the development slice and is not in the evaluation cohort. Heart is left out (file not identified).

## Evaluation cohort

Fixed now: Seeds, Cancer, Mfeat, in that order, every point of each. The unit is the data set; the layout and the PD0 check are deterministic, so one run per data set and variant. Iris (development slice) was used before the seal and is reported separately.

## Methods

- Four variants of the same code, differing only as stated: released (float32 projections, released union), float64 (float64 projections, released union), sizefix32 (float32, corrected union), sizefix64 (float64, corrected union). The corrected union adds size[other] instead of parent[other] and computes the merged hull, from both components' hull points as the released code does, before the size changes; everything else is the released code.
- PD0 of the input and of the 2D layout: scipy single-linkage merge heights on float64 pairwise distances. Death-time deviation: absolute difference of the sorted death times, divided by the largest input death time. Component identity: the cophenetic (merge height) difference for every point pair, divided by the same scale.
- Mechanism check: count hull truncations per run (a merge whose new hull has 2 point ids while the merged points span 2 dimensions).
- Runner: scripts/run_eval.py checks the seal, refuses to overwrite results/eval, and runs each data set and variant through src/pd0check.py with a gzip receipt and a progress JSONL line.

## Control

float64 with the released union, against sizefix64. Both store the layout in float64 and use the same MST, edge order and placement code, so the union step is the only difference. released (float32) is reported as the code as shipped.

## Primary endpoint

Per data set, the number of PD0 death times whose relative deviation exceeds 1e-5, in sizefix64 and in float64. Numerical target: 0 for sizefix64 on all 3 of 3 data sets.

## Analysis plan

- Independent unit: the data set (3). No clustering, no sampling, no seeds: the computation is deterministic, so there is no sampling variance and no minimum detectable effect in the statistical sense. The discriminating-power check on the development slice: sizefix64 reaches 1.32e-15 relative deviation and sizefix32 8.08e-7, both below the 1e-5 threshold (by about 1e10 and 12 times), while the released union gives 1.30e-2 on Iris, so the threshold separates a defect from rounding at this scale.
- Discordant-pair floor: not applicable; the comparison is per data set, one count per variant.
- Decision per data set: supported if sizefix64 has 0 violations and 0 truncations, and float64 has violations only when it has at least one truncation. Tie (equivalence) if both float64 and sizefix64 have 0 violations: the defect did not change PD0 there. Refuted if sizefix64 has any violation.
- Overall: hypothesis supported if at least 1 of 3 data sets shows released-union violations and every data set is supported or tied; refuted if any data set is refuted; inconclusive if all 3 tie.

## Secondary measures

Largest relative death-time deviation, number of point pairs with cophenetic deviation over 1e-5, truncation count, largest absolute layout coordinate, and the float32 variants (released, sizefix32) to bound float32 rounding at larger n. Iris results from the development slice, reported apart.

## Costs

Iris runs took 4 to 6 s per variant including imports. Mfeat (2000 points) is the largest; the PD0 check handles about 2.0 million pairs. Expected total well under 30 minutes of CPU on this laptop; run through `prt heavy`.

## Rerun tolerance

A clean rerun must give identical violation and truncation counts and largest relative deviations equal within 1e-12 absolute (float64) or 1e-6 (float32).

## Failure handling

A crashed or timed-out run keeps its receipt and log; the fix goes in AMENDMENT-1.md and a new results directory. If mlpack 4.6.2 stops working, the substitute version is recorded as an amendment before any rerun. No result is overwritten.

## Validation scope

This tests the Python release at one commit on three UCI data sets with raw features. It does not test the paper's C++ code, the optimization variant, TopoMap++, MNIST or the urban data, and it says nothing about ties beyond what these data contain.

## Unrun

- Evaluation: `cd <workspace>/toolkit && python3 -m prt heavy -- ./.venv/bin/python ./scripts/run_eval.py`
- The C++ release (harishd10/TopoMap) and mlpack 4.3.0.post2 were not tried.
