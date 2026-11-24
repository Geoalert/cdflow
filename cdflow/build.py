"""Assemble a publishable folder: the app plus one project's config, candidates and sprites."""
from __future__ import annotations

import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build(project_dir: str, out_dir: str, sprites_dir: str | None = None) -> str:
    """Copy app/index.html, project.json, points.json and sprites/ into out_dir."""
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    os.makedirs(out_dir)
    shutil.copy(os.path.join(ROOT, "app", "index.html"), out_dir)
    for name in ("project.json", "points.json"):
        src = os.path.join(project_dir, name)
        if not os.path.exists(src):
            raise FileNotFoundError(f"{src} is missing")
        shutil.copy(src, out_dir)
    sp = sprites_dir or os.path.join(project_dir, "sprites")
    if not os.path.isdir(sp):
        raise FileNotFoundError(f"no sprites in {sp}: run `cdflow chips` first (images are not kept in git)")
    shutil.copytree(sp, os.path.join(out_dir, "sprites"))
    return out_dir
