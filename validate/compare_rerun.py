"""Compare results/rerun-1 with results/eval by the PROTOCOL.md Rerun tolerance rule; writes results/rerun.json.
Exact: violation counts, cophenetic counts, truncation counts, shapes, dtype, commit. Tolerance on the largest
deviations: 1e-12 absolute for float64 variants, 1e-6 for float32 variants. Timings are excluded."""
import json
import os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COHORT = ["seeds", "cancer", "mfeat"]
VARIANTS = ["released", "float64", "sizefix32", "sizefix64"]
EXACT = ["n_points", "n_dims", "n_deaths", "n_pairs", "n_deaths_dev_over_1e-5_rel", "n_pairs_cophenetic_dev_over_1e-5_rel",
         "hull_truncations", "projection_dtype", "dataset", "variant", "topomap_commit"]
TOL = ["max_rel_death_dev", "max_abs_death_dev", "max_abs_cophenetic_dev", "max_death", "layout_max_abs_coord"]
EXCLUDED = ["layout_seconds", "progress.jsonl timestamps and seconds", "receipt seconds"]


def main():
    diffs, compared = [], []
    for ds in COHORT:
        for v in VARIANTS:
            a = json.load(open(os.path.join(PKG, "results", "eval", f"{ds}-{v}.json")))
            b = json.load(open(os.path.join(PKG, "results", "rerun-1", f"{ds}-{v}.json")))
            tol = 1e-12 if a["projection_dtype"] == "float64" else 1e-6
            for f in EXACT:
                compared.append(f"{ds}-{v}.{f}")
                if a[f] != b[f]:
                    diffs.append({"field": f"{ds}-{v}.{f}", "eval": a[f], "rerun": b[f], "rule": "exact"})
            for f in TOL:
                compared.append(f"{ds}-{v}.{f}")
                if abs(a[f] - b[f]) > tol:
                    diffs.append({"field": f"{ds}-{v}.{f}", "eval": a[f], "rerun": b[f], "rule": f"abs <= {tol}"})
    prog = [json.loads(l) for l in open(os.path.join(PKG, "results", "rerun-1", "progress.jsonl")) if l.strip()]
    if len(prog) != 12 or any(p["returncode"] != 0 for p in prog):
        diffs.append({"field": "rerun-1/progress.jsonl", "detail": f"{len(prog)} lines, return codes {[p['returncode'] for p in prog]}"})
    out = {
        "label": "clean rerun",
        "environment": "same locked .venv (environment/uv.lock, no new build); python -B, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty directory so no existing bytecode is read, PYTHONNOUSERSITE=1",
        "commands": ["cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/tmp/study059-nopyc PYTHONNOUSERSITE=1 ./.venv/bin/python -B ./scripts/rerun_clean.py",
                     ".venv/bin/python -B validate/compare_rerun.py"],
        "new_directory": "results/rerun-1",
        "runs": f"{len(prog)} of 12 (3 data sets x 4 variants, every method and the control)",
        "compared": compared,
        "excluded_fields": EXCLUDED,
        "tolerances": {"counts, shapes, labels": "exact", "float64 variants largest deviations": 1e-12, "float32 variants largest deviations": 1e-6},
        "matched": not diffs,
        "differences": diffs,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"matched": not diffs, "n_compared": len(compared), "n_differences": len(diffs)}))


if __name__ == "__main__":
    main()
