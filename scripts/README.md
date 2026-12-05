# scripts

- run_dev.py: the Iris development slice (results/dev, results/dev-2), run before the seal.
- run_eval.py: the sealed evaluation (Seeds, Cancer, Mfeat x 4 variants) into results/eval; checks the seal and refuses to overwrite.
- rerun_clean.py: the clean rerun into results/rerun-1.
- _common.py: shared runner (receipts, progress lines).

Run each with `.venv/bin/python -B scripts/<name>.py` and PYTHONDONTWRITEBYTECODE=1.
