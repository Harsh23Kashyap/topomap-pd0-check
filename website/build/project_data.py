"""Write public/data.json from validated results only. Fails if a validation did not pass, its input hash changed,
or a displayed number is not among the claims' display values."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cases import CASES, PKG, load_case  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
SHOWN = ("deaths", "violations", "truncations", "max_rel_dev")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    rerun = json.load(open(os.path.join(PKG, "results", "rerun.json")))
    assert rerun.get("matched") is True, "clean rerun did not match"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    backed = {v for c in claims for v in c["display_values"]}
    cases = [load_case(*c) for c in CASES]
    for case in cases:
        for key in SHOWN:
            assert case[key] is None or case[key] in backed, f"{case['id']} {key}={case[key]} is not a claim display value"
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "cases": cases, "tolerance": "1e-5", "topomap_commit": "a7efc4455cf4129f5e592efbf3cb4b036214cf8e"}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "cases")


if __name__ == "__main__":
    main()
