"""Assemble a publishable folder: the app plus one project's config, candidates and sprites."""
from __future__ import annotations

import json
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build(project_dir: str, out_dir: str, sprites_dir: str | None = None, tiles: bool | None = None) -> str:
    """Copy app/index.html, project.json, points.json and sprites/ into out_dir.

    Chips come from `sprites/` (made by `cdflow chips`) or, when project.json has a `tiles`
    entry, from XYZ tiles that the browser loads at runtime, so no imagery goes into out_dir.
    tiles=None uses sprites when they exist and tiles otherwise; True or False forces one.
    """
    with open(os.path.join(project_dir, "project.json")) as f:
        cfg = json.load(f)
    for name in ("project.json", "points.json"):
        if not os.path.exists(os.path.join(project_dir, name)):
            raise FileNotFoundError(f"{os.path.join(project_dir, name)} is missing")
    sp = sprites_dir or os.path.join(project_dir, "sprites")
    if tiles is None:
        tiles = not os.path.isdir(sp) and bool(cfg.get("tiles"))
    if tiles and not cfg.get("tiles"):
        raise ValueError("project.json has no `tiles` entry (see docs/project-config.md)")
    if not tiles and not os.path.isdir(sp):
        raise FileNotFoundError(f"no sprites in {sp}: run `cdflow chips` first (images are not kept in git), "
                                "or add `tiles` to project.json")
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    shutil.copy(os.path.join(ROOT, "app", "index.html"), out_dir)
    shutil.copy(os.path.join(project_dir, "points.json"), out_dir)
    if not tiles:
        cfg.pop("tiles", None)  # the app draws from tiles whenever the key is present
        shutil.copytree(sp, os.path.join(out_dir, "sprites"))
    with open(os.path.join(out_dir, "project.json"), "w") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    return out_dir
