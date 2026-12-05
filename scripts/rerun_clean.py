"""Clean rerun of the sealed cohort into results/rerun-1, using the same locked .venv. Run with python -B and PYTHONDONTWRITEBYTECODE=1."""
from _common import run_slice, VARIANTS
from run_eval import COHORT

if __name__ == "__main__":
    print(run_slice("results/rerun-1", COHORT, VARIANTS, require_seal=True))
