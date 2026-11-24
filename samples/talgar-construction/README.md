# Sample: new construction in Talgar, Kazakhstan

Was a building built between May 2025 and March 2026? 560 candidates around Talgar (south-east of Almaty), labelled blind with six classes.

| | |
|---|---|
| Date A | Esri World Imagery Wayback release 20512, May 2025 (WorldView-2), zoom 18, ~0.43 m |
| Date B | Esri World Imagery Wayback release 63116, March 2026 (LG04), zoom 18 |
| Candidates | 220 from a roof-diff detector only, 200 from Mapflow few-shot (SAM3) only, 140 from both; plus 60 random places as a control |
| Files | `project.json`, `points.json` (candidates and chip layout) |

## Rebuilding the chips

Sprites are not in git, because the imagery belongs to Esri and its providers. To rebuild them, run the original pipeline in `pipeline/` (Python, about 1 hour on a laptop, needs `pip install -e .[talgar]`):

| step | script | output |
|---|---|---|
| download Wayback tiles | dl.py | tiles/ |
| mosaic | mosaic.py | a.npy, b.npy |
| align May 2025 onto March 2026 (phase correlation) | reg.py | aw.npy |
| ResNet-18 layer3 features | feat.py | F_b.npy, F_aw.npy |
| KMeans 40 clusters, roof and tree detectors | clus.py, roof.py | roof_*, tree_* |
| candidates (roof in 2026, none in 2025) | cand.py | cands.json |
| chips and points.json | build_tool.py | tool/ |
| GeoTIFFs for Mapflow | geotiff.py | talgar_*.tif |
| Mapflow few-shot diff | fsdiff.py | fs/new_*.json |
| blind mix and sprites | merge_fs.py | tool/points.json, tool/sprites/ |

Set `CC_DATA` to a data folder (default `data/talgar-construction/` at the repo root, git-ignored), then copy `tool/sprites/` here. The pipeline is specific to this case: tile range and zoom are fixed in `common.py`, and `roof.py` uses roof and tree clusters picked by hand. For a new area, use `cdflow diff` and `cdflow chips` instead.

The Mapflow runs used text prompts (building, house, roof) plus 12 wand examples in Mapflow Interactive on both dates.

## Licence and attribution

Imagery: Esri World Imagery Wayback (Esri, Maxar, Earthstar Geographics and the GIS user community), used under Esri's terms and not redistributed here. Candidates and labels in this folder: MIT, like the code.
