import json
from pathlib import Path

import numpy as np
import pytest

from uw2_fighter_palette import install_named_goblins
from uwmodels import uwvc, uwvx


@pytest.mark.parametrize("key,name,identity", [
    ("CR06-milenus", "Milenus", "16"),
    ("CR06-dripper", "The Dripper", "146"),
    ("CR06-rogwump", "Rogwump", "147"),
    ("CR07-borne", "Borne", "3"),
    ("CR07-freemis", "Freemis", "11"),
    ("CR07-janar", "Janar", "17"),
])
def test_named_goblin_install(tmp_path, key, name, identity):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_named_goblins(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    body = key.split("-")[0]
    folder = tmp_path / "port/uw2" / body / identity
    manifest = json.loads((source / "manifest.json").read_text())
    assert {body, key} <= manifest.keys()
    entry = manifest[key]
    smooth = entry["smooth"][name]
    assert (folder / "0-smooth.glb").read_bytes() == (source / smooth["file"]).read_bytes()
    model, colours = uwvc.read_uwvc(source / entry["uwvc"])
    assert (folder / "motion.vox").read_bytes() == uwvx.tobytes(model)
    assert set(model.clips) == set(smooth["animations"])
    assert len(model.clips) == 8
    strike_length = 6 if body == "CR07" else 7
    for action, frames in model.clips.items():
        assert len(frames) == {"idle": 4, "walking": 6, "idle_combat": 4, "death": 6, "attack_bash": 7}.get(action, strike_length)
        for frame in frames:
            assert 0 < len(frame) <= 50000
            assert frame[:, 3].max() < 32
        if action in ("attack_slash", "attack_stab", "attack_secondary"):
            reference = "attack_slash" if body == "CR07" else "attack_bash"
            for actual, strike in zip(frames, model.clips[reference]):
                np.testing.assert_array_equal(actual, strike)
    assert json.loads((folder / "model-palettes.json").read_text()) == [
        [list(colours[0][i]) for i in range(32)]
    ]
    lut = (folder / "colours.lut").read_bytes()
    assert len(lut) == 32768 and 0 < min(lut) <= max(lut) < 240


@pytest.mark.parametrize("key", ["CR06-milenus", "CR06-dripper", "CR06-rogwump", "CR07-borne", "CR07-freemis", "CR07-janar"])
def test_named_goblin_rig(key):
    from uwmodels import gltf

    asset = Path(__file__).resolve().parents[2] / f"models/uw2/editable/{key}.glb"
    model = gltf.read(asset)
    skin = model.json["skins"][0]
    names = [model.json["nodes"][i]["name"] for i in skin["joints"]]
    armoured = key.startswith("CR07-")
    assert len(names) == (29 if armoured else 28)
    meshes = {mesh["name"]: mesh for mesh in model.json["meshes"]}
    parts = ["Blade", "Guard", "Pommel"] if armoured else ["Club", "Band0", "Band1"]
    parts += ["Grip"] + [f"Wrap{i}" for i in range(9)]
    if armoured:
        assert {"Mail", "Boot.L", "Boot.R"} <= meshes.keys()
        parts.append("Cap")
    for part in parts:
        attributes = meshes[part]["primitives"][0]["attributes"]
        joints = gltf.accessor(model, attributes["JOINTS_0"])
        weights = gltf.accessor(model, attributes["WEIGHTS_0"])
        assert np.all(joints[weights > 0] == names.index("Helmet" if part == "Cap" else "Hand.R"))
