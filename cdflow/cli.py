"""cdflow command line.

  cdflow diff   a.geojson b.geojson -o candidates.geojson     objects that appeared or disappeared
  cdflow chips  a.tif b.tif candidates.geojson -o PROJECT_DIR  before/after chips + points.json
  cdflow build  PROJECT_DIR -o dist/NAME [--tiles]             app + project, ready to serve or publish
  cdflow serve  dist/NAME                                      local web server on port 8765
"""
from __future__ import annotations

import argparse
import json
import sys


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cdflow", description="Label changes between two image dates.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("diff", help="compare two detection layers (GeoJSON, EPSG:4326)")
    d.add_argument("layer_a"); d.add_argument("layer_b")
    d.add_argument("-o", "--out", required=True)
    d.add_argument("--max-overlap", type=float, default=0.2, help="changed if no object of the other date covers more than this share (default 0.2)")
    d.add_argument("--min-area", type=float, default=0.0, help="drop objects smaller than this many m2")
    d.add_argument("--only", choices=["new", "removed"], help="keep one kind of change")

    c = sub.add_parser("chips", help="cut before/after chips from two georeferenced rasters")
    c.add_argument("raster_a"); c.add_argument("raster_b"); c.add_argument("candidates")
    c.add_argument("-o", "--out", required=True, help="project folder (points.json and sprites/ go here)")
    c.add_argument("--chip", type=int, default=320); c.add_argument("--per-sprite", type=int, default=30)
    c.add_argument("--random-checks", type=int, default=0, help="add N random places as a control queue")
    c.add_argument("--date-a", default=""); c.add_argument("--date-b", default="")

    b = sub.add_parser("build", help="assemble app + project into a folder")
    b.add_argument("project"); b.add_argument("-o", "--out", required=True)
    b.add_argument("--tiles", action="store_true", help="load imagery from the XYZ tiles in project.json at runtime, no sprites")

    s = sub.add_parser("serve", help="serve a built folder locally")
    s.add_argument("folder"); s.add_argument("--port", type=int, default=8765)

    a = ap.parse_args(argv)
    if a.cmd == "diff":
        from .diff import diff_layers, load_layer, write_fc
        feats = diff_layers(load_layer(a.layer_a), load_layer(a.layer_b), a.max_overlap, a.min_area)
        if a.only:
            feats = [f for f in feats if f["properties"]["kind"] == a.only]
        write_fc(feats, a.out)
        print(f"{len(feats)} candidates -> {a.out}")
    elif a.cmd == "chips":
        import rasterio
        from .chips import build_chips
        with open(a.candidates) as f:
            cands = json.load(f)["features"]
        with rasterio.open(a.raster_a) as ra, rasterio.open(a.raster_b) as rb:
            pts = build_chips(ra, rb, cands, a.out, a.chip, a.per_sprite, a.random_checks, a.date_a, a.date_b)
        print(f"{len(pts)} chips -> {a.out}/points.json, {a.out}/sprites/")
    elif a.cmd == "build":
        from .build import build
        print(build(a.project, a.out, tiles=True if a.tiles else None), "ready")
    elif a.cmd == "serve":
        import functools, http.server
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=a.folder)
        print(f"http://localhost:{a.port}")
        http.server.ThreadingHTTPServer(("", a.port), h).serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
