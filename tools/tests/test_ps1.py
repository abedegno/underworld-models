"""The PlayStation reader and its glTF export, on a small made-up disc: no data from the real one."""
import json
import math
import os
import struct
import sys
from pathlib import Path

import numpy as np
import pytest

from uwmodels import gltf, ps1, ps1gltf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import ps1 as ps1_cli  # noqa: E402  tools/ps1.py


def model_bytes():
    """Four vertices; a textured, shaded quad (0x3c), a flat triangle (0x20) and a semi-transparent flat one (0x22)."""
    verts = [(0, 0, 0), (100, 0, 0), (0, -100, 0), (100, -100, 0)]
    b = struct.pack("<I", 4) + b"".join(struct.pack("<hhhh", *v, 0) for v in verts) + struct.pack("<I", 3)
    q = bytearray(36)
    q[0:4] = bytes([0x80, 0x80, 0x80, 0x3c])
    q[4:12] = struct.pack("<4H", 0, 1, 2, 3)
    q[12:15], q[16:19], q[20:23] = bytes([0x40] * 3), bytes([0x80] * 3), bytes([0xff] * 3)
    q[24:26], q[26:28] = bytes([0, 0]), struct.pack("<H", 500 << 6)        # uv0, clut row 500
    q[28:30], q[30:32] = bytes([3, 0]), struct.pack("<H", 8 | 1 << 4 | 1 << 7)   # uv1, tpage (512, 256) 8-bit
    q[32:34], q[34:36] = bytes([0, 1]), bytes([3, 1])
    t = bytes([10, 20, 30, 0x20]) + struct.pack("<3H", 0, 1, 2) + b"\0\0"
    h = bytes([10, 20, 30, 0x22]) + struct.pack("<3H", 1, 3, 2) + b"\0\0"
    return b + bytes(q) + t + h


def anim_bytes(frames):
    """frames: [{part: (rx, ry, rz, tx, ty, tz)}], parts 0-based."""
    blocks = [struct.pack("<I", len(f)) + b"".join(struct.pack("<I6h", k + 1, *e) for k, e in f.items())
              for f in frames]
    head = 4 + 4 * (len(frames) + 1)
    offs, o = [], head
    for blk in blocks:
        offs.append(o)
        o += len(blk)
    return struct.pack("<HH", 2, len(frames) + 1) + struct.pack(f"<{len(offs) + 1}I", *offs, o) + b"".join(blocks)


def tim_bytes(x, y, w, h, pixels, clut_y, clut):
    pal = struct.pack("<IHHHH", 12 + 2 * len(clut), 0, clut_y, len(clut), 1) + struct.pack(f"<{len(clut)}H", *clut)
    img = struct.pack("<IHHHH", 12 + 2 * w * h, x, y, w, h) + np.asarray(pixels, "<u2").tobytes()
    return struct.pack("<II", 0x10, 9) + pal + img


FRAMES = [{0: (0, 0, 0, 0, 0, 0), 1: (1024, 0, 0, 0, -50, 0)}, {0: (0, 1024, 0, 10, 0, 0)}]


def make_disc():
    """A program and AVATAR. holding one creature, 0x46 on level 1, with two parts and two animations."""
    pack = struct.pack("<I3I", 2, 16, 16 + len(model_bytes()) + 4, 16 + 2 * (len(model_bytes()) + 4))
    pack += (model_bytes() + b"\0" * 4) * 2
    a0, a1 = anim_bytes(FRAMES), anim_bytes(FRAMES[:1])
    level1 = struct.pack("<II3I", 1, 2, 20, 20 + len(pack), 20 + len(pack) + len(a0)) + pack + a0 + a1
    empty = struct.pack("<II", 0, 0)
    pixels = np.zeros((128, 128), np.uint16)
    pixels[0, 0] = 1 | 2 << 8                                # texels 0..3 of row 0 use colours 1, 2, 3, 0
    pixels[0, 1] = 3
    tim = tim_bytes(512, 256, 128, 128, pixels, 500, [0, 0x001f, 0x03e0, 0x7c00] + [0] * 252)
    blobs = {ps1.SET_ENTRY: level1, **{ps1.SET_ENTRY + k: empty for k in range(1, 9)}}
    for k in range(18):
        blobs[ps1.TEXTURE_ENTRY + k] = tim
    blobs[ps1.LEVEL7_EXTRA] = tim
    for e in (ps1.BANK_TEXTURE, *ps1.BANK_TEXTURES):
        blobs[e] = tim
    item = struct.pack("<3I", 1, 12, 12 + len(model_bytes()) + 4) + model_bytes() + b"\0" * 4
    blobs[ps1.BANK_ENTRY] = struct.pack("<3I", 2, 12, 12 + len(item)) + item
    n = ps1.LEVEL7_EXTRA + 1
    avatar, offs = bytearray(4 * (n + 1)), []
    for e in range(n):
        offs.append(len(avatar))
        avatar += blobs.get(e, b"\0" * 4)
        avatar += b"\0" * (-len(avatar) % 4)
    avatar[:4 * n] = struct.pack(f"<{n}I", *offs)
    exe = bytearray(b"PS-X EXE" + b"\xff" * (ps1.OBJECT_NUMBERS - ps1.LOAD_ADDRESS + 0x800 + 0x80))
    for lev in range(9):
        for i in range(64):
            o = ps1.CREATURE_TABLES - ps1.LOAD_ADDRESS + 0x800 + 0x380 * lev + 14 * i
            exe[o:o + 14] = struct.pack("<BBHh", 0, 0, 0, -1) + b"\xff" * 8
    o = ps1.CREATURE_TABLES - ps1.LOAD_ADDRESS + 0x800 + 14 * 6
    exe[o:o + 14] = struct.pack("<BBHh", 0, 0, 0, 0) + bytes([0, 255, 255, 255, 255, 1, 255, 255])
    return bytes(exe), bytes(avatar)


def test_reads_primitives():
    m = ps1.read_model(model_bytes(), 0)
    assert m.verts.tolist() == [[0, 0, 0], [100, 0, 0], [0, -100, 0], [100, -100, 0]]
    q, t, h = m.prims
    assert q.idx == (0, 1, 2, 3) and q.uv == [(0, 0), (3, 0), (0, 1), (3, 1)]
    assert q.clut == 500 << 6 and q.tpage == 8 | 1 << 4 | 1 << 7
    assert q.colours == [(0x80,) * 3, (0x40,) * 3, (0x80,) * 3, (0xff,) * 3]
    assert q.triangles() == [(0, 1, 2), (1, 3, 2)]
    assert t.uv is None and t.colours == [(10, 20, 30)] * 3 and not t.semi_transparent
    assert h.semi_transparent and h.idx == (1, 3, 2)


def test_refuses_unknown_primitive():
    d = bytearray(model_bytes())
    d[4 + 32 + 4 + 3] = 0x40
    with pytest.raises(ps1.DiscError):
        ps1.read_model(bytes(d), 0)


def test_reads_animation():
    assert ps1.read_animation(anim_bytes(FRAMES), 0) == FRAMES


def test_rotation_is_rx_ry_rz():
    def axis(i, a):
        c, s = math.cos(a), math.sin(a)
        m = np.eye(3)
        j, k = [(1, 2), (0, 2), (0, 1)][i]
        m[j, j], m[j, k], m[k, j], m[k, k] = c, -s, s, c
        if i == 1:
            m[0, 2], m[2, 0] = s, -s
        return m
    rx, ry, rz = 300, -700, 1500
    want = axis(0, rx * math.tau / 4096) @ axis(1, ry * math.tau / 4096) @ axis(2, rz * math.tau / 4096)
    assert np.allclose(ps1.rotation(rx, ry, rz), want)
    x, y, z, w = ps1.quaternion(want)
    back = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    assert np.allclose(back, want)


def test_vram_texels_and_colours():
    vr = ps1.Vram()
    vr.load_tim(tim_bytes(512, 256, 2, 1, [1 | 2 << 8, 3], 500, [0, 0x001f, 0x03e0, 0x7c00]))
    tpage = 8 | 1 << 4 | 1 << 7
    got = vr.texels(tpage, 500 << 6, np.arange(4), np.zeros(4, int))
    assert got.tolist() == [0x001f, 0x03e0, 0x7c00, 0]
    c = ps1.rgba(got)
    assert c.tolist() == [[255, 0, 0, 255], [0, 255, 0, 255], [0, 0, 255, 255], [0, 0, 0, 0]]
    vr.words[0, 0] = 0x4321                                  # 4-bit: four texels per word, low nibble first
    vr.words[500, 0:5] = [0, 11, 12, 13, 14]
    assert vr.texels(0, 500 << 6, np.arange(4), np.zeros(4, int)).tolist() == [11, 12, 13, 14]


def test_disc_reads_the_creature():
    disc = ps1.Disc(*make_disc())
    [cr] = disc.creatures(1)
    assert (cr.id, cr.pack, len(cr.parts)) == (0x46, 0, 2)
    assert list(cr.anims) == ["combat idle", "idle"] and cr.anims["combat idle"] == FRAMES
    assert disc.creatures(2) == []


def test_glb_structure():
    disc = ps1.Disc(*make_disc())
    [cr] = disc.creatures(1)
    g = gltf.Glb(*_split(ps1gltf.creature_glb(cr, disc.vram(1), fps=4, extras={"levels": [1]})))
    j = g.json
    root = j["nodes"][0]
    assert root["rotation"] == [1.0, 0.0, 0.0, 0.0] and root["scale"][0] == pytest.approx(0.01)
    assert root["extras"] == {"levels": [1]} and len(root["children"]) == 2
    assert j["extensionsUsed"] == ["KHR_materials_unlit"]
    assert [a["name"] for a in j["animations"]] == ["combat idle", "idle"]
    tex = gltf.texture(g)
    assert tex.shape == (2, 4, 3) and tex[0, :3].tolist() == [[255, 0, 0], [0, 255, 0], [0, 0, 255]]
    combat = j["animations"][0]
    times = gltf.accessor(g, combat["samplers"][0]["input"]).ravel()
    assert times.tolist() == [0, 0.25, 0.5]                  # two frames and the last held once more
    assert {s["interpolation"] for s in combat["samplers"]} == {"STEP"}
    scale = [c for c in combat["channels"] if c["target"]["path"] == "scale"]
    assert [c["target"]["node"] for c in scale] == [2]       # part 2 is left out of frame 2
    assert gltf.accessor(g, combat["samplers"][scale[0]["sampler"]]["output"])[:, 0].tolist() == [1, 0, 0]
    prims = j["meshes"][0]["primitives"]
    mats = [j["materials"][p["material"]]["name"] for p in prims]
    assert sorted(mats) == ["flat", "flat_half", "tex"]
    flat = prims[mats.index("flat")]
    col = gltf.accessor(g, flat["attributes"]["COLOR_0"])
    assert col.shape == (3, 4) and col[0, 3] == 1.0
    assert gltf.accessor(g, prims[mats.index("flat_half")]["attributes"]["COLOR_0"])[0, 3] == 0.5
    uv = gltf.accessor(g, prims[mats.index("tex")]["attributes"]["TEXCOORD_0"])
    assert uv.min() == 0 and uv[:, 0].max() == pytest.approx(0.75) and uv[:, 1].max() == pytest.approx(0.5)


def _split(data):
    n = struct.unpack("<I", data[12:16])[0]
    j = json.loads(data[20:20 + n])
    return j, data[28 + n:28 + n + j["buffers"][0]["byteLength"]]


def test_cli_export(tmp_path):
    exe, avatar = make_disc()
    (tmp_path / "disc/DATA").mkdir(parents=True)
    (tmp_path / "disc/SLPS_007.42").write_bytes(exe)
    (tmp_path / "disc/DATA/AVATAR.").write_bytes(avatar)
    ps1_cli.main(["gltf", str(tmp_path / "disc"), str(tmp_path / "out")])
    index = json.loads((tmp_path / "out/index.json").read_text())
    assert [e["file"] for e in index] == ["46-creature.glb", "objects/model00.glb"] and index[0]["levels"] == [1]
    assert index[1]["object_ids"] == []                      # the made-up program's tables are empty
    assert gltf.read(tmp_path / "out/46-creature.glb").json["nodes"][0]["extras"]["object_id"] == 0x46
    ps1_cli.main(["dump", str(tmp_path / "disc"), "1", "0x46", str(tmp_path / "c.json")])
    d = json.loads((tmp_path / "c.json").read_text())
    assert d["anims"]["combat idle"][0] == [[1, 0, 0, 0, 0, 0, 0], [2, 1024, 0, 0, 0, -50, 0]]
    assert d["parts"][0]["tris"] == [[0, 1, 2], [1, 3, 2], [0, 1, 2], [1, 3, 2]]


@pytest.mark.skipif(not os.environ.get("UWMODELS_PS1"), reason="needs UWMODELS_PS1, your PlayStation disc's track 1")
def test_real_disc():
    disc = ps1.Disc.open(os.environ["UWMODELS_PS1"])
    counts = [len(disc.creatures(lev)) for lev in range(1, 10)]
    assert counts == [19, 15, 30, 27, 18, 25, 26, 19, 14]
    assert len(disc.bank()) == 12
    users = disc.bank_objects()
    assert users[5] == [0x15b] and users[9] == [0x12, 0x151, 0x152] and users[11] == [0x11]
    vr = disc.bank_vram()
    assert (vr.words[492] == vr.words[484]).all() and vr.words[496].any()


def test_port_clips():
    f = [{0: (0, 0, 0, 0, 0, 0)}]
    slots = {"combat idle": f * 2, "bash": f, "slash": f, "stab": f, "death": f}
    clips = ps1.port_clips(slots)
    assert list(clips) == ["idle", "idle_combat", "walking", "attack_bash", "attack_slash", "attack_stab", "death"]
    assert len(clips["idle"]) == 1 and len(clips["idle_combat"]) == 3
    assert "attack_secondary" in ps1.port_clips({**slots, "ranged": f})


def test_skin_tool(tmp_path):
    import ps1skin
    from helpers import quad
    gltf.write(quad(np.zeros((4, 4, 3), np.uint8)), tmp_path / "mesh.glb")
    f = [[1, 0, 0, 0, 0, 0, 0], [2, 0, 0, 0, 0, -50, 0]]
    part = {"verts": [[-50, 0, -10], [50, 0, 10], [0, -100, 0]], "tris": [[0, 1, 2]]}
    clip = [f, [[1, 0, 512, 0, 0, 0, 0], [2, 0, 0, 0, 0, -50, 0]]]
    slots = {"combat idle": clip, "bash": clip, "slash": clip, "stab": clip, "death": clip}
    (tmp_path / "c.json").write_text(json.dumps({"parts": [part, part], "anims": slots}))
    ps1skin.main([str(tmp_path / "mesh.glb"), str(tmp_path / "c.json"), str(tmp_path / "out.glb"), "1.0"])
    g = gltf.read(tmp_path / "out.glb")
    assert gltf.clip_names(g)[:2] == ["idle", "idle_combat"]
    assert len(g.json["skins"][0]["joints"]) == 2
    w = gltf.accessor(g, g.json["meshes"][0]["primitives"][0]["attributes"]["WEIGHTS_0"])
    assert np.allclose(w.sum(1), 1)


def test_bank_vram_copies_palettes():
    exe, avatar = make_disc()
    disc = ps1.Disc(exe, avatar)
    tims = {e: tim_bytes(0, 0, 1, 1, [0], row, [row] * 256) for e, row in ((0x03, 484), (0x14, 496), (0x15, 488),
                                                                             (0x16, 490), (0x17, 485), (0x18, 486))}
    disc.avatar = bytearray(avatar) + b"".join(tims.values())
    o = len(avatar)
    for e, t in tims.items():
        disc.entries[e] = o
        o += len(t)
    disc.avatar = bytes(disc.avatar)
    vr = disc.bank_vram()
    assert [int(vr.words[r, 5]) for r in (491, 492, 495, 496)] == [488, 484, 490, 496]


def test_object_glb_has_no_clips():
    parts = [ps1.read_model(model_bytes(), 0)]
    g = gltf.Glb(*_split(ps1gltf.object_glb(5, parts, ps1.Vram(), "barrel", {"object_ids": [0x15b]})))
    assert "animations" not in g.json
    assert g.json["nodes"][1]["scale"] == [1.0, 1.0, 1.0] and g.json["nodes"][0]["name"] == "barrel"
