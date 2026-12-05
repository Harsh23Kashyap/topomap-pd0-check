"""Development slice (Iris only), run before the seal for the baseline check and the discriminating-power check."""
from _common import run_slice, VARIANTS

if __name__ == "__main__":
    print(run_slice("results/dev-2", ["iris"], VARIANTS, require_seal=False))
