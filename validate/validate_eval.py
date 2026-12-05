"""Independent validator for results/eval. Uses only the raw outputs, PROTOCOL.md and the PD0 definition
(births 0, deaths = sorted Euclidean minimum spanning tree edge lengths). Does not import any package module.

Writes results/eval-validation.json. Run with the package .venv python (numpy needed)."""
import copy
import gzip
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(PKG, "results", "eval")
DATA_DIR = os.path.join(PKG, "..", "..", "cache", "datasets", "uci-topomap")
COHORT = ["seeds", "cancer", "mfeat"]  # PROTOCOL.md, Evaluation cohort, in that order
VARIANTS = ["released", "float64", "sizefix32", "sizefix64"]  # PROTOCOL.md, Methods
DTYPE = {"released": "float32", "float64": "float64", "sizefix32": "float32", "sizefix64": "float64"}
THRESH = 1e-5  # PROTOCOL.md, Primary endpoint
# sha256 values copied from FEASIBILITY.md, Inputs table
DATA = {
    "seeds": ("seeds_dataset.txt", "1f3f83c0d8485ae9148061389d19628607e3f5660e3d6f40ec9102fb398bb12f"),
    "cancer": ("breast-cancer-wisconsin.data", "402c585309c399237740f635ef9919dc512cca12cbeb20de5e563a4593f22b64"),
    "mfeat": ("mfeat-kar", "db832668544497d0c06a2c1d1bfa0e17ba672812b7cfa6ed19f0941e19e1d7fa"),
}
EXPECTED_SHAPE = {"seeds": (210, 7), "cancer": (683, 9), "mfeat": (2000, 64)}  # PROTOCOL.md, Data


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    with open(p, "rb") as f:
        return sha256_bytes(f.read())


def load_features(name):
    """Parsed from the PROTOCOL.md Data section, written here without reference to the producer loader."""
    path = os.path.join(DATA_DIR, DATA[name][0])
    text = open(path).read().splitlines()
    if name == "seeds":
        X = [[float(t) for t in line.split()[:7]] for line in text if line.strip()]
    elif name == "cancer":
        X = [[float(t) for t in line.split(",")[1:10]] for line in text if line.strip() and "?" not in line]
    else:
        X = [[float(t) for t in line.split()] for line in text if line.strip()]
    return np.array(X, dtype=np.float64)


def mst_edge_lengths(X):
    """Prim's algorithm on the dense float64 Euclidean distance matrix; returns sorted edge lengths."""
    n = len(X)
    in_tree = np.zeros(n, dtype=bool)
    best = np.full(n, np.inf)
    best[0] = 0.0
    edges = []
    for _ in range(n):
        cand = np.where(in_tree, np.inf, best)
        j = int(np.argmin(cand))
        if in_tree.sum() > 0:
            edges.append(best[j])
        in_tree[j] = True
        d = np.sqrt(((X - X[j]) ** 2).sum(1))
        best = np.minimum(best, d)
    return np.sort(np.array(edges))


def load_bundle():
    recs, receipts = {}, {}
    for ds in COHORT:
        for v in VARIANTS:
            recs[(ds, v)] = json.load(open(os.path.join(RES, f"{ds}-{v}.json")))
            receipts[(ds, v)] = json.load(gzip.open(os.path.join(RES, f"{ds}-{v}.receipt.json.gz")))
    progress = [json.loads(l) for l in open(os.path.join(RES, "progress.jsonl")) if l.strip()]
    return {"recs": recs, "receipts": receipts, "progress": progress}


def check_bundle(b, input_stats):
    """Returns a list of (name, ok, detail). Pure function of the bundle, so corruption tests reuse it."""
    out = []
    recs, receipts, progress = b["recs"], b["receipts"], b["progress"]
    keys = [(ds, v) for ds in COHORT for v in VARIANTS]
    out.append(("membership: 3 data sets x 4 variants, no extra or missing records",
                sorted(recs) == sorted(keys) and all(recs[k].get("dataset") == k[0] and recs[k].get("variant") == k[1] for k in keys),
                f"{len(recs)} of 12 records"))
    out.append(("split: Iris (development slice) absent from evaluation",
                all(r.get("dataset") != "iris" for r in recs.values()), ""))
    order = [(p.get("dataset"), p.get("variant")) for p in progress]
    out.append(("progress.jsonl order equals cohort order x variant order", order == keys, f"{len(progress)} lines"))
    out.append(("every progress line and receipt exited 0",
                all(p.get("returncode") == 0 for p in progress) and all(r.get("returncode") == 0 and not r.get("timed_out") for r in receipts.values()), ""))
    mism = []
    for k in keys:
        rc = receipts[k]
        cmd = rc.get("cmd", [])
        try:
            stdout = json.loads(rc.get("stdout", "").strip().splitlines()[-1])
        except Exception:
            stdout = None
        if stdout != recs[k]:
            mism.append(f"{k} record differs from receipt stdout")
        if cmd[cmd.index("--dataset") + 1] != k[0] or cmd[cmd.index("--variant") + 1] != k[1]:
            mism.append(f"{k} receipt command labels differ")
        if not cmd[cmd.index("--out") + 1].endswith(f"results/eval/{k[0]}-{k[1]}.json"):
            mism.append(f"{k} receipt output path differs")
    out.append(("identity: each record equals its receipt stdout and command labels", not mism, "; ".join(mism)))
    bad = []
    for k in keys:
        r = recs[k]
        s = input_stats[k[0]]
        n = s["n"]
        if (r["n_points"], r["n_dims"]) != (n, s["d"]):
            bad.append(f"{k} shape")
        if r["n_deaths"] != n - 1 or r["n_pairs"] != n * (n - 1) // 2:
            bad.append(f"{k} n_deaths or n_pairs")
        if abs(r["max_death"] - s["max_death"]) > 1e-9 * s["max_death"]:
            bad.append(f"{k} max_death {r['max_death']} vs recomputed {s['max_death']}")
        if abs(r["max_rel_death_dev"] - r["max_abs_death_dev"] / r["max_death"]) > 1e-12:
            bad.append(f"{k} max_rel != max_abs / max_death")
        c = r["n_deaths_dev_over_1e-5_rel"]
        if not (0 <= c <= r["n_deaths"]) or (c == 0) != (r["max_rel_death_dev"] <= THRESH):
            bad.append(f"{k} violation count inconsistent with largest deviation")
        cp = r["n_pairs_cophenetic_dev_over_1e-5_rel"]
        if not (0 <= cp <= r["n_pairs"]) or (cp == 0) != (r["max_abs_cophenetic_dev"] / r["max_death"] <= THRESH):
            bad.append(f"{k} cophenetic count inconsistent")
        if c > 0 and cp == 0:
            bad.append(f"{k} death-time violations without any cophenetic violation")
        if r["projection_dtype"] != DTYPE[k[1]]:
            bad.append(f"{k} dtype {r['projection_dtype']}")
        if not (isinstance(r["hull_truncations"], int) and r["hull_truncations"] >= 0):
            bad.append(f"{k} truncations")
        if k[1].startswith("sizefix") and r["hull_truncations"] != 0:
            bad.append(f"{k} corrected union reports truncations")
    out.append(("per-record counts and identities consistent with recomputed input PD0", not bad, "; ".join(bad)))
    return out


def primary(recs):
    per = {}
    for ds in COHORT:
        f, s = recs[(ds, "float64")], recs[(ds, "sizefix64")]
        fv, sv = f["n_deaths_dev_over_1e-5_rel"], s["n_deaths_dev_over_1e-5_rel"]
        if sv > 0:
            dec = "refuted"
        elif fv == 0:
            dec = "tie"
        elif s["hull_truncations"] == 0 and f["hull_truncations"] >= 1:
            dec = "supported"
        else:
            dec = "not supported (float64 violations without truncation)"
        per[ds] = {"float64_violations": fv, "sizefix64_violations": sv,
                   "float64_truncations": f["hull_truncations"], "sizefix64_truncations": s["hull_truncations"], "decision": dec}
    decs = [p["decision"] for p in per.values()]
    released_union_viol = sum(per[d]["float64_violations"] > 0 for d in COHORT)
    if "refuted" in decs:
        overall = "refuted"
    elif all(d == "tie" for d in decs):
        overall = "inconclusive"
    elif released_union_viol >= 1 and all(d in ("supported", "tie") for d in decs):
        overall = "supported"
    else:
        overall = "not supported"
    return {"per_dataset": per, "sizefix64_zero_violations": sum(per[d]["sizefix64_violations"] == 0 for d in COHORT),
            "denominator": len(COHORT), "overall": overall}


def corruptions(b):
    def reorder(x):
        x["progress"][0], x["progress"][1] = x["progress"][1], x["progress"][0]
        return x

    def score_change(x):
        x["recs"][("cancer", "sizefix64")]["max_rel_death_dev"] *= 1.001
        return x

    def count_change(x):
        x["recs"][("mfeat", "sizefix64")]["n_deaths_dev_over_1e-5_rel"] = 1
        return x

    def membership_drop(x):
        del x["recs"][("mfeat", "float64")]
        return x

    def membership_swap(x):
        r = x["recs"].pop(("cancer", "released"))
        r["dataset"] = "iris"
        x["recs"][("iris", "released")] = r
        return x

    def label_flip(x):
        a, c = ("seeds", "released"), ("seeds", "sizefix32")
        ra, rc = x["recs"][a], x["recs"][c]
        ra["variant"], rc["variant"] = rc["variant"], ra["variant"]
        x["recs"][a], x["recs"][c] = rc, ra
        return x

    return [("reorder: swap first two progress lines", reorder),
            ("score change: cancer sizefix64 largest deviation x1.001", score_change),
            ("score change: mfeat sizefix64 violation count 0 to 1", count_change),
            ("membership change: drop mfeat float64", membership_drop),
            ("membership change: cancer released relabelled as iris", membership_swap),
            ("label flip: seeds released and sizefix32 variant labels swapped", label_flip)]


def main():
    data_checks = []
    stats = {}
    for ds in COHORT:
        p = os.path.join(DATA_DIR, DATA[ds][0])
        h = sha256_file(p)
        data_checks.append((f"data hash {ds}", h == DATA[ds][1], h))
        X = load_features(ds)
        data_checks.append((f"data shape {ds} equals PROTOCOL.md", X.shape == EXPECTED_SHAPE[ds], str(X.shape)))
        e = mst_edge_lengths(X)
        stats[ds] = {"n": len(X), "d": X.shape[1], "max_death": float(e.max()), "n_edges": len(e)}
        data_checks.append((f"recomputed MST of {ds} has n-1 edges", len(e) == len(X) - 1, f"{len(e)} edges, max {e.max():.12g}"))
    b = load_bundle()
    checks = data_checks + check_bundle(b, stats)
    ext = open(os.path.join(PKG, "results", "extension-primary.md")).read().lower()
    prim = primary(b["recs"])
    checks.append(("reported overall verdict matches recomputation", prim["overall"] in ext, prim["overall"]))
    ctests = []
    for name, fn in corruptions(b):
        bad = fn(copy.deepcopy(b))
        try:
            res = check_bundle(bad, stats)
            rejected = not all(ok for _, ok, _ in res)
        except (KeyError, ValueError, IndexError):
            rejected = True
        ctests.append({"name": name, "rejected": rejected})
    inputs = {}
    for f in sorted(os.listdir(RES)):
        inputs[f"results/eval/{f}"] = sha256_file(os.path.join(RES, f))
    inputs["results/extension-primary.md"] = sha256_file(os.path.join(PKG, "results", "extension-primary.md"))
    passed = all(ok for _, ok, _ in checks) and all(t["rejected"] for t in ctests)
    out = {
        "validator": "validate/validate_eval.py",
        "inputs": inputs,
        "passed": passed,
        "checks": [{"name": n, "ok": bool(ok), "detail": d} for n, ok, d in checks],
        "corruption_tests": ctests,
        "recomputed": {"primary_endpoint": prim, "input_max_death": {d: stats[d]["max_death"] for d in COHORT}},
        "not_recomputed": "Layout-side PD0 (death-time and cophenetic deviations, truncation counts) needs the 2D layouts, which the runner does not save; those values are checked for internal consistency and against the receipts, not recomputed from coordinates.",
    }
    dest = os.path.join(PKG, "results", "eval-validation.json")
    with open(dest, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [n for n, ok, _ in checks if not ok],
                      "corruptions_rejected": sum(t["rejected"] for t in ctests), "of": len(ctests), "primary": prim["overall"]}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
