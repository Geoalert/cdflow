# cdflow

**Label changes between two image dates, at map scale.** cdflow is an open-source labelling tool for change detection. It shows a before/after pair for each change candidate, takes one keystroke per label, keeps the comparison blind, and merges several annotators by majority vote into a GeoJSON training set.

Generic labelling tools work on one image at a time and get awkward over large map coverage. cdflow is built around the change workflow: candidates from two dates, a pair per candidate, flipping between dates, zoom, a locator map, and a random control sample for the changes the candidates missed.

**Try it:** [geoalert.github.io/cdflow](https://geoalert.github.io/cdflow/) runs the Talgar sample in your browser. Labels stay in your browser; export them as a file from the panel.

## How it works

1. **Imagery.** Two georeferenced images of the same area (GeoTIFF or COG, any CRS). Or use your [Mapflow](https://mapflow.ai) *My imagery* through the Mapflow MCP (needs a Mapflow account).
2. **Candidates.** Run a detector on each date and compare the two layers with `cdflow diff`. With Mapflow, run one processing per date in the same project and export both results. Any GeoJSON of candidates works too.
3. **Chips.** `cdflow chips` cuts a before/after chip around each candidate and packs them for the app.
4. **Label.** `cdflow build` and `cdflow serve`, then label in the browser. Export your labels, or collect several people's files and merge them.
5. **Train and scale** (roadmap). Turn the merged labels into a change classifier and run it at scale in Mapflow.

## Quickstart with your own images

```bash
pip install -e .
cdflow diff  buildings_2024.geojson buildings_2025.geojson -o candidates.geojson
cdflow chips image_2024.tif image_2025.tif candidates.geojson -o my-project --random-checks 50 \
             --date-a 2024-03-05 --date-b 2025-10-29
cp samples/talgar-construction/project.json my-project/   # then edit title, dates, classes
cdflow build my-project -o dist/my-project
cdflow serve dist/my-project                              # http://localhost:8765
```

See [docs/project-config.md](docs/project-config.md) for `project.json` and [docs/label-format.md](docs/label-format.md) for the files.

## Samples

| Sample | Change | Imagery | Candidates |
|---|---|---|---|
| [talgar-construction](samples/talgar-construction) | New construction, Talgar (Kazakhstan) | Esri Wayback, May 2025 vs March 2026, ~0.43 m | Roof-diff detector + Mapflow few-shot (SAM3), 560 candidates, labels included |

Samples hold configuration, candidates and labels only. Imagery is never stored in the repository: each sample explains how to rebuild its chips.

### The online demo

The demo is built by [.github/workflows/pages.yml](.github/workflows/pages.yml) on every push to `main`: `cdflow build samples/talgar-construction -o _site --tiles`. In tile mode the app draws each chip from the XYZ tiles in `project.json` (here Esri World Imagery Wayback), which the visitor's browser loads from the provider, so the published site holds no imagery either. To try it locally:

```bash
cdflow build samples/talgar-construction -o dist/talgar-tiles --tiles && cdflow serve dist/talgar-tiles
```

The Wayback tiles are not co-registered, so the two dates can be a few pixels apart; the chips built from the original pipeline were aligned.

## Repository layout

```
app/          the labelling tool (one static HTML file, no build step)
cdflow/       Python package and CLI: diff, chips, build, serve
samples/      worked cases (config + candidates, no imagery)
docs/         configuration, file formats, Mapflow
tests/        pytest + a browser test with a mock shared database
```

## Using it with Mapflow

[Mapflow](https://mapflow.ai) adds imagery management (My imagery, Geoalert and commercial imagery), baseline models (buildings, roads, forest and more), and SAM3 and few-shot runs to generate candidates or pseudo-labels. See [docs/mapflow.md](docs/mapflow.md).

## Hosted mode

The same page runs as a claude.ai artifact with a shared database (`app/capabilities.json`): each annotator's labels are saved under their id, and the owner gets a **Collect and merge** panel. Outside claude.ai, labels stay in the browser and are exported as files.

## Tests

```bash
pip install -e .[dev] && pytest
cdflow build samples/talgar-construction -o dist/talgar-construction && cdflow serve dist/talgar-construction &
node tests/mock_harness.js     # needs playwright
```

## Licence

Code: MIT. Imagery used by the samples belongs to its providers (see each sample's README) and is not redistributed here.
