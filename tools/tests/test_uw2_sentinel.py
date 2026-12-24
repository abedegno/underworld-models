import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_sentinel
from uwmodels import uwvc, uwvx


def test_sentinel_install(tmp_path):
    key = "CR22-sentinel-868"
    name = "Sentinel 868"
    identity = "74"
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_sentinel(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    folder = tmp_path / "port/uw2/CR22" / identity
    manifest = json.loads((source / "manifest.json").read_text())
    assert {"CR22", key} <= manifest.keys()
    entry = manifest[key]
    smooth = entry["smooth"][name]
    assert (folder / "0-smooth.glb").read_bytes() == (source / smooth["file"]).read_bytes()
    model, colours = uwvc.read_uwvc(source / entry["uwvc"])
    assert (folder / "motion.vox").read_bytes() == uwvx.tobytes(model)
    assert set(model.clips) == set(smooth["animations"])
    assert len(model.clips) == 8
    for action, frames in model.clips.items():
        assert len(frames) == 4
        for frame in frames:
            assert 0 < len(frame) <= 50000
            assert frame[:, 3].max() < 32
            assert np.any(frame[:, 3] == 5) == (action == "idle_combat")
            assert np.any(frame[:, 3] == 15) == (action not in ("death", "idle_combat"))
        if action.startswith("attack_"):
            for actual, punch in zip(frames, model.clips["attack_bash"]):
                np.testing.assert_array_equal(actual, punch)
    first, *_, last = model.clips["death"]
    assert np.ptp(last[:, 1]) < np.ptp(first[:, 1]) / 4
    assert json.loads((folder / "model-palettes.json").read_text()) == [
        [list(colours[0][i]) for i in range(32)]
    ]
    lut = (folder / "colours.lut").read_bytes()
    assert len(lut) == 32768 and 0 < min(lut) <= max(lut) < 240


def test_sentinel_rig():
    from uwmodels import gltf

    asset = Path(__file__).resolve().parents[2] / "models/uw2/editable/CR22-sentinel-868.glb"
    model = gltf.read(asset)
    skin = model.json["skins"][0]
    names = [model.json["nodes"][i]["name"] for i in skin["joints"]]
    assert sum(name.startswith("Rubble.") for name in names) == 104
    attributes = model.json["meshes"][0]["primitives"][0]["attributes"]
    joints = gltf.accessor(model, attributes["JOINTS_0"])
    weights = gltf.accessor(model, attributes["WEIGHTS_0"])
    for side in ("R", "L"):
        fist = names.index("Fist." + side)
        elbow = names.index("Elbow." + side)
        mask = ((joints == fist) & (weights > 0)).any(axis=1)
        assert mask.any()
        assert set(joints[mask][weights[mask] > 0]) <= {fist, elbow}
