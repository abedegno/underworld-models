import gzip
import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_goblins
from uwmodels import uwvc, uwvx


def test_goblin_installer(tmp_path):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    palette = np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1)
    install_goblins(tmp_path, palette)
    manifest = json.loads((source / "manifest.json").read_text())
    for body, lengths in [("CR06", [4, 6, 4, 7, 7, 7, 7, 6]), ("CR07", [4, 6, 4, 7, 6, 6, 6, 6])]:
        folder = tmp_path / "port/uw2" / body / "0"
        entry = manifest[body]
        mesh = source / next(iter(entry["smooth"].values()))["file"]
        expected = gzip.decompress(mesh.read_bytes()) if mesh.suffix == ".gz" else mesh.read_bytes()
        assert (folder / "0-smooth.glb").read_bytes() == expected
        model, colours = uwvc.read_uwvc(source / entry["uwvc"])
        assert (folder / "motion.vox").read_bytes() == uwvx.tobytes(model)
        assert [len(clip) for clip in model.clips.values()] == lengths
        assert json.loads((folder / "model-palettes.json").read_text()) == [
            [list(colours[0][i]) for i in range(32)]
        ]
        lut = (folder / "colours.lut").read_bytes()
        assert len(lut) == 32768 and 0 < min(lut) <= max(lut) < 249
