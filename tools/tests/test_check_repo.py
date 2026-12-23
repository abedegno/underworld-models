from pathlib import Path

import numpy as np
from PIL import Image

from check_repo import problems


def write(root, rel, data=b"x"):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return p


def png(root, rel, w, h):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.zeros((h, w, 4), np.uint8)).save(p)


def test_flags_game_files(tmp_path):
    for rel in ["DATA/PALS.DAT", "CRIT/CR00PAGE.N00", "OBJECTS.GR", "x.ark", "ASSOC.ANM"]:
        write(tmp_path, rel)
    found = problems(tmp_path)
    assert len(found) == 5
    for name in ["PALS.DAT", "CR00PAGE.N00", "OBJECTS.GR", "x.ark", "ASSOC.ANM"]:
        assert any(name in f for f in found)


def test_flags_playstation_disc_files(tmp_path):
    for rel in ["DATA/AVATAR.", "SLPS_007.42", "DATA/MOVIE/AE.STR", "SYSTEM.CNF"]:
        write(tmp_path, rel)
    assert len(problems(tmp_path)) == 4


def test_file_size_boundary(tmp_path):
    limit = 50 * 1024 * 1024
    path = write(tmp_path, "port/uw1/big.glb")
    with path.open("r+b") as stream:
        stream.truncate(limit)
        assert problems(tmp_path) == []
        stream.truncate(limit + 1)
    found = problems(tmp_path)
    assert len(found) == 1 and "big.glb" in found[0] and "50 MiB" in found[0]


def test_flags_tiny_png_outside_site(tmp_path):
    png(tmp_path, "models/obj090.png", 16, 16)
    found = problems(tmp_path)
    assert len(found) == 1 and "obj090.png" in found[0]


def test_clean_tree(tmp_path):
    write(tmp_path, "README.md", b"hello")
    write(tmp_path, "port/uw1/OBJ090.glb", b"glTF")
    png(tmp_path, "site/thumbs/uw1/OBJ090.png", 256, 256)
    assert problems(tmp_path) == []


def test_ignores_git_and_venv(tmp_path):
    write(tmp_path, ".git/objects/x.dat")
    write(tmp_path, ".venv/lib/thing.dat")
    assert problems(tmp_path) == []


def test_skips_what_git_ignores(tmp_path):
    import subprocess
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / ".gitignore").write_text("env/\n")
    write(tmp_path, "env/lib/data.dat")
    write(tmp_path, "new/PALS.DAT")   # untracked but not ignored: could be committed, so flagged
    found = problems(tmp_path)
    assert len(found) == 1 and "PALS.DAT" in found[0]


def test_flags_more_game_files(tmp_path):
    for rel in ["DATA/FONT4X5P.SYS", "UW.EXE", "SOUND/UW.AD", "SOUND/UW01.XMI", "SOUND/x.voc", "game.gog", "game.ins", "game.cue"]:
        write(tmp_path, rel)
    assert len(problems(tmp_path)) == 8


def test_flags_tiny_image_of_any_format(tmp_path):
    p = tmp_path / "sprites/obj.gif"
    p.parent.mkdir(parents=True)
    Image.fromarray(np.zeros((16, 16, 3), np.uint8)).save(p)
    q = tmp_path / "sprites/obj.dat2"   # an image whatever its name
    Image.fromarray(np.zeros((16, 16, 3), np.uint8)).save(q, "BMP")
    assert len(problems(tmp_path)) == 2


def test_small_pictures_allowed_only_in_site_sprites(tmp_path):
    png(tmp_path, "site/sprites/uw1/OBJ090.png", 16, 16)
    assert problems(tmp_path) == []
    png(tmp_path, "site/thumbs/uw1/OBJ090.png", 16, 16)
    assert len(problems(tmp_path)) == 1
