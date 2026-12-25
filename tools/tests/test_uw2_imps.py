import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_imps
from uwmodels import gltf, uwvc, uwvx


def test_cr04_install(tmp_path):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_imps(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    dest = tmp_path / "port/uw2/CR04"
    manifest = json.loads((source / "manifest.json").read_text())
    for key, folders in [("CR04", ["0", "1"]), ("CR04-listener", ["145"])]:
        entry = manifest[key]
        poses, palettes = uwvc.read_uwvc(source / entry["uwvc"])
        assert sum(map(len, poses.clips.values())) == 141
        for folder, model, palette in zip(folders, entry["smooth"].values(), palettes, strict=True):
            path = dest / folder
            glb = path / "0-smooth.glb"
            assert glb.read_bytes() == (source / model["file"]).read_bytes()
            rig = gltf.read(glb)
            assert len(rig.json["skins"][0]["joints"]) == 93
            assert set(gltf.clip_names(rig)) == set(poses.clips) == set(model["animations"])
            assert (path / "motion.vox").read_bytes() == uwvx.tobytes(poses)
            ramp, = json.loads((path / "model-palettes.json").read_text())
            assert ramp == [list(palette[i]) for i in range(32)]
            assert (len(set(ramp[8])) == 1) == (folder == "1")
            assert len((path / "colours.lut").read_bytes()) == 32768
    assert (dest / "0/motion.vox").read_bytes() != (dest / "145/motion.vox").read_bytes()
