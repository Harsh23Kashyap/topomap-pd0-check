import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import pd0check  # noqa: E402


def test_identical_point_sets_have_zero_deviation():
    X = np.random.default_rng(0).normal(size=(40, 5))
    m = pd0check.measure(X, X)
    assert m["max_abs_death_dev"] == 0.0 and m["max_abs_cophenetic_dev"] == 0.0


def test_duplicate_points_keep_zero_deaths():
    X = np.array([[0.0, 0.0], [0.0, 0.0], [3.0, 4.0]])
    deaths, _, _ = pd0check.pd0_deaths(X)
    assert list(deaths) == [0.0, 5.0]


def test_rigid_motion_preserves_pd0():
    rng = np.random.default_rng(1)
    X = rng.normal(size=(30, 2))
    c, s = np.cos(0.7), np.sin(0.7)
    Y = X @ np.array([[c, -s], [s, c]]) + 10.0
    assert pd0check.measure(X, Y)["max_rel_death_dev"] < 1e-12


def test_shrunk_layout_is_detected():
    X = np.random.default_rng(2).normal(size=(30, 3))
    Y = X[:, :2] * 0.5
    assert pd0check.measure(X, Y)["max_rel_death_dev"] > 1e-3


def test_float64_variant_on_small_input():
    X = np.random.default_rng(3).normal(size=(25, 4))
    model = pd0check.make_variant(pd0check.import_topomap(), "float64")
    Y = model.fit_transform(X)
    assert Y.dtype == np.float64 and Y.shape == (25, 2)


def test_sizefix_union_tracks_true_sizes():
    pd0check.import_topomap()
    uf = pd0check.make_union_find(fix=True)(4)
    P = np.array([[0, 0], [1, 0], [0, 1], [5, 5]], dtype=float)
    uf.union(0, 1, P)
    uf.union(0, 2, P)
    root = uf.find(0)
    assert uf.size[root] == 3 and sorted(uf.component[root].points_ids) == [0, 1, 2]
    assert sorted(uf.component[root].hull_ids) == [0, 1, 2]


def test_released_union_size_uses_index():
    pd0check.import_topomap()
    uf = pd0check.make_union_find(fix=False)(4)
    P = np.array([[0, 0], [1, 0], [0, 1], [5, 5]], dtype=float)
    uf.union(0, 1, P)
    assert uf.size[uf.find(0)] == 1


def test_unknown_variant_rejected():
    with pytest.raises(ValueError):
        pd0check.make_variant(pd0check.import_topomap(), "float16")


def test_runner_refuses_existing_dir(tmp_path, monkeypatch):
    import _common
    monkeypatch.setattr(_common, "PKG", str(tmp_path))
    (tmp_path / "results" / "x").mkdir(parents=True)
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        _common.run_slice("results/x", [], [], require_seal=False)


def test_runner_checks_seal(tmp_path, monkeypatch):
    import _common
    monkeypatch.setattr(_common, "PKG", str(tmp_path))
    (tmp_path / "results").mkdir()
    (tmp_path / "f.txt").write_text("a")
    _common.integrity.seal(str(tmp_path), ["f.txt"])
    (tmp_path / "f.txt").write_text("b")
    with pytest.raises(SystemExit, match="seal check failed"):
        _common.run_slice("results/y", [], [], require_seal=True)
