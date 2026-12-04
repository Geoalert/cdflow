"""Cut before/after chips around candidates from two georeferenced rasters and pack them for the app.

Writes `points.json` and `sprites/sNN.jpg` (each row: date A | date B, 2*chip x chip px).
"""
from __future__ import annotations

import json
import os
import random

import numpy as np
from PIL import Image
from rasterio.enums import Resampling
from rasterio.warp import transform, transform_geom
from rasterio.windows import from_bounds
from shapely.geometry import Point, mapping, shape

from .diff import area_m2


def _rgb(ds, bounds, size):
    """RGB uint8 array of `bounds` (in the raster CRS) resampled to size x size; outside = black."""
    win = from_bounds(*bounds, transform=ds.transform)
    bands = [1, 2, 3] if ds.count >= 3 else [1, 1, 1]
    arr = ds.read(bands, window=win, out_shape=(3, size, size), boundless=True, fill_value=0,
                  resampling=Resampling.bilinear)
    if arr.dtype != np.uint8:  # stretch 2-98 % for 16-bit or float imagery
        lo, hi = np.percentile(arr[arr > 0], [2, 98]) if (arr > 0).any() else (0, 1)
        arr = np.clip((arr.astype(np.float32) - lo) / max(hi - lo, 1e-6) * 255, 0, 255)
    return np.ascontiguousarray(arr.astype(np.uint8).transpose(1, 2, 0))


def _date(ds, given):
    if given:
        return given
    tags = ds.tags()
    return (tags.get("TIFFTAG_DATETIME") or tags.get("ACQUISITION_DATE") or "")[:10]


def build_chips(raster_a, raster_b, candidates: list[dict], out_dir: str, chip_px: int = 320,
                per_sprite: int = 30, random_checks: int = 0, date_a: str = "", date_b: str = "",
                seed: int = 7, quality: int = 82) -> list[dict]:
    """Make points.json and sprites for `candidates` (GeoJSON features in EPSG:4326).

    Optional feature properties: key, queue ("A" or "B"), src (list of method names), score,
    fs_score, date_a, date_b. Features keep their order, so a fixed candidate file always
    gives the same sprite layout and existing labels (keyed by `key`) stay valid.

    Chips cover chip_px pixels of raster A at its own resolution; raster B is resampled to the
    same ground footprint, so both halves line up. `random_checks` adds that many random places
    inside the overlap of both rasters as queue B, a control sample for missed changes.
    """
    ds_a, ds_b = raster_a, raster_b
    res = abs(ds_a.transform.a)
    half = chip_px * res / 2
    da, db = _date(ds_a, date_a), _date(ds_b, date_b)
    items = []
    for n, f in enumerate(candidates):
        g = shape(f["geometry"])
        p = f.get("properties") or {}
        src = p.get("src") or [p.get("kind") or "candidate"]
        items.append(dict(geom=g, queue=p.get("queue") or "A", key=p.get("key") or f"c{n:04d}",
                          src=src if isinstance(src, list) else [src], score=p.get("score"),
                          extra={k: p[k] for k in ("fs_score", "date_a", "date_b") if p.get(k) is not None}))
    if random_checks:
        ba = transform_geom(ds_a.crs, "EPSG:4326", mapping(_bbox(ds_a.bounds)))
        bb = transform_geom(ds_b.crs, "EPSG:4326", mapping(_bbox(ds_b.bounds)))
        both = shape(ba).intersection(shape(bb))
        rng = random.Random(seed)
        x0, y0, x1, y1 = both.bounds
        k = 0
        while k < random_checks and both.area > 0:
            pt = Point(rng.uniform(x0, x1), rng.uniform(y0, y1))
            if both.contains(pt):
                items.append(dict(geom=pt.buffer(1e-5), queue="B", key=f"r{k:04d}", src=["random"], score=None))
                k += 1

    os.makedirs(os.path.join(out_dir, "sprites"), exist_ok=True)
    points, sheet, sp = [], None, -1
    for i, it in enumerate(items):
        g_ll = it["geom"]
        g_a = shape(transform_geom("EPSG:4326", ds_a.crs, mapping(g_ll)))
        cx, cy = g_a.centroid.x, g_a.centroid.y
        bounds = (cx - half, cy - half, cx + half, cy + half)
        bounds_b = _reproject_bounds(bounds, ds_a.crs, ds_b.crs)
        left, right = _rgb(ds_a, bounds, chip_px), _rgb(ds_b, bounds_b, chip_px)
        row = i % per_sprite
        if row == 0:
            if sheet is not None:
                sheet.save(os.path.join(out_dir, "sprites", f"s{sp:02d}.jpg"), quality=quality)
            sp += 1
            sheet = Image.new("RGB", (2 * chip_px, chip_px * per_sprite))  # full height: the app scales by per_sprite
        sheet.paste(Image.fromarray(left), (0, row * chip_px))
        sheet.paste(Image.fromarray(right), (chip_px, row * chip_px))
        gx0, gy0, gx1, gy1 = g_a.bounds
        px = lambda x: (x - bounds[0]) / res
        py = lambda y: (bounds[3] - y) / res
        box = [round(max(px(gx0), 0)), round(max(py(gy1), 0)), round(min(px(gx1), chip_px)), round(min(py(gy0), chip_px))]
        lon, lat = g_ll.centroid.x, g_ll.centroid.y
        bx0, by0, bx1, by1 = g_ll.bounds
        pt = dict(key=it["key"], queue=it["queue"], lon=round(lon, 6), lat=round(lat, 6), box=box,
                  box_ll=[[bx0, by1], [bx1, by1], [bx1, by0], [bx0, by0], [bx0, by1]],
                  area_m2=round(area_m2(g_ll)) if g_ll.area else None, src=it["src"],
                  score=it["score"], date_a=da, date_b=db, sp=sp, row=row)
        pt.update(it.get("extra", {}))  # per-candidate dates and scores from the candidate file win
        points.append(pt)
    if sheet is not None:
        sheet.save(os.path.join(out_dir, "sprites", f"s{sp:02d}.jpg"), quality=quality)
    with open(os.path.join(out_dir, "points.json"), "w") as f:
        json.dump(points, f)
    return points


def _bbox(b):
    from shapely.geometry import box
    return box(b.left, b.bottom, b.right, b.top)


def _reproject_bounds(bounds, src, dst):
    if src == dst:
        return bounds
    xs, ys = transform(src, dst, [bounds[0], bounds[2], bounds[0], bounds[2]], [bounds[1], bounds[1], bounds[3], bounds[3]])
    return (min(xs), min(ys), max(xs), max(ys))
