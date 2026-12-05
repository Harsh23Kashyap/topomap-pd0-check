# Environment setup

1. Install uv (0.11 or later) and let it fetch CPython 3.12.
2. From this folder: `UV_PROJECT_ENVIRONMENT=../.venv uv sync --python 3.12 --frozen` (installs exactly what uv.lock pins).
3. Clone the TopoMap code to the shared cache and check out the pinned commit:
   `git clone https://github.com/VIDA-NYU/TopoMap-pp ../../../cache/TopoMap-pp && git -C ../../../cache/TopoMap-pp checkout a7efc4455cf4129f5e592efbf3cb4b036214cf8e`
   (or set TOPOMAP_DIR to another checkout).
4. Download the four UCI files listed in FEASIBILITY.md into ../../../cache/datasets/uci-topomap (or set UCI_DIR). The runner refuses a file whose sha256 differs.
5. Check: `../.venv/bin/python -m pytest -q ../tests`.

Do not install diskannpy; the code path used here does not need it, and src/pd0check.py supplies an empty stand-in.
