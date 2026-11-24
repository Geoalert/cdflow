# Files

## points.json (one item per candidate)

| field | meaning |
|---|---|
| key | unique id |
| queue | `A` candidates, `B` random control sample |
| lon, lat | chip centre |
| box | `[x0,y0,x1,y1]` of the candidate in chip pixels |
| box_ll | lon/lat ring of the box (used for GeoJSON export) |
| area_m2 | candidate area, for "Largest first" |
| src | where the candidate came from (`new`, `removed`, `detector`, `mapflow`, `random`); hidden until a label is given |
| score | detector score, optional |
| date_a, date_b | capture date or text per location |
| sp, row | sprite sheet index and row |

Sprites are `sprites/sNN.jpg`, `2*chip_px` wide and `chips_per_sprite*chip_px` tall; each row is date A on the left and date B on the right.

## Exports

- **Export my labels** (JSON): `{tool, version, project, annotator, exported_at, labels: {key: {label, note, at}}}`. Can be loaded back or merged by the owner.
- **Merged GeoJSON**: one polygon per labelled candidate with the majority label, agreement and vote counts. "Can't tell" votes are ignored; ties are labelled `tie`.
- **Merged CSV** and **All labels, one row each** (long CSV).
