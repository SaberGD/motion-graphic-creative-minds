# Historical overlay source

The original GIS inputs for the bundled historical-basemaps and AWMC derived overlays are in inputs. See ../LICENSES.md and the per-feature source URLs in engine/kit/history for upstream revisions and attribution.

Use Python 3.10+ with geopandas, numpy, Pillow, pyproj, requests, resvg-py and shapely>=2.1. Run from this directory:

    python build_history.py --cache inputs --output rebuilt

The command writes the GeoJSON files to rebuilt/history. The reconstructed historical-basemaps layers and their corresponding source are available under GPL-3.0. The AWMC database and derived Roman layer are available under ODbL 1.0.
