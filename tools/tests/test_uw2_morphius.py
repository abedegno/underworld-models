import json
from pathlib import Path

import numpy as np

from uw2_fighter_palette import install_morphius
from uwmodels import uwvc, uwvx


def test_morphius_install(tmp_path):
    source = Path(__file__).resolve().parents[2] / "models/uw2"
    (tmp_path / "models").mkdir()
    (tmp_path / "models/uw2").symlink_to(source, target_is_directory=True)
    install_morphius(tmp_path, np.arange(256, dtype=np.uint8)[:, None].repeat(3, axis=1))
    folder = tmp_path / "port/uw2/CR05/30"
    manifest = json.loads((source / "manifest.json").read_text())
    assert {"CR05-liche", "CR05-skeleton", "CR05-morphius"} <= manifest.keys()
    entry = manifest["CR05-morphius"]
    smooth = entry["smooth"]["Morphius"]
    assert (folder / "0-smooth.glb").read_bytes() == (source / smooth["file"]).read_bytes()
    model, colours = uwvc.read_uwvc(source / entry["uwvc"])
    assert (folder / "motion.vox").read_bytes() == uwvx.tobytes(model)
    assert set(model.clips) == set(smooth["animations"])
    for name, frames in model.clips.items():
        assert len(frames) == (4 if name == "idle" else 6)
        for frame in frames:
            assert len(frame) <= 50000
            assert np.count_nonzero(frame[:, 3] == 31) == 2
    assert json.loads((folder / "model-palettes.json").read_text()) == [
        [list(colours[0][i]) for i in range(32)]
    ]
    lut = (folder / "colours.lut").read_bytes()
    assert len(lut) == 32768 and 0 < min(lut) <= max(lut) < 240
