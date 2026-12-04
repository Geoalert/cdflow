# project.json

Everything specific to a project lives in `project.json` next to `points.json`. The app reads it at start.

| Field | Meaning | Default |
|---|---|---|
| `id` | short name, used for storage keys and file names | `project` |
| `title` | page title and header | `Change check` |
| `question` | one line under the title, what labellers decide | generic |
| `place` | shown as "Where in …" above the locator | none |
| `focus_hint` | what to judge inside the dashed box | `judge what is inside it` |
| `date_a.label`, `date_b.label` | short labels on the two panes (for example `2025`) | `A`, `B` |
| `gsd_m` | ground size of a chip pixel in metres (scale bar, legend) | `0.5` |
| `chip_px` | chip size in pixels | `320` |
| `chips_per_sprite` | chips per sprite sheet | `30` |
| `classes` | list of `{k, key, name, hint, color, positive, building}` | real change / no change / can't tell |
| `sources` | display names for the values of `src` in points.json, shown after labelling | none |
| `storage_key`, `tool_id`, `file_prefix` | override the derived names (keep old labels readable) | from `id` |
| `tiles` | `{a, b, zoom, attribution}`: XYZ tile URLs (`{z}/{x}/{y}`) for the two dates. With `cdflow build --tiles` the app draws each chip from these tiles in the browser, so no imagery is built or hosted. Chips are `chip_px` Web Mercator pixels at `zoom`, centred on the candidate | none (sprites) |

`color` is one of `new`, `cons`, `ext`, `plot`, `none`, `unk`. `positive` is 1 for a real change, 0 for no change, `null` for can't tell; merged exports use it for the `any_construction` column, and `building` for `new_building`. Keys `1`–`9` are the keyboard shortcuts.

## Imagery from tiles

`cdflow build` uses `sprites/` when the project has them. Without sprites, or with `--tiles`, it builds a folder that holds no imagery: the visitor's browser loads the tiles from the provider while labelling. The chip layout in `points.json` (`lon`, `lat`, `box`) must match: `box` is in pixels of a `chip_px` chip at `zoom`, centred on `lon`, `lat`. Check that the tile provider's terms allow this kind of use, and set `attribution`.
