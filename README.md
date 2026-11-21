# Construction Check

A blind labelling tool for verifying change candidates (new construction) between two image dates. Labellers see a before/after pair per candidate, pick a class with one key, and their labels are collected and merged into a GeoJSON training set.

First project: **Talgar, Kazakhstan** — ESRI Wayback May 2025 (WV02) vs March 2026 (LG04), candidates from a change detector and from Mapflow few-shot (SAM3) run on both dates.
Live tool: https://claude.ai/artifact/ArZTh7bYC1S1QrYc2StuLb

## Layout
```
tool/index.html          the page (single file, no build step)
capabilities.json        artifact runtime capabilities (db rules, downloads, user)
projects/<name>/         per-project data: points.json + sprites/sNN.jpg
scripts/                 imagery + candidate pipeline (Python)
scripts/assemble.sh      tool + one project -> dist/<name>/ (what gets published)
test/mock_harness.js     Playwright test with a mock shared db
```

## Run locally
```
scripts/assemble.sh talgar
python3 -m http.server 8765 -d dist/talgar     # open http://localhost:8765
```
Outside claude.ai there is no shared db, so labels stay in the browser; export/import still works.

## Publish as an artifact
Publish the files of `dist/<name>/` (`index.html`, `points.json`, `sprites/*.jpg`) with the capabilities in `capabilities.json`.
- Org members save automatically to `annotations/<their id>`; only they and the owner/editors can read it.
- Visitors outside the org have view access only: they label in the browser and send **Export my labels** files.
- Owner/editors get **Collect and merge**: import files, review votes and disagreements, export Merged GeoJSON / Merged CSV / long CSV.
- Merge = majority vote ignoring "Can't tell"; ties are labelled `tie`.

## New project
1. Change in `tool/index.html`: `<title>`, header texts, `LS_KEY`, `TOOL`, `SRC_NAMES`, `GSD`, and `CLASSES` if needed.
2. Produce `projects/<name>/points.json` and sprites (see below).
3. `scripts/assemble.sh <name>`, test, publish.

### points.json (one item per candidate)
| field | meaning |
|---|---|
| key | unique id (`c0123` detector, `m0045` few-shot) |
| queue | `A` main candidates, `B` random sample of the rest |
| lon, lat | chip centre |
| box | `[x0,y0,x1,y1]` in the 320 px chip |
| box_ll | lon/lat ring of the box (GeoJSON export) |
| area_m2 | box area, for "Largest first" |
| src | `["detector"]`, `["mapflow"]` or both (hidden from labellers until they answer) |
| score, fs_score, grp, half | method scores / groups |
| date_a, date_b | `YYYY-MM-DD SENSOR` per location |
| sp, row | sprite sheet index and row |

Chips are 640×320 JPEG (left = date A, right = date B, 320 px around the box); 30 chips per sprite sheet (640 × 9600).

## Pipeline (Talgar)
Set `CC_DATA` to a data folder (default `data/talgar/`, git-ignored). Constants (AOI tiles, zoom) are in `scripts/common.py`.

| step | script | output |
|---|---|---|
| download Wayback tiles (releases 20512, 63116, z18) | dl.py | tiles/ |
| mosaic | mosaic.py | a.npy, b.npy |
| align 2025 onto 2026 (phase correlation shift field) | reg.py | FX/FY.npy, aw.npy |
| ResNet-18 layer3 features | feat.py | F_b.npy, F_aw.npy |
| KMeans 40 clusters, roof/tree detectors | clus.py, roof.py | clus_*, roof_*, tree_* |
| candidates (roof 2026 × no roof 2025) | cand.py | cands.json |
| chips + points.json | build_tool.py | tool/ |
| GeoTIFFs for Mapflow | geotiff.py | talgar_*.tif |
| Mapflow few-shot diff (new = overlap < 20%) | fsdiff.py, fewshot_diff.py | fs/new_*.json |
| mix few-shot-only flags in blind, build sprites | merge_fs.py | points.json, sprites/ |

`meta.json` / `meta_b_grid.json` (capture dates per location) come from each Wayback release's `metadataLayerUrl` (`SRC_DATE`, `SRC_DESC`). Mapflow runs were done through Mapflow MCP (text query building/house/roof + 12 wand examples) on mosaics 5b24f96e… (2026) and f41e4ac3… (2025).

## Test
```
npm i -g playwright && npx playwright install chromium
scripts/assemble.sh talgar && python3 -m http.server 8765 -d dist/talgar &
node test/mock_harness.js
```
Simulates two annotators and one imported file against a mock db and checks merge, agreement and the admin panel.

## Licences / attribution
Imagery: Esri World Imagery Wayback (Esri, Maxar, Earthstar Geographics and the GIS user community). Sprites in `projects/talgar/` are derived from it; check Esri terms before redistributing.
