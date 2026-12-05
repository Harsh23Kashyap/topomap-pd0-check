# Ideas

## Candidates

1. Size correction in UnionFind (chosen). Replace size[root] += parent[other] with size[root] += size[other]; predict that PD0 violations vanish and track a per-run count of truncated hulls as the mechanism signal.
2. Tie breaking by a simulated perturbation. Add Gaussian jitter of 1e-6 times each feature's standard deviation, as the paper's proof assumes. On Iris (console-only diagnostic, 3 seeds) the released code still had 2, 0 and 2 of 149 deaths off with jitter, so ties alone do not explain the violations; kept as a secondary note, not tested.
3. Float32 storage of projections. The released code stores the layout as float32. On Iris the corrected code reaches 8.08e-7 relative deviation in float32 and 1.32e-15 in float64, so precision is under the 1e-5 tolerance; kept as a secondary arm.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: TopoMap++ (arXiv 2409.07257, Guardieiro et al., IEEE TVCG 2024), which reuses this layout code and evaluates approximate MST quality, not PD0 of the exact layout.

## Chosen hypothesis

The released size update causes hull truncation during merges, and hull truncation causes the PD0 violations. Prediction per evaluation data set, comparing float64 released code with float64 corrected code (only the union step differs): the corrected code has 0 death times more than 1e-5 relative off and 0 truncations; the released code has violations only on data sets where it has at least one truncation. The outcomes in GAP.md (useful, tie, failure) are told apart by these two counts.
