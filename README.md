# TopoMap PD0 check on the Python release

[Study website](https://harsh23kashyap.github.io/topomap-pd0-check/)

An independent study of TopoMap: A 0-dimensional Homology Preserving Projection of High-Dimensional Data (arXiv 2009.01512v1); not affiliated with or endorsed by its authors.

Built by Harsh Kashyap.

## Question

Proposition 1 of the paper says the 2D TopoMap layout has the same 0-dimensional persistence diagram (PD0) as its input. This study asks whether the Python release at github.com/VIDA-NYU/TopoMap-pp commit a7efc44 (approach="mlpack") keeps that guarantee, and whether the UnionFind size update in that release, which adds parent[root2] where size[root2] is expected, causes any violations.

## Finding

The sealed test was inconclusive. A violation is a PD0 death time off by more than 1e-5 of the largest input death time.

- Corrected size update, float64 storage (sizefix64): 0 violations on 3 of 3 data sets (Seeds, Cancer, Mfeat).
- Control, released union with float64 storage: also 0 violations and 0 hull truncations on 3 of 3, so the cohort did not trigger the defect.
- Development slice before the seal (Iris): the released code had 5 of 149 death times off (largest 1.30e-2) with 2 hull truncations; the released union in float64 still had 5 of 149; the corrected union had 0 of 149 in float32 and float64.
- Observed, not sealed: in float32 storage the shipped code violated PD0 on Seeds 164 of 209, Cancer 9 of 682 and Mfeat 1421 of 1999 death times.

These results describe the Python release at one commit, a different setup from the paper's C++ code. They are not a claim that Proposition 1 is wrong. Full numbers: FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced: the PD0 check of Proposition 1 on the Python release (BASELINE_FIDELITY.md).
- Extended and measured: a sealed four-variant test (PROTOCOL.md) of the size update and of float32 against float64 layout storage, with an independent validator and a clean rerun (12 of 12 runs matched, 192 fields compared, 0 differences).
- Built: a static site (website/) that has a case list, evidence sheet, compare picker, a 4-step variant walk-through and a case-report export with a checker.

## Install

Needs uv 0.11 or later, CPython 3.12 (uv fetches it) and git. See environment/README.md for the full steps: sync the locked environment, clone TopoMap-pp at the pinned commit and download the 4 UCI files listed in FEASIBILITY.md into a cache folder two levels above this one (or set TOPOMAP_DIR and UCI_DIR).

```
cd environment && UV_PROJECT_ENVIRONMENT=../.venv uv sync --python 3.12 --frozen && cd ..
```

## Run the tests, validators and rerun

```
.venv/bin/python -m pytest -q tests
.venv/bin/python -B validate/validate_eval.py
.venv/bin/python -B validate/compare_rerun.py
```

The evaluation itself is scripts/run_eval.py (refuses to overwrite results/eval) and the clean rerun is scripts/rerun_clean.py (writes results/rerun-1). Run them with `python -B` and PYTHONDONTWRITEBYTECODE=1.

## Build and preview the site

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

SITE_BASE sets the path the host serves the site under (default "./").

## Evidence labels

- actual local execution: run on this machine, outputs in results/.
- separately implemented local validation: validate/validate_eval.py recomputes input PD0 with its own code and checks every record.
- clean rerun: the sealed cohort run again into a new folder and compared field by field.
- unrun: proposed or not executed.

## Limits

One commit of the Python release, raw features, 3 UCI data sets plus Iris for development. The C++ code, the optimization variant, TopoMap++, MNIST and the urban data were not tested. Heart was left out because its file was not identified. mlpack 4.6.2 was used instead of 4.3.0.post2, and diskannpy was replaced by an empty module on a path that never calls it. Layout-side PD0 values were checked against receipts, not recomputed, because 2D layouts are not saved.

## Licenses and credits

Our code: MIT (LICENSE). TopoMap-pp: BSD 3-Clause, read from a separate checkout, not copied here. Data: UCI Machine Learning Repository, CC BY 4.0. Details in DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.
