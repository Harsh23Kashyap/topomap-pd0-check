# Findings

Paper: TopoMap, arXiv 2009.01512v1, Proposition 1: the 2D layout keeps the 0-dimensional persistence diagram (PD0) of the input. Code tested: the Python release at github.com/VIDA-NYU/TopoMap-pp commit a7efc44, approach="mlpack". The paper's own numbers came from its C++ release, which was not run here.

## Primary result (sealed protocol)

The sealed test was inconclusive. A violation is a PD0 death time off by more than 1e-5 of the largest input death time.

| Data set | deaths | sizefix64 violations | float64 control violations | hull truncations (sizefix64 / float64) |
|---|---|---|---|---|
| Seeds | 209 | 0 | 0 | 0 / 0 |
| Cancer | 682 | 0 | 0 | 0 / 0 |
| Mfeat | 1999 | 0 | 0 | 0 / 0 |

The corrected union (sizefix64) met its target of 0 violations on 3 of 3 data sets. The control (released union, float64 storage) also had 0 violations on 3 of 3, and the released union made 0 hull truncations on all 3. Under the analysis plan all 3 data sets are ties, so the hypothesis that the size update causes the PD0 violations is neither supported nor refuted on this cohort. The cohort did not trigger the defect.

Label: actual local execution, separately implemented local validation, clean rerun (12 of 12 runs matched, 192 fields compared, 0 differences).

## Development slice (Iris, before the seal)

- Released code, float32 storage: 5 of 149 death times violate (largest relative deviation 1.30e-2), with 2 hull truncations.
- Released union, float64 storage: 5 of 149 violate (4.10e-2), so this is not float32 rounding.
- Corrected size update in UnionFind.union (the released code adds parent[root2], an index, where size[root2] is expected): 0 of 149 in float32 (8.08e-7) and float64 (1.32e-15), 0 truncations.

On Iris the Python release reproduces the paper's guarantee only after this one-line change. This is a difference between the Python release and the method as described, not evidence against the proposition.

## What failed or stayed unexplained

- In float32 storage the shipped code violates PD0 on the cohort with 0 truncations: Seeds 164 of 209, Cancer 9 of 682, Mfeat 1421 of 1999. The corrected union in float32 still violates on Cancer (12 of 682) and Mfeat (1410 of 1999). On this cohort float32 storage, not the size update, goes with the violations. This was observed, not a sealed test.
- Seeds released (164 of 209, largest 5.61e-2) against sizefix32 (0 of 209) with no counted truncation is not explained.
- Heart was left out because its file was not identified.

## Limits

One commit of the Python release, raw features, 3 UCI data sets plus Iris for development. The C++ code, the optimization variant, TopoMap++, MNIST and the urban data were not tested. mlpack 4.6.2 was used instead of the 4.3.0.post2 in requirements.txt, and diskannpy was replaced by an empty module on a path that never calls it. Layout-side PD0 values were checked against receipts, not recomputed by the validator, because 2D layouts are not saved.

## Unrun

- A sealed test on data where the released union truncates hulls, for example Iris or a tie-heavy set. Proposed, no command written.
- The paper's C++ release (github.com/harishd10/TopoMap) on the same data. Proposed, no command written.
