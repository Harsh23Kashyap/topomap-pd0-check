# Feasibility

Checked 2026-12-01 on an Apple silicon Mac (macOS 26, arm64).

## Tools

- Python 3.12.13 (uv-managed), uv 0.11.31.
- numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pandas 2.2.3, mlpack 4.6.2, pytest 8.3.5. Lockfile: environment/uv.lock (sha256 cc8277152b412f9d2d5fb1157803ca44db35636d43eaca89d761dca575f88060).
- mlpack 4.8.0 was tried first: its macOS arm64 wheel installs but `import mlpack` fails with "ImportError: cannot import name 'approx_kfn' from 'mlpack.approx_kfn'". 4.6.2 imports and runs mlpack.emst. The repository pins 4.3.0.post2, which was not tried.

## Install commands used

```
cd environment
UV_PROJECT_ENVIRONMENT=../.venv uv lock --python 3.12
UV_PROJECT_ENVIRONMENT=../.venv uv sync --python 3.12
```

## Pinned inputs

| Input | Source | Revision | sha256 | License |
|---|---|---|---|---|
| TopoMap Python code | https://github.com/VIDA-NYU/TopoMap-pp | a7efc4455cf4129f5e592efbf3cb4b036214cf8e | git commit | BSD 3-Clause |
| iris.data | https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data | downloaded 2026-12-01 | 6f608b71a7317216319b4d27b4d9bc84e6abd734eda7872b71a458569e2656c0 | CC BY 4.0 (UCI page) |
| seeds_dataset.txt | https://archive.ics.uci.edu/ml/machine-learning-databases/00236/seeds_dataset.txt | downloaded 2026-12-01 | 1f3f83c0d8485ae9148061389d19628607e3f5660e3d6f40ec9102fb398bb12f | CC BY 4.0 (UCI page) |
| breast-cancer-wisconsin.data | https://archive.ics.uci.edu/ml/machine-learning-databases/breast-cancer-wisconsin/breast-cancer-wisconsin.data | downloaded 2026-12-01 | 402c585309c399237740f635ef9919dc512cca12cbeb20de5e563a4593f22b64 | CC BY 4.0 (UCI page) |
| mfeat-kar | https://archive.ics.uci.edu/ml/machine-learning-databases/mfeat/mfeat-kar | downloaded 2026-12-01 | db832668544497d0c06a2c1d1bfa0e17ba672812b7cfa6ed19f0941e19e1d7fa | CC BY 4.0 (UCI page) |

Files live in cache/datasets/uci-topomap and cache/TopoMap-pp (shared cache, not copied into the package). src/pd0check.py checks each data file's sha256 before use.

## Workarounds

- topomap/utils.py imports diskannpy at module top; diskannpy 0.7.0 has no macOS wheel. src/pd0check.py inserts an empty diskannpy module and loads topomap/TopoMap.py without the package __init__.py (which also imports TopoTree and HierarchicalTopoMap). The exact mlpack path calls neither.
- The Heart data set of Table 1 (261 x 11) was not identified among UCI files and is left out.

## Preflight

- tests/test_pd0check.py: 10 of 10 passed (pytest, 5.27 s).
- Iris development slice, 4 variants: each run took 4 to 6 s wall clock including imports (results/dev-2/progress.jsonl).
- Expected evaluation cost: 3 data sets x 4 variants; the largest input is 2000 points (about 2.0 million point pairs for the PD0 check). Not timed yet.
