import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_felines
from uwmodels import gltf, uwvc, uwvx


def test_feline_install(tmp_path):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_felines(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    manifest = json.loads((source / "manifest.json").read_text())
    entry = manifest["CR12"]
    motion, colours = uwvc.read_uwvc(source / entry["uwvc"])
    assert len(colours) == 2
    assert list(entry["smooth"]) == ["snow cat", "trilkhun"]
    for slot, model in enumerate(entry["smooth"].values()):
        dest = tmp_path / "port/uw2/CR12" / str(slot)
        mesh = dest / "0-smooth.glb"
        assert mesh.read_bytes() == (source / model["file"]).read_bytes()
        rig = gltf.read(mesh)
        assert len(rig.json["skins"][0]["joints"]) == 29
        assert set(gltf.clip_names(rig)) == set(model["animations"]) == set(motion.clips)
        assert (dest / "motion.vox").read_bytes() == uwvx.tobytes(motion)
        assert len((dest / "colours.lut").read_bytes()) == 32768
        ramp, = json.loads((dest / "model-palettes.json").read_text())
        assert ramp == [list(colours[slot][i]) for i in range(32)]
        _, green, blue = ramp[8]
        assert (blue > green) if slot == 0 else (green > blue)

    base = gltf.read(source / entry["smooth"]["trilkhun"]["file"])
    for name, folder in [("Blackie", "53"), ("Josie", "54"), ("Beauty", "55")]:
        variant = manifest["CR12-" + name.lower()]
        dest = tmp_path / "port/uw2/CR12" / folder
        mesh = dest / "0-smooth.glb"
        assert mesh.read_bytes() == (source / variant["smooth"][name]["file"]).read_bytes()
        assert gltf.read(mesh).json["animations"] == base.json["animations"]
        poses, (colour,) = uwvc.read_uwvc(source / variant["uwvc"])
        assert (dest / "motion.vox").read_bytes() == uwvx.tobytes(poses)
        assert set(poses.clips) == set(motion.clips)
        assert json.loads((dest / "model-palettes.json").read_text()) == [[list(colour[i]) for i in range(32)]]
        assert (dest / "colours.lut").read_bytes() == (dest.parent / "1/colours.lut").read_bytes()
