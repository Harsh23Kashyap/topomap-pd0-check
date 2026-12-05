import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

PY = os.path.join(PKG, ".venv", "bin", "python")


def run_slice(out_dir, datasets, variants, require_seal):
    if require_seal:
        problems = integrity.check_seal(PKG)
        if problems:
            raise SystemExit(f"seal check failed: {problems}")
    out_dir = os.path.join(PKG, out_dir)
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    for ds in datasets:
        for v in variants:
            out = os.path.join(out_dir, f"{ds}-{v}.json")
            cmd = [PY, os.path.join(PKG, "src", "pd0check.py"), "--dataset", ds, "--variant", v, "--out", out]
            rec = integrity.run_with_receipt(cmd, os.path.join(out_dir, f"{ds}-{v}.receipt.json.gz"), cwd=PKG, timeout=1800)
            integrity.append_progress(progress, {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "dataset": ds, "variant": v,
                                                 "returncode": rec["returncode"], "seconds": rec["seconds"]})
    return out_dir

VARIANTS = ["released", "float64", "sizefix32", "sizefix64"]
