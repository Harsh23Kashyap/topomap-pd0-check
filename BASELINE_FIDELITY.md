# Baseline fidelity

Written 2026-12-01 at 18:23 local time, before results/dev existed (the dev command had been queued behind the heavy-job lock and had not yet created its output directory).

## Reported

- Source: arXiv 2009.01512v1, Section 3.2, Proposition 1 (a) to (c): the 2D layout has the same 0-dimensional persistence diagram (PD0) of the Rips filtration as the input, with equal EMST edge lengths and identical components after each of the first i topology-changing edges.
- The paper argues this by construction and prints no numeric test of PD0 equality on the produced layouts. Table 1 lists the data (as printed: Iris 150 x 5, Seeds 210 x 8, Heart 261 x 11, Cancer 699 x 11, Mfeat 2000 x 64).
- The authors release code but no layouts, logs or checkpoints for these data sets, so there is no released output to replay. The baseline is the smallest run that shows the reported property on the development slice.

## Ours

- Code: the released Python implementation, github.com/VIDA-NYU/TopoMap-pp commit a7efc4455cf4129f5e592efbf3cb4b036214cf8e, class TopoMap with approach="mlpack". The paper's own numbers came from the C++ release (github.com/harishd10/TopoMap), not this code.
- mlpack 4.6.2 instead of the 4.3.0.post2 in the repository's requirements.txt (the 4.8.0 macOS arm64 wheel fails at import with "cannot import name 'approx_kfn'"; 4.3.0.post2 was not tried).
- diskannpy is replaced by an empty module, and TopoMap.py is loaded without the package __init__.py; the exact path never calls either.
- Development slice: Iris only, from the UCI file iris.data (150 rows, 4 numeric features plus a class label; the label is dropped, so the printed 5 columns probably count it), raw feature values, no scaling.
- PD0 is measured independently of mlpack: single-linkage merge heights from scipy on float64 pairwise distances, for the input and for the 2D layout.
- Two variants: "released" (projections stored as np.float32, as in the code) and "float64" (our subclass that only changes the projections array dtype).

## Tolerance

- Pass for the released variant: largest absolute difference between sorted input and sorted layout PD0 death times, divided by the largest input death time, at most 1e-5; and the same bound on the largest absolute cophenetic (single-linkage merge height) difference over all 11175 point pairs, divided by the same scale.
- 1e-5 is about 84 times the float32 machine epsilon (1.19e-7), so it allows float32 rounding of coordinates with headroom.
- Fail: any death time or cophenetic value off by more than 1e-5 of the scale.

## Verdict

Outside tolerance. The released code does not reproduce PD0 on Iris.

- results/dev (2 variants, 2026-12-01 18:24): released (float32) has 5 of 149 death times off by more than 1e-5 of the scale (largest relative deviation 1.30e-2) and 36 of 11175 pairs with a changed merge height; float64 storage has 5 of 149 (4.10e-2) and 9 of 11175. Each layout death that differs is smaller than the input's, so some components were placed closer than their EMST edge.
- mlpack's EMST edge lengths match the scipy input deaths to 2.2e-16, so the MST input is not the cause.
- Discrepancy decision: the deviation is not float32 rounding (float64 also fails). An authored diagnostic traced it to the UnionFind size update; results/dev-2 (4 variants, 18:26) shows the corrected union at 0 of 149 and 0 of 11175 in both float32 (8.08e-7) and float64 (1.32e-15), with 2 hull truncations in each released variant and 0 in each corrected one.
- The baseline therefore reproduces the paper's guarantee only after a one-line correction of the Python release. This becomes the tested hypothesis in PROTOCOL.md; the paper's C++ code was not run.
