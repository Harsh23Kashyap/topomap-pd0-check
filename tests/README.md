# tests

test_pd0check.py: 10 pytest cases for src/pd0check.py and the runner (zero deviation on identical points, duplicate points, rigid motion, a shrunk layout detected, the float64 variant, the corrected and released size updates, an unknown variant rejected, the runner refusing an existing folder and checking the seal). Needs the pinned TopoMap-pp checkout.

Run: `.venv/bin/python -m pytest -q tests` (10 passed on 2026-12-01).
