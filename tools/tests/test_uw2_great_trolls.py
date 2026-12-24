import json
from pathlib import Path

import numpy as np
import pytest

from uw2_fighter_palette import install_great_trolls
from uwmodels import uwvc, uwvx


@pytest.mark.parametrize("name,identity", [("Garg", "4"), ("Blog", "101"), ("Rawstag", "86")])
def test_troll_install(tmp_path, name, identity):
    key = "CR20-" + name.lower()
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_great_trolls(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    folder = tmp_path / "port/uw2/CR20" / identity
    manifest = json.loads((source / "manifest.json").read_text())
    assert {"CR20", key} <= manifest.keys()
    entry = manifest[key]
    smooth = entry["smooth"][name]
    assert (folder / "0-smooth.glb").read_bytes() == (source / smooth["file"]).read_bytes()
    model, colours = uwvc.read_uwvc(source / entry["uwvc"])
    assert (folder / "motion.vox").read_bytes() == uwvx.tobytes(model)
    assert set(model.clips) == set(smooth["animations"])
    if name == "Rawstag":
        iris = next(i for i, rgb in colours[0].items() if tuple(rgb) == (169, 65, 216))
        for frames in model.clips.values():
            for frame in frames:
                assert np.count_nonzero(frame[:, 3] == iris) == 2
    for clip, frames in model.clips.items():
        assert len(frames) == (5 if clip in ("attack_bash", "attack_slash") else 6)
        for i, frame in enumerate(frames):
            assert len(frame) <= 50000
            held = clip in ("attack_stab", "attack_secondary") and i in (1, 2)
            assert np.any(frame[:, 3] == 32) == held
    assert json.loads((folder / "model-palettes.json").read_text()) == [
        [list(colours[0][i]) for i in range(35)]
    ]
    lut = (folder / "colours.lut").read_bytes()
    assert len(lut) == 32768 and 0 < min(lut) <= max(lut) < 240


@pytest.mark.parametrize("slug", ["garg", "blog", "rawstag"])
def test_troll_thumb_weights(slug):
    from uwmodels import gltf

    asset = Path(__file__).resolve().parents[2] / f"models/uw2/editable/CR20-{slug}.glb"
    model = gltf.read(asset)
    skin = model.json["skins"][0]
    names = [model.json["nodes"][i]["name"] for i in skin["joints"]]
    attributes = model.json["meshes"][0]["primitives"][0]["attributes"]
    joints = gltf.accessor(model, attributes["JOINTS_0"])
    weights = gltf.accessor(model, attributes["WEIGHTS_0"])
    for thumb in ("Thumb.L", "Thumb.R"):
        assert np.any((joints == names.index(thumb)) & (weights > 0.5))
