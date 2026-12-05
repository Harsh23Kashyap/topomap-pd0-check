"""Run the released TopoMap layout on one data set and measure how far the 2D layout's PD0 is from the input's."""
import argparse
import json
import os
import sys
import time
import types

import numpy as np
from scipy.cluster.hierarchy import cophenet, linkage
from scipy.spatial.distance import pdist

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOPOMAP_DIR = os.environ.get("TOPOMAP_DIR", os.path.join(ROOT, "..", "..", "cache", "TopoMap-pp"))
DATA_DIR = os.environ.get("UCI_DIR", os.path.join(ROOT, "..", "..", "cache", "datasets", "uci-topomap"))
TOPOMAP_COMMIT = "a7efc4455cf4129f5e592efbf3cb4b036214cf8e"

DATA_SHA256 = {
    "iris": "6f608b71a7317216319b4d27b4d9bc84e6abd734eda7872b71a458569e2656c0",
    "seeds": "1f3f83c0d8485ae9148061389d19628607e3f5660e3d6f40ec9102fb398bb12f",
    "cancer": "402c585309c399237740f635ef9919dc512cca12cbeb20de5e563a4593f22b64",
    "mfeat": "db832668544497d0c06a2c1d1bfa0e17ba672812b7cfa6ed19f0941e19e1d7fa",
}
DATA_FILE = {"iris": "iris.data", "seeds": "seeds_dataset.txt", "cancer": "breast-cancer-wisconsin.data", "mfeat": "mfeat-kar"}


def _sha256(path):
    import hashlib
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def load(name):
    path = os.path.join(DATA_DIR, DATA_FILE[name])
    if _sha256(path) != DATA_SHA256[name]:
        raise SystemExit(f"sha256 mismatch for {path}")
    if name == "iris":
        rows = [l.split(",")[:4] for l in open(path) if l.strip()]
        X = np.array(rows, dtype=np.float64)
    elif name == "seeds":
        X = np.array([l.split() for l in open(path) if l.strip()], dtype=np.float64)[:, :7]
    elif name == "cancer":
        # 16 rows carry '?' in bare nuclei; they are dropped, and the id and class columns are not features.
        rows = [l.strip().split(",") for l in open(path) if l.strip()]
        X = np.array([r[1:10] for r in rows if "?" not in r], dtype=np.float64)
    else:
        X = np.loadtxt(path, dtype=np.float64)
    return X


def import_topomap():
    """Load TopoMap.py without the package __init__ (which pulls TopoTree and pandas) and with an empty diskannpy,
    which the exact mlpack path never calls."""
    sys.modules.setdefault("diskannpy", types.ModuleType("diskannpy"))
    pkg = types.ModuleType("topomap")
    pkg.__path__ = [os.path.join(TOPOMAP_DIR, "topomap")]
    sys.modules["topomap"] = pkg
    from topomap.TopoMap import TopoMap
    return TopoMap


VARIANTS = ["released", "float64", "sizefix32", "sizefix64"]


def make_union_find(fix):
    """Returns a UnionFind class that counts hull truncations: merges whose new hull keeps only 2 point ids while the
    merged component has more than 2 points that are not all at one location. fix=True replaces the released size update
    (size[root] += parent[other], an index) with size[root] += size[other]."""
    from topomap.UnionFindComponents import UnionFind

    class CountingUnionFind(UnionFind):
        truncations = 0

        def compute_union_hull(self, root1, root2, projections):
            hull = super().compute_union_hull(root1, root2, projections)
            ids = self.component[root1].points_ids + (self.component[root2].points_ids if self.component[root2] else [])
            pts = np.unique(np.asarray(projections)[sorted(set(ids))], axis=0)
            if len(hull) == 2 and len(pts) > 2 and np.linalg.matrix_rank(pts - pts[0]) > 1:
                type(self).truncations += 1
            return hull

        if fix:
            def union(self, node1, node2, projections=None):
                r1, r2 = self.find(node1), self.find(node2)
                if r1 == r2:
                    return
                if self.size[r1] < self.size[r2]:
                    r1, r2 = r2, r1
                self.component[r1].points_ids.extend(self.component[r2].points_ids)
                hull = self.compute_union_hull(r1, r2, projections)
                self.parent[r2] = r1
                self.size[r1] += self.size[r2]
                m = len(hull)
                self.component[r1].hull_ids = hull
                self.component[r1].hull_simplices = [(hull[i], hull[(i + 1) % m]) for i in range(m)]
                self.component[r2] = None

    return CountingUnionFind


def make_variant(TopoMap, variant):
    if variant not in VARIANTS:
        raise ValueError(variant)
    import topomap.TopoMap as tm_module
    uf_class = make_union_find(variant.startswith("sizefix"))
    dtype = np.float32 if variant in ("released", "sizefix32") else np.float64

    class Variant(TopoMap):
        def fit_transform(self, X):
            tm_module.UnionFind = uf_class
            uf_class.truncations = 0
            self.projections = np.zeros(shape=(len(X), 2), dtype=dtype)
            self.uf = uf_class(len(X))
            if self.mst is None:
                self.mst = self._compute_mst(X)
            if self.sorted_edges is None:
                self.sorted_edges = self._compute_ordered_edges(self.mst)
            self.projections = self._project_points()
            self.hull_truncations = uf_class.truncations
            return self.projections

    return Variant(approach="mlpack")


def pd0_deaths(points):
    """Single-linkage merge heights equal the sorted Euclidean MST edge lengths, the PD0 death times (births all 0).
    linkage is used instead of csgraph MST because duplicate points give zero-length edges that a sparse MST drops."""
    d = pdist(np.asarray(points, dtype=np.float64))
    Z = linkage(d, method="single")
    return np.sort(Z[:, 2]), cophenet(Z), d


def measure(X, Y):
    deaths_x, coph_x, _ = pd0_deaths(X)
    deaths_y, coph_y, _ = pd0_deaths(Y)
    scale = float(deaths_x.max()) if deaths_x.max() > 0 else 1.0
    dev = np.abs(deaths_x - deaths_y)
    coph_dev = np.abs(coph_x - coph_y)
    return {
        "n_points": int(len(X)), "n_dims": int(X.shape[1]), "n_deaths": int(len(deaths_x)),
        "max_death": scale,
        "max_abs_death_dev": float(dev.max()),
        "max_rel_death_dev": float(dev.max() / scale),
        "n_deaths_dev_over_1e-5_rel": int((dev / scale > 1e-5).sum()),
        "max_abs_cophenetic_dev": float(coph_dev.max()),
        "n_pairs": int(len(coph_x)),
        "n_pairs_cophenetic_dev_over_1e-5_rel": int((coph_dev / scale > 1e-5).sum()),
        "layout_max_abs_coord": float(np.abs(Y).max()),
        "projection_dtype": str(np.asarray(Y).dtype),
    }


def run(name, variant):
    X = load(name)
    model = make_variant(import_topomap(), variant)
    t0 = time.time()
    Y = model.fit_transform(X)
    out = measure(X, Y)
    out["hull_truncations"] = int(model.hull_truncations)
    out.update({"dataset": name, "variant": variant, "topomap_commit": TOPOMAP_COMMIT, "layout_seconds": round(time.time() - t0, 3)})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, choices=sorted(DATA_FILE))
    ap.add_argument("--variant", required=True, choices=VARIANTS)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    result = run(a.dataset, a.variant)
    with open(a.out, "x") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
