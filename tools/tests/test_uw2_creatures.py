import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_lethe, install_small_creatures
from uwmodels import gltf, uwvc, uwvx


ROOT = Path(__file__).resolve().parents[2]


def test_creature_install(tmp_path):
    (tmp_path / "models").symlink_to(ROOT / "models", target_is_directory=True)
    crit = tmp_path / "crit"
    crit.mkdir()
    palette = np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1)
    for body in ("cr00", "cr01", "cr02"):
        (crit / (body + ".00")).write_bytes(bytes(range(96)))
    install_small_creatures(tmp_path, palette, tmp_path)
    install_lethe(tmp_path, palette)
    root = tmp_path / "models/uw2"
    manifest = json.loads((root / "manifest.json").read_text())
    for key, slots in [("CR00", "012"), ("CR01", "01"), ("CR02", "01"), ("CR36-lethe", ["29"])]:
        entry = manifest[key]
        motion, ramps = uwvc.read_uwvc(root / entry["uwvc"])
        for slot, mesh, ramp in zip(slots, entry["smooth"].values(), ramps, strict=True):
            dest = tmp_path / "port/uw2" / key[:4] / slot
            assert (dest / "0-smooth.glb").read_bytes() == (root / mesh["file"]).read_bytes()
            assert (dest / "motion.vox").read_bytes() == uwvx.tobytes(motion)
            assert len((dest / "colours.lut").read_bytes()) == 32768
            colours, = json.loads((dest / "model-palettes.json").read_text())
            assert colours == [list(ramp[i]) for i in range(35 if slot == "29" else 32)]


def test_void_models():
    for folder in ("", "hound", "mouth", "fish", "bare", "eye"):
        dest = ROOT / "port/uw2/CR37" / folder
        assert gltf.read(dest / "0-smooth.glb").json["meshes"]
        colours, = json.loads((dest / "model-palettes.json").read_text())
        motion = uwvx.read(dest / "motion.vox")
        assert len(motion.clips) == (1 if folder else 2)
        for frames in motion.clips.values():
            assert all(frame[:, 3].max() < len(colours) for frame in frames)
