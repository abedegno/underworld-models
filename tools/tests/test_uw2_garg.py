import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_garg
from uwmodels import uwvc, uwvx


def test_garg_install(tmp_path):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_garg(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    folder = tmp_path / "port/uw2/CR20/4"
    manifest = json.loads((source / "manifest.json").read_text())
    assert {"CR20", "CR20-garg"} <= manifest.keys()
    entry = manifest["CR20-garg"]
    smooth = entry["smooth"]["Garg"]
    assert (folder / "0-smooth.glb").read_bytes() == (source / smooth["file"]).read_bytes()
    model, colours = uwvc.read_uwvc(source / entry["uwvc"])
    assert (folder / "motion.vox").read_bytes() == uwvx.tobytes(model)
    assert set(model.clips) == set(smooth["animations"])
    for name, frames in model.clips.items():
        assert len(frames) == (5 if name in ("attack_bash", "attack_slash") else 6)
        for i, frame in enumerate(frames):
            assert len(frame) <= 50000
            held = name in ("attack_stab", "attack_secondary") and i in (1, 2)
            assert np.any(frame[:, 3] == 32) == held
    assert json.loads((folder / "model-palettes.json").read_text()) == [
        [list(colours[0][i]) for i in range(35)]
    ]
    lut = (folder / "colours.lut").read_bytes()
    assert len(lut) == 32768 and 0 < min(lut) <= max(lut) < 240


def test_garg_thumb_weights():
    from uwmodels import gltf

    asset = Path(__file__).resolve().parents[2] / "models/uw2/editable/CR20-garg.glb"
    model = gltf.read(asset)
    skin = model.json["skins"][0]
    names = [model.json["nodes"][i]["name"] for i in skin["joints"]]
    attributes = model.json["meshes"][0]["primitives"][0]["attributes"]
    joints = gltf.accessor(model, attributes["JOINTS_0"])
    weights = gltf.accessor(model, attributes["WEIGHTS_0"])
    for thumb in ("Thumb.L", "Thumb.R"):
        assert np.any((joints == names.index(thumb)) & (weights > 0.5))
