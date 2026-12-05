# Selection


## Candidate 1: TopoMap++ (fails the gate for its quantitative result)

- Title: TopoMap++: A faster and more space efficient technique to compute projections with topological guarantees
- Venue and year: IEEE TVCG (IEEE VIS 2024), arXiv 2409.07257v1
- Authors: Vitoria Guardieiro, Felipe Inagaki de Oliveira, Harish Doraiswamy, Luis Gustavo Nonato, Claudio Silva. Silva is last (senior) author; the author footer in the arXiv source states Guardieiro, de Oliveira and Silva "are with New York University" with a contact email.
- Open access: https://arxiv.org/abs/2409.07257
- Code: https://github.com/VIDA-NYU/TopoMap-pp, commit a7efc4455cf4129f5e592efbf3cb4b036214cf8e, LICENSE read: BSD 3-Clause, "Copyright (c) 2024, VIDA-NYU". Also on PyPI as topomap 0.0.3.
- Data: Iris, Seeds, Mfeat (UCI), MNIST, BIGANN, plus LLM, Urban and StreetAware embeddings built by the authors.
- Gate:
  - Authorship: pass.
  - Access: pass (arXiv).
  - Artifact: partial. The quantitative results are AMST efficiency (wall-clock timing, avoided by the card) and AMST approximation quality (bottleneck distance and relative weight error). Both need diskannpy==0.7.0, which on PyPI has wheels only for manylinux x86_64 and win_amd64 (checked 2026-12-01), so on this Apple laptop it would need a compile from source. Fail for a pip setup.
  - Data: pass for the UCI and MNIST rows.
  - Compute fit and scale: not reached.
- Result: fails the feasibility gate. Not scored.

## Candidate 2: TopoMap (chosen)

- Title: TopoMap: A 0-dimensional Homology Preserving Projection of High-Dimensional Data
- Venue and year: IEEE TVCG (IEEE SciVis 2020), arXiv 2009.01512v1
- Authors: Harish Doraiswamy, Julien Tierny, Paulo J. S. Silva, Luis Gustavo Nonato, Claudio Silva. Claudio Silva is last (senior) author; page 1 footnote: "H. Doraiswamy and C. Silva are with New York University", with a contact email. Co-authors at CNRS and Sorbonne Université, University of Campinas, University of Sao Paulo.
- Open access: https://arxiv.org/abs/2009.01512
- Code:
  - Original C++ release: https://github.com/harishd10/TopoMap, LICENSE read: BSD 3-Clause, "Copyright (c) 2020, Harish Doraiswamy". Needs qmake, Boost and mlpack built from source; not used.
  - Python implementation of the same exact algorithm by the same group: https://github.com/VIDA-NYU/TopoMap-pp at commit a7efc4455cf4129f5e592efbf3cb4b036214cf8e (BSD 3-Clause), class topomap.TopoMap with approach="mlpack" (exact EMST through mlpack.emst). mlpack 4.8.0 has macOS arm64 wheels for CPython 3.9 to 3.14. topomap/utils.py imports diskannpy at module top even though the exact path never calls it, so the run needs an empty stand-in module for that import or an install with --no-deps; this is an environment workaround to record in FEASIBILITY.md.
- Data: the five UCI data sets of Table 1 (Iris 150 x 5, Seeds 210 x 8, Heart 261 x 11, Cancer 699 x 11, Mfeat 2000 x 64; counts as printed in the paper). UCI data sets are public; each data set's license is to be read on its UCI page and recorded in SOURCES.md when it is downloaded (not yet done).
- Claim to reproduce: the 0-dimensional persistence diagram of the Rips filtration of the 2D projection equals that of the input (Proposition 1 (a) to (c)); equivalently, the sorted EMST edge lengths of the projection equal those of the input and single-linkage clusters agree at every level. This is a correctness claim, checkable with numpy and scipy (scipy.sparse.csgraph.minimum_spanning_tree on the projected points).
- Gate:
  - Authorship: pass.
  - Access: pass (arXiv).
  - Artifact: pass (pip wheels for mlpack, numpy, scipy, scikit-learn; BSD 3-Clause code).
  - Data: pass (public UCI data).
  - Compute fit: pass. The paper's Fig. 6 reports TopoMap layout times from 0.3 s (Iris) to 12.4 s (Mfeat) on a Xeon E5-2630 v2; the check itself is one MST per data set. Expected well under 30 minutes on a CPU. Not a timing study.
  - Scale: the guarantee is exact, so the effect shows at any size; Mfeat (2000 points) is the largest planned set.
- Substance scores (quick estimate):
  - Scientific value: 22/30. The guarantee is the paper's core claim, and an exact test of it on the reference code is informative either way.
  - Centrality: 24/25. Proposition 1 is the paper's main contribution.
  - Headroom: 13/20. Room exists in testing float32 output precision (the Python code stores projections as np.float32) and ties in edge lengths, which the paper handles by "a simulated small perturbation".
  - Scale invariance: 14/15.
  - Application and fit: 8/10. Fits Silva's visualization and topology work; the Urban case-study data (NYC taxi plus weather) is not released with the paper, so it is not used.
  - Total: 81/100.

## Chosen paper

Chosen paper: TopoMap: A 0-dimensional Homology Preserving Projection of High-Dimensional Data (arXiv 2009.01512v1). It is the first of the two candidates that passed the gate: pip code under BSD 3-Clause, public UCI data, and a correctness check that should finish in minutes on a CPU.
