# Gap

## Demonstrated

- arXiv 2009.01512v1, Proposition 1: a 2D layout exists whose 0-dimensional persistence diagram (PD0) of the Rips filtration equals the input's, with equal EMST edge lengths and identical components after each of the n - 1 topology-changing edges. TopoMap builds it by placing components so their minimum distance equals each EMST edge length, in Kruskal order.
- The proof is by construction and assumes distinct edge lengths ("a simulated small perturbation" handles ties). The paper shows layouts of Iris, Seeds, Heart, Cancer, Mfeat, MNIST and an urban data set (Table 1) but prints no numeric check that a produced layout's PD0 equals the input's.

## Reproducible here

- The released Python code (VIDA-NYU/TopoMap-pp commit a7efc44, approach="mlpack") runs on this laptop with mlpack 4.6.2 wheels. PD0 of input and layout can be computed independently with scipy single linkage in about a second for 2000 points.
- UCI files for Iris, Seeds, Cancer (original Wisconsin) and Mfeat (mfeat-kar, 2000 x 64) are downloaded with sha256 recorded. Heart (261 x 11 in Table 1) matches no UCI heart file we know of (Statlog has 270 rows, Cleveland 303), so it is not reproduced.

## Weakness

- In the released Python code, UnionFind.union adds self.parent[root2] (a point index) to the size instead of self.size[root2]. compute_union_hull treats a merge as two singletons when the two sizes sum to 2, so a large component whose stored size is wrong can get a hull of only 2 points. Later merges then place components against an incomplete hull, and points outside it can end up closer than the EMST edge length.
- On the Iris development slice (150 points, 149 death times), the released code gives 5 of 149 death times more than 1e-5 (relative) off, largest relative deviation 1.30e-2, and 36 of 11175 point pairs with a changed single-linkage merge height. A one-line size correction gives 0 of 149 and 0 of 11175.
- This is a defect of the Python release, not of the paper's C++ code, which was not run.

## Prior work

- The paper itself assumes ties away and does not test the produced layout numerically. TopoMap++ (arXiv 2409.07257), by the same group, reports bottleneck distance for its approximate MST but uses the same layout code; its quantitative results, as read for the selection gate, are AMST timing and AMST approximation quality, not PD0 of the exact layout output. No search beyond these two papers was done (quick depth).

## Outcomes

- Useful: the size correction brings every evaluation data set to 0 death times off by more than 1e-5 while the released code fails on at least one, and the hull-truncation count is 0 exactly where PD0 holds. That locates the defect and gives a fix.
- Tie: both versions pass on all three evaluation sets; the defect is then real but did not change PD0 on this cohort.
- Failure of the hypothesis: the corrected code still fails on a data set, which points to another cause (ties, degenerate hulls or float precision).
