# validate

- validate_eval.py: independent check of results/eval (numpy only, imports no package module). Recomputes each input's PD0 with its own Prim MST, checks hashes, membership, order, receipts and count identities, and runs 6 corruption tests. Writes results/eval-validation.json. Needs the UCI files.
- compare_rerun.py: compares results/eval with results/rerun-1 field by field and writes results/rerun.json.

Run: `.venv/bin/python -B validate/validate_eval.py` and `.venv/bin/python -B validate/compare_rerun.py`.
