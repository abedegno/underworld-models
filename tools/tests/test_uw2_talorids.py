import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_talorids
from uwmodels import gltf, uwvc, uwvx


def test_talorid_install(tmp_path):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_talorids(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    manifest = json.loads((source / "manifest.json").read_text())
    base, _ = uwvc.read_uwvc(source / manifest["CR15"]["uwvc"])
    for key, folder, accents in [
        ("CR15", "0", [76, 74, 33]),
        ("CR15-vorz-ductosnore", "153", [88, 87, 33, 29, 27]),
        ("CR15-historian", "156", [155, 152, 33]),
    ]:
        entry = manifest[key]
        model, = entry["smooth"].values()
        dest = tmp_path / "port/uw2/CR15" / folder
        mesh = dest / "0-smooth.glb"
        assert mesh.read_bytes() == (source / model["file"]).read_bytes()
        rig = gltf.read(mesh)
        assert len(rig.json["skins"][0]["joints"]) == 240
        poses, (colour,) = uwvc.read_uwvc(source / entry["uwvc"])
        assert set(gltf.clip_names(rig)) == set(model["animations"]) == set(poses.clips) == set(base.clips)
        assert (dest / "motion.vox").read_bytes() == uwvx.tobytes(poses)
        assert sum(map(len, poses.clips.values())) == 71
        for clip, frames in poses.clips.items():
            for frame, reference in zip(frames, base.clips[clip], strict=True):
                assert np.array_equal(frame[:, :3], reference[:, :3])
        ramp, = json.loads((dest / "model-palettes.json").read_text())
        assert ramp == [list(colour[i]) for i in range(32)]
        lut = (dest / "colours.lut").read_bytes()
        assert len(lut) == 32768
        for slot, index in enumerate(accents, start=2):
            r, g, b = (round(value * 31 / 255) for value in ramp[slot])
            assert lut[r + 32 * g + 1024 * b] == index
