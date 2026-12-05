"""Sealed evaluation cohort. Checks the seal and refuses to overwrite results/eval."""
from _common import run_slice, VARIANTS

COHORT = ["seeds", "cancer", "mfeat"]

if __name__ == "__main__":
    print(run_slice("results/eval", COHORT, VARIANTS, require_seal=True))
