"""cdflow build without rasterio: sprites vs tile mode."""
import json
import os

import pytest

from cdflow.build import build


def test_build_tiles_mode_has_no_imagery(tmp_path):
    proj = tmp_path / "proj"; proj.mkdir()
    (proj / "points.json").write_text("[]")
    (proj / "project.json").write_text(json.dumps({"id": "t", "tiles": {"a": "https://x/a/{z}/{x}/{y}", "b": "https://x/b/{z}/{x}/{y}"}}))
    out = build(str(proj), str(tmp_path / "dist"))  # no sprites -> tiles automatically
    assert sorted(os.listdir(out)) == ["index.html", "points.json", "project.json"]
    assert json.loads((tmp_path / "dist" / "project.json").read_text())["tiles"]["a"].startswith("https://")
    (proj / "sprites").mkdir()
    out = build(str(proj), str(tmp_path / "dist2"))  # sprites win, and tiles are dropped from the config
    assert "sprites" in os.listdir(out) and "tiles" not in json.loads((tmp_path / "dist2" / "project.json").read_text())
    with pytest.raises(ValueError):
        (proj / "project.json").write_text(json.dumps({"id": "t"}))
        build(str(proj), str(tmp_path / "dist3"), tiles=True)
