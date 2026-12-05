# Claims

Every sentence and number for the site or the email. Machine form with evidence pointers: claims.json.

| id | claim | label | evidence |
|---|---|---|---|
| C1 | With the corrected size update and float64 storage, 0 PD0 death times violated the 1e-5 tolerance on 3 of 3 data sets (Seeds, Cancer, Mfeat). | clean rerun | results/eval/*-sizefix64.json, results/rerun.json, results/eval-validation.json |
| C2 | The control, the released union with float64 storage, also had 0 violations and 0 hull truncations on 3 of 3 data sets, so the sealed test was inconclusive. | clean rerun | results/eval/*-float64.json, results/extension-primary.md |
| C3 | On Iris the released Python code had 5 of 149 PD0 death times off by more than 1e-5 relative (largest 1.30e-2), with 2 hull truncations. | actual local execution | results/dev-2/iris-released.json |
| C4 | With float64 storage and the released union, Iris still had 5 of 149 violations (largest 4.10e-2). | actual local execution | results/dev/iris-float64.json |
| C5 | Correcting the size update in UnionFind.union gave 0 of 149 violations on Iris in float32 (8.08e-7) and float64 (1.32e-15). | actual local execution | results/dev-2/iris-sizefix32.json, results/dev-2/iris-sizefix64.json |
| C6 | In float32 storage with 0 truncations, the shipped code violated PD0 on Seeds 164 of 209, Cancer 9 of 682 and Mfeat 1421 of 1999 death times. | clean rerun | results/eval/*-released.json |
| C7 | The corrected union in float32 still violated on Cancer (12 of 682) and Mfeat (1410 of 1999). | clean rerun | results/eval/*-sizefix32.json |
| C8 | The clean rerun matched: 12 of 12 runs, 192 fields compared, 0 differences. | clean rerun | results/rerun.json |
| C9 | The paper's C++ release was not run; this tests the Python release at commit a7efc44. | unrun | BASELINE_FIDELITY.md |

Framing: C3 to C7 describe the Python release at one commit, a different setup from the paper's C++ code. They are not a claim that Proposition 1 is wrong.
