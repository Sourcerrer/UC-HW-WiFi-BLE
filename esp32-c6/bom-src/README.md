# BOM working files

- `prices.csv`: INR per unit at 100 units, keyed by MPN (wildcards such as `RC0603FR-07*`). Two prices per part, each with its source: **local** (owner quotes, LCSC, estimates) and **online** (franchised and catalogue distributors, quantity break nearest 100). Unquoted local prices are marked ESTIMATE.
- `wifi-ble-full-bom.csv`: generated; every part by schematic block with both prices.

The issued BOMs are in `../bom/V<version>/`: assembly BOM (by block, with reference designators and the unfitted parts) and purchase BOM (one line per part, totals). Parts, quantities and references come from the schematic; to regenerate see "Checks" in `../README.md`. Bump `VERSION` in `../tools/bom.py` for a new version; earlier versions stay as issued.
