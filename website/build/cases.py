"""The 16 saved runs the site shows, and how each displayed value is read from its result file."""
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

UNION = {"released": "released", "float64": "released", "sizefix32": "corrected", "sizefix64": "corrected"}
SETS = {"iris": "Iris", "seeds": "Seeds", "cancer": "Cancer", "mfeat": "Mfeat"}

# (result file, claim ids that state this run's numbers, whether a claim states its largest deviation)
CASES = [
    ("results/dev-2/iris-released.json", ["C3"], True),
    ("results/dev/iris-float64.json", ["C4"], True),
    ("results/dev-2/iris-sizefix32.json", ["C5"], True),
    ("results/dev-2/iris-sizefix64.json", ["C5"], True),
]
for ds in ("seeds", "cancer", "mfeat"):
    CASES += [
        (f"results/eval/{ds}-released.json", ["C6"], False),
        (f"results/eval/{ds}-float64.json", ["C2"], False),
        (f"results/eval/{ds}-sizefix32.json", ["C7"] if ds != "seeds" else ["C6", "C7"], False),
        (f"results/eval/{ds}-sizefix64.json", ["C1"], False),
    ]


def _sci(x):
    mant, exp = f"{x:.2e}".split("e")
    return f"{mant}e{int(exp)}"


def load_case(rel, claim_ids, show_dev):
    rec = json.load(open(os.path.join(PKG, rel)))
    return {
        "id": f"{rec['dataset']}-{rec['variant']}",
        "dataset": SETS[rec["dataset"]],
        "slice": "development" if rel.startswith("results/dev") else "sealed",
        "variant": rec["variant"],
        "union": UNION[rec["variant"]],
        "storage": rec["projection_dtype"],
        "deaths": str(rec["n_deaths"]),
        "violations": str(rec["n_deaths_dev_over_1e-5_rel"]),
        "truncations": str(rec["hull_truncations"]) if "hull_truncations" in rec else None,
        "max_rel_dev": _sci(rec["max_rel_death_dev"]) if show_dev else None,
        "source": rel,
        "claim_ids": claim_ids,
    }
