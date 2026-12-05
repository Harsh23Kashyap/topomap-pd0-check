"""Check an exported case report against the site's data.json and the result files it cites. Exit 0 only if every field matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "build"))
from cases import CASES, PKG, load_case  # noqa: E402


def main(path):
    rep = json.load(open(path))
    problems = []
    data_path = os.path.join(HERE, "..", "dist", "data.json")
    if not os.path.exists(data_path):
        data_path = os.path.join(HERE, "..", "public", "data.json")
    data = json.load(open(data_path))
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("site data.json does not match its own sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if rep.get(key) != data.get(key):
            problems.append(f"{key} {rep.get(key)!r} differs from data.json {data.get(key)!r}")
    if rep.get("kind") != "case-report":
        problems.append("kind is not case-report")
    truth = {c["id"]: c for c in (load_case(*spec) for spec in CASES)}
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    cited = set()
    for role in ("selected", "compare"):
        case = rep.get(role)
        if case is None and role == "compare":
            continue
        if not isinstance(case, dict) or case.get("id") not in truth:
            problems.append(f"{role}: unknown case")
            continue
        if case != truth[case["id"]]:
            problems.append(f"{role} {case['id']}: fields differ from {truth[case['id']]['source']}")
        cited.update(truth[case["id"]]["claim_ids"])
    ids = set(rep.get("claim_ids", []))
    if not ids or not ids <= claim_ids:
        problems.append(f"claim_ids {sorted(ids)} not all in claims.json")
    if ids != cited:
        problems.append(f"claim_ids {sorted(ids)} differ from the cases' claims {sorted(cited)}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", os.path.basename(path))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
