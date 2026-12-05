# src

pd0check.py loads TopoMap.py from the pinned TopoMap-pp checkout (TOPOMAP_DIR) with an empty diskannpy stand-in, checks each UCI file's sha256 (UCI_DIR), runs one variant (released, float64, sizefix32, sizefix64) and compares the PD0 of the input and of the 2D layout. Called by the scripts in scripts/; tested by tests/test_pd0check.py.
