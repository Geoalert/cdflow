"""Synthetic end-to-end test: two rasters, two detection layers -> diff -> chips -> build."""
import json
import os

import numpy as np
import pytest

rasterio = pytest.importorskip("rasterio")
from rasterio.transform import from_origin
from shapely.geometry import box, mapping

from cdflow.build import build
from cdflow.chips import build_chips
from cdflow.diff import diff_layers, load_layer, write_fc

LON, LAT = 77.2, 43.3


def _fc(path, geoms):
    with open(path, "w") as f:
        json.dump({"type": "FeatureCollection",
                   "features": [{"type": "Feature", "geometry": mapping(g), "properties": {"score": 0.9}} for g in geoms]}, f)


def _tif(path, crs, origin, res, size, value):
    arr = np.full((3, size, size), value, np.uint8)
    with rasterio.open(path, "w", driver="GTiff", width=size, height=size, count=3, dtype="uint8",
                       crs=crs, transform=from_origin(*origin, res, res)) as d:
        d.write(arr)


def test_diff_finds_new_and_removed(tmp_path):
    d = 0.0002
    same = box(LON, LAT, LON + d, LAT + d)
    gone = box(LON + 0.001, LAT, LON + 0.001 + d, LAT + d)
    new = box(LON + 0.002, LAT, LON + 0.002 + d, LAT + d)
    shifted = box(LON + d * 0.1, LAT, LON + d * 1.1, LAT + d)  # same building, small offset
    _fc(tmp_path / "a.geojson", [same, gone])
    _fc(tmp_path / "b.geojson", [shifted, new])
    feats = diff_layers(load_layer(str(tmp_path / "a.geojson")), load_layer(str(tmp_path / "b.geojson")))
    kinds = sorted(f["properties"]["kind"] for f in feats)
    assert kinds == ["new", "removed"]
    assert all(f["properties"]["area_m2"] > 100 for f in feats)


def test_chips_and_build(tmp_path):
    # date A in EPSG:4326, date B in EPSG:3857: chips must still line up
    res_deg = 0.000005
    _tif(tmp_path / "a.tif", "EPSG:4326", (LON - 0.002, LAT + 0.002), res_deg, 800, 60)
    from rasterio.warp import transform
    (x0,), (y0,) = transform("EPSG:4326", "EPSG:3857", [LON - 0.002], [LAT + 0.002])
    _tif(tmp_path / "b.tif", "EPSG:3857", (x0, y0), 0.5, 900, 200)
    cands = [{"type": "Feature", "geometry": mapping(box(LON, LAT, LON + 0.0001, LAT + 0.0001)),
              "properties": {"kind": "new", "score": 0.8}}]
    write_fc(cands, str(tmp_path / "c.geojson"))
    proj = tmp_path / "proj"
    with rasterio.open(tmp_path / "a.tif") as ra, rasterio.open(tmp_path / "b.tif") as rb:
        pts = build_chips(ra, rb, cands, str(proj), chip_px=64, per_sprite=4, random_checks=3, date_a="2025-01-01")
    assert len(pts) == 4 and [p["queue"] for p in pts] == ["A", "B", "B", "B"]
    from PIL import Image
    im = np.array(Image.open(proj / "sprites" / "s00.jpg"))
    assert im.shape == (64 * 4, 128, 3)
    assert abs(int(im[:64, :64].mean()) - 60) < 5 and abs(int(im[:64, 64:].mean()) - 200) < 5
    x0b, y0b, x1b, y1b = pts[0]["box"]
    assert 0 <= x0b < x1b <= 64 and 0 <= y0b < y1b <= 64
    (proj / "project.json").write_text(json.dumps({"id": "t"}))
    out = build(str(proj), str(tmp_path / "dist"))
    assert sorted(os.listdir(out)) == ["index.html", "points.json", "project.json", "sprites"]


def test_chips_keep_candidate_file_fields(tmp_path):
    # a fixed candidate file (like samples/talgar-construction/candidates.geojson) must give back
    # the same keys, queues, sources and order, so published labels stay valid after a rebuild
    _tif(tmp_path / "a.tif", "EPSG:4326", (LON - 0.002, LAT + 0.002), 0.000005, 800, 60)
    _tif(tmp_path / "b.tif", "EPSG:4326", (LON - 0.002, LAT + 0.002), 0.000005, 800, 200)
    props = [{"key": "c0007", "queue": "A", "src": ["detector", "mapflow"], "fs_score": 0.9, "date_a": "2025-05-06 WV02"},
             {"key": "n0002", "queue": "B", "src": ["random"]}]
    cands = [{"type": "Feature", "geometry": mapping(box(LON + i * 1e-4, LAT, LON + i * 1e-4 + 5e-5, LAT + 5e-5)),
              "properties": p} for i, p in enumerate(props)]
    with rasterio.open(tmp_path / "a.tif") as ra, rasterio.open(tmp_path / "b.tif") as rb:
        pts = build_chips(ra, rb, cands, str(tmp_path / "proj"), chip_px=32, per_sprite=1, date_a="2025-01-01")
    assert [(p["key"], p["queue"], p["src"], p["sp"], p["row"]) for p in pts] == \
        [("c0007", "A", ["detector", "mapflow"], 0, 0), ("n0002", "B", ["random"], 1, 0)]
    assert pts[0]["fs_score"] == 0.9 and pts[0]["date_a"] == "2025-05-06 WV02" and pts[1]["date_a"] == "2025-01-01"

