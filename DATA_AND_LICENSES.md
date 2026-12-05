# Data and licenses

## Our code

MIT, see LICENSE. Covers src/, scripts/, validate/, tests/, website/ and environment/.

## Code we run but do not ship

| Code | Source | Revision | License |
|---|---|---|---|
| TopoMap Python release | https://github.com/VIDA-NYU/TopoMap-pp | a7efc4455cf4129f5e592efbf3cb4b036214cf8e | BSD 3-Clause, Copyright (c) 2024, VIDA-NYU |
| mlpack, numpy, scipy, scikit-learn, pandas, pytest | PyPI, pinned in environment/uv.lock | see uv.lock | each package's own license |
| Vite, TypeScript | npm, pinned in website/package-lock.json | see lock file | MIT, Apache 2.0 |

## Data

Not shipped in this package. Each file is downloaded from the UCI Machine Learning Repository and checked by sha256 before use (FEASIBILITY.md).

| Data set | File | sha256 | License |
|---|---|---|---|
| Iris | iris.data | 6f608b71a7317216319b4d27b4d9bc84e6abd734eda7872b71a458569e2656c0 | CC BY 4.0 (UCI page) |
| Seeds | seeds_dataset.txt | 1f3f83c0d8485ae9148061389d19628607e3f5660e3d6f40ec9102fb398bb12f | CC BY 4.0 (UCI page) |
| Breast Cancer Wisconsin (original) | breast-cancer-wisconsin.data | 402c585309c399237740f635ef9919dc512cca12cbeb20de5e563a4593f22b64 | CC BY 4.0 (UCI page) |
| Multiple Features (mfeat-kar) | mfeat-kar | db832668544497d0c06a2c1d1bfa0e17ba672812b7cfa6ed19f0941e19e1d7fa | CC BY 4.0 (UCI page) |

The result files in results/ hold summary statistics computed from these data sets, not the rows themselves.

## Paper

arXiv 2009.01512v1, cited and summarized, not redistributed. The arXiv distribution license was not checked.
