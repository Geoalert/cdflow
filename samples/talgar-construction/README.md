# Sample: new construction in Talgar, Kazakhstan

Was a building built between May 2025 and March 2026? 560 candidates around Talgar (south-east of Almaty), labelled blind with six classes.

| | |
|---|---|
| Date A | Esri World Imagery Wayback release 20512, May 2025 (WorldView-2), zoom 18, ~0.43 m |
| Date B | Esri World Imagery Wayback release 63116, March 2026 (LG04), zoom 18 |
| Candidates | 220 from a roof-diff detector only, 200 from Mapflow few-shot (SAM3) only, 140 from both; plus 60 random places as a control |
| Files | `project.json`, `aoi.geojson` (area), `candidates.geojson` (560 candidates, fixed order), `points.json` (chip layout), `labels/` |

## Try it without downloading anything

```bash
python3 -m cdflow build samples/talgar-construction -o dist/talgar-tiles --tiles
python3 -m cdflow serve dist/talgar-tiles
```

`project.json` lists the two Wayback releases as XYZ tiles, and in tile mode the browser loads them directly. This is what the [online demo](https://geoalert.github.io/cdflow/) runs. The tiles are not co-registered between dates, so the two halves can be a few pixels apart.

## Reproducing the experiment

The repository keeps everything except the imagery: the area (`aoi.geojson`), the 560 candidates in a fixed order (`candidates.geojson`), the chip layout (`points.json`) and the labels (`labels/`). Imagery belongs to Esri and its providers and is not redistributed, so you fetch it yourself.

**1. Get the two images through Mapflow.** In [Mapflow](https://app.mapflow.ai), add each Wayback release as a custom imagery link (XYZ), use `aoi.geojson` as the area, zoom 18, and download each date as a GeoTIFF:

| date | Wayback release | tile URL |
|---|---|---|
| A, May 2025 (WV02) | 20512 | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/20512/{z}/{y}/{x}` |
| B, March 2026 (LG04) | 63116 | `https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/63116/{z}/{y}/{x}` |

The same links let you run Mapflow models (for example Buildings) on both dates, which is how the few-shot candidates were made.

**2. Rebuild the chips and open the labels.**

```bash
pip install -e .
python3 -m cdflow chips talgar_2025.tif talgar_2026.tif samples/talgar-construction/candidates.geojson -o build/talgar
cp -r build/talgar/sprites samples/talgar-construction/
python3 -m cdflow build samples/talgar-construction -o dist/talgar-construction
python3 -m cdflow serve dist/talgar-construction
```

`cdflow chips` keeps each candidate's key, queue, source and order, so the sprite layout matches `points.json` and the labels in `labels/` load onto the same candidates ("Load a labels file into my labels", then `labels/georgy.json`). Keep the committed `points.json`; the one in `build/talgar` is only a check.

The original run aligned the May 2025 image onto March 2026 with phase correlation (`pipeline/reg.py`, median residual under 0.5 px). Images downloaded without that step can be shifted by a few pixels between dates. That doesn't change which candidate a label belongs to, but the two halves of a chip may not line up exactly.

### The original pipeline

To regenerate the candidates themselves from raw tiles, run the original pipeline in `pipeline/` (Python, about 1 hour on a laptop, needs `pip install -e .[talgar]`):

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

## Labels

`labels/` holds the first round of labels (one annotator, 24 November 2026): 93 candidates, all from the main queue.

| file | contents |
|---|---|
| `georgy.json` | the labels in the app's export format; load it with "Load a labels file into my labels" |
| `talgar_labels.geojson` | box polygons (WGS84) with `merged_label`, `new_building`, `any_construction`, `flagged_by`, scores and image dates |
| `talgar_labels.csv` | the same fields as a table |

Counts: 29 new building, 20 under construction, 2 extension, 2 cleared plot, 35 no new construction, 5 can't tell.

Share of real construction (any class 1-4, "can't tell" excluded) by which method flagged the candidate:

| flagged by | real / labelled |
|---|---|
| detector and Mapflow few-shot | 36 / 39 (92%) |
| detector only | 15 / 34 (44%) |
| Mapflow few-shot only | 2 / 15 (13%) |

These are early numbers from one person and the random control queue is not labelled yet, so they say nothing about recall.
