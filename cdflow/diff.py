"""Compare two detection layers (date A and date B) and keep objects that appeared or disappeared.

Typical input: two Mapflow processings (one per date, same project) exported as GeoJSON,
or any two polygon layers in EPSG:4326.
"""
from __future__ import annotations

import json
import math

from shapely.geometry import mapping, shape
from shapely.strtree import STRtree


def load_layer(path: str) -> list[tuple]:
    """Polygons and their properties from a GeoJSON FeatureCollection (lon/lat)."""
    with open(path) as f:
        fc = json.load(f)
    out = []
    for feat in fc.get("features", []):
        if not feat.get("geometry"):
            continue
        g = shape(feat["geometry"])
        if not g.is_valid:
            g = g.buffer(0)
        if g.is_empty or g.geom_type not in ("Polygon", "MultiPolygon"):
            continue
        out.append((g, feat.get("properties") or {}))
    return out


def area_m2(g) -> float:
    """Approximate area of a lon/lat geometry (local equirectangular scaling, fine for small objects)."""
    lat = g.centroid.y
    k = 111_320.0
    return g.area * k * k * math.cos(math.radians(lat))


def _overlap(g, others: list, tree: STRtree) -> float:
    """Largest share of g covered by a single object of the other layer."""
    best = 0.0
    for i in tree.query(g):
        h = others[int(i)]
        if g.intersects(h):
            best = max(best, g.intersection(h).area / max(g.area, 1e-18))
    return best


def diff_layers(a: list[tuple], b: list[tuple], max_overlap: float = 0.2, min_area_m2: float = 0.0,
                score_field: str | None = "score") -> list[dict]:
    """GeoJSON features for objects new in B (`kind=new`) and gone from A (`kind=removed`).

    An object counts as changed when no single object of the other date covers more than
    `max_overlap` of it.
    """
    ga = [g for g, _ in a]
    gb = [g for g, _ in b]
    ta, tb = STRtree(ga), STRtree(gb)
    feats = []
    for kind, layer, others, tree in (("new", b, ga, ta), ("removed", a, gb, tb)):
        for g, props in layer:
            ar = area_m2(g)
            if ar < min_area_m2:
                continue
            ov = _overlap(g, others, tree)
            if ov <= max_overlap:
                sc = props.get(score_field) if score_field else None
                feats.append({"type": "Feature", "geometry": mapping(g),
                              "properties": {"kind": kind, "overlap": round(ov, 3), "area_m2": round(ar, 1),
                                             "score": sc if isinstance(sc, (int, float)) else None}})
    return feats


def write_fc(features: list[dict], path: str) -> None:
    with open(path, "w") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f)
