"""Reads the creature models, animations and textures of the PlayStation Ultima Underworld from your own disc.

The format is described in docs/ps1.md. Nothing here holds data from the disc: every number below is a layout or an
address in the program, and the data is read from the disc image you give.
"""
import math
import struct
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

EXE_NAME = "SLPS_007.42"
LOAD_ADDRESS = 0x80010000             # the program loads here, from file offset 0x800
CREATURE_TABLES = 0x800ab890          # nine tables of 64 records of 14 bytes, one table per level
SET_ENTRY = 0x3e                      # AVATAR. entry of level 1's creature set; level n+1 is 0x3e + n
TEXTURE_ENTRY = 0x47                  # level n+1's two creature textures are entries 0x47 + 2n and 0x48 + 2n
LEVEL7_EXTRA = 0x59                   # one more creature texture, loaded on level 7 only
BANK_ENTRY = 0x19                     # the static object model bank
BANK_TEXTURE = 0x03                   # the bank's main texture, loaded by 0x8005c96c
BANK_TEXTURES = range(0x14, 0x19)     # five more textures, loaded by 0x8004ca44 just before the bank
BANK_PALETTE_COPIES = ((0x15, 491), (0x03, 492), (0x16, 495))   # 0x8004ca44 copies these TIMs' palettes to rows
OBJECT_NUMBERS = 0x800af4dc           # s16 per type 2 object, indexed by (id & 0x3f) - 16
NUMBER_MODELS = 0x800af48c            # byte per number: the bank model, or 0xff for none
DRAWN_IN_CODE = {2, 10, 16, 17, 18, 23}   # numbers that go to drawers of their own (bridge, pillar, ...)
SLOTS = ["combat idle", "bash", "slash", "stab", "ranged", "idle", "unused", "death"]

# Primitive layouts by GPU code with bits 0 (raw texture) and 1 (semi-transparent) cleared: the packet size, the
# number of vertices, the byte offsets of each vertex's colour, and of each vertex's u,v, then the clut and tpage.
PRIMS = {
    0x3c: (36, 4, (0, 12, 16, 20), (24, 28, 32, 34), 26, 30),   # textured, shaded quad
    0x34: (28, 3, (0, 12, 16), (20, 24, 10), 22, 26),           # textured, shaded triangle
    0x2c: (24, 4, (0,), (12, 16, 20, 22), 14, 18),              # textured quad
    0x24: (20, 3, (0,), (12, 16, 10), 14, 18),                  # textured triangle
    0x38: (24, 4, (0, 12, 16, 20), None, None, None),           # shaded quad
    0x30: (20, 3, (0, 12, 16), None, None, None),               # shaded triangle
    0x28: (12, 4, (0,), None, None, None),                      # flat quad
    0x20: (12, 3, (0,), None, None, None),                      # flat triangle
}


class DiscError(Exception):
    pass


def _u32(d, o):
    return struct.unpack_from("<I", d, o)[0]


# --- the disc -----------------------------------------------------------------------------------------------------

def read_disc(path) -> tuple[bytes, bytes]:
    """The program and DATA/AVATAR. from a disc image: track 1 as a raw .bin (2352-byte sectors), a 2048-byte .iso,
    or a folder the files were copied into."""
    p = Path(path)
    if p.is_dir():
        def find(*parts):
            q = p
            for part in parts:
                hit = [c for c in q.iterdir() if c.name.upper() == part] if q.is_dir() else []
                if not hit:
                    raise DiscError(f"{p}: no {'/'.join(parts)}")
                q = hit[0]
            return q.read_bytes()
        return find(EXE_NAME), find("DATA", "AVATAR.")
    with open(p, "rb") as f:
        f.seek(16 * 2352 + 24)
        raw = f.read(6)[1:6] == b"CD001"
        f.seek(16 * 2048)
        iso = f.read(6)[1:6] == b"CD001"
        if not raw and not iso:
            raise DiscError(f"{p}: not a PlayStation data track (no ISO 9660 volume)")
        size, skip = (2352, 24) if raw else (2048, 0)

        def sectors(lba, n):
            out = bytearray()
            for i in range(n):
                f.seek((lba + i) * size + skip)
                out += f.read(2048)
            return bytes(out)

        def read(lba, length):
            return sectors(lba, (length + 2047) // 2048)[:length]

        pvd = sectors(16, 1)
        root = pvd[156:190]

        def lookup(record, names):
            data = read(_u32(record, 2), _u32(record, 10))
            i = 0
            while i < len(data):
                n = data[i]
                if n == 0:
                    i = (i // 2048 + 1) * 2048
                    continue
                r = data[i:i + n]
                i += n
                name = r[33:33 + r[32]].decode("ascii", "replace").split(";")[0].upper()
                if name == names[0]:
                    return lookup(r, names[1:]) if len(names) > 1 else read(_u32(r, 2), _u32(r, 10))
            raise DiscError(f"{p}: no {'/'.join(names)} on the disc")
        return lookup(root, [EXE_NAME]), lookup(root, ["DATA", "AVATAR."])


# --- the models ---------------------------------------------------------------------------------------------------

@dataclass
class Prim:
    """One polygon: its vertex indices, a colour per vertex (0x80 is 1.0 on a textured polygon), and for a textured
    one its u,v per vertex, clut and tpage. Quads are in the GPU's order 0, 1, 2, 3."""
    code: int
    idx: tuple
    colours: list
    uv: list = None
    clut: int = None
    tpage: int = None

    @property
    def semi_transparent(self):
        return bool(self.code & 2)

    @property
    def raw_texture(self):
        return bool(self.code & 1)

    def triangles(self):
        return [(0, 1, 2), (1, 3, 2)] if len(self.idx) == 4 else [(0, 1, 2)]


@dataclass
class Model:
    verts: np.ndarray                 # (n, 3) int, the PlayStation's axes: y down, a creature faces -z
    prims: list


def read_model(d: bytes, at: int) -> Model:
    n = _u32(d, at)
    if n > 256:
        raise DiscError(f"model at {at:#x}: {n} vertices, more than the drawer's 256")
    v = np.frombuffer(d, "<i2", n * 4, at + 4).reshape(n, 4)[:, :3].astype(int)
    q = at + 4 + 8 * n
    m = _u32(d, q)
    q += 4
    prims = []
    for _ in range(m):
        code = d[q + 3]
        layout = PRIMS.get(code & 0xfc)
        if layout is None:
            raise DiscError(f"model at {at:#x}: unknown primitive code {code:#x} at {q:#x}")
        size, nv, cols, uvs, clut, tpage = layout
        idx = struct.unpack_from(f"<{nv}H", d, q + 4)
        if max(idx) >= n:
            raise DiscError(f"model at {at:#x}: vertex {max(idx)} of {n}")
        colours = [tuple(d[q + o:q + o + 3]) for o in cols]
        if len(colours) == 1:
            colours = colours * nv
        p = Prim(code, idx, colours)
        if uvs:
            p.uv = [(d[q + o], d[q + o + 1]) for o in uvs]
            p.clut, p.tpage = struct.unpack_from("<H", d, q + clut)[0], struct.unpack_from("<H", d, q + tpage)[0]
        prims.append(p)
        q += size
    return Model(v, prims)


def read_pack(d: bytes, at: int) -> list:
    """A part pack: one model per rigid part."""
    n = _u32(d, at)
    offs = struct.unpack_from(f"<{n + 1}I", d, at + 4)
    return [read_model(d, at + offs[k]) for k in range(n)]


def read_animation(d: bytes, at: int) -> list:
    """The frames of one animation. Each frame maps a part (0-based) to its (rx, ry, rz, tx, ty, tz), absolute, with
    4096 a full turn. A frame may leave parts out; the game does not draw them."""
    kind, n = struct.unpack_from("<HH", d, at)
    if kind != 2:
        raise DiscError(f"animation at {at:#x}: kind {kind}, not 2")
    offs = struct.unpack_from(f"<{n}I", d, at + 4)
    frames = []
    for f in range(n - 1):
        fp = at + (offs[f] & ~3)
        frames.append({e[0] - 1: tuple(e[1:]) for e in
                       (struct.unpack_from("<I6h", d, fp + 4 + 16 * k) for k in range(_u32(d, fp)))})
    return frames


def rotation(rx, ry, rz) -> np.ndarray:
    """The program's rotation matrix, M = Rx Ry Rz (the library's RotMatrix), from angles where 4096 is a full turn."""
    a = [v * 2 * math.pi / 4096 for v in (rx, ry, rz)]
    cx, cy, cz = (math.cos(t) for t in a)
    sx, sy, sz = (math.sin(t) for t in a)
    return np.array([[cy * cz, -cy * sz, sy],
                     [cx * sz + sx * sy * cz, cx * cz - sx * sy * sz, -sx * cy],
                     [sx * sz - cx * sy * cz, sx * cz + cx * sy * sz, cx * cy]])


def quaternion(R) -> list:
    """(x, y, z, w) of a rotation matrix."""
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        return [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, s / 4]
    i = int(np.argmax(np.diag(R)))
    if i == 0:
        s = math.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        return [s / 4, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s]
    if i == 1:
        s = math.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        return [(R[0, 1] + R[1, 0]) / s, s / 4, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s]
    s = math.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
    return [(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, s / 4, (R[1, 0] - R[0, 1]) / s]


def port_clips(slots: dict) -> dict:
    """A creature's slots as the clips the port names, as tools/ps1retarget.py and tools/ps1skin.py make them.

    The combat idle is also the walk, as on the PlayStation, unless the slots hold a made "walk". A creature without
    an idle slot holds the combat idle's first frame, as the PlayStation does. The loops end on their first frame.
    """
    def loop(f):
        return f + f[:1]
    clips = {"idle": loop(slots["idle"]) if "idle" in slots else slots["combat idle"][:1],
             "idle_combat": loop(slots["combat idle"]),
             "walking": loop(slots["walk"] if "walk" in slots else slots["combat idle"]),
             "attack_bash": slots["bash"], "attack_slash": slots["slash"], "attack_stab": slots["stab"],
             "death": slots["death"]}
    if "ranged" in slots:
        clips["attack_secondary"] = slots["ranged"]
    return clips


# --- video memory -------------------------------------------------------------------------------------------------

class Vram:
    """The PlayStation's 1024 by 512 video memory of 16-bit words, filled from TIM images at their own places."""

    def __init__(self):
        self.words = np.zeros((512, 1024), np.uint16)

    def load_tim(self, d: bytes, at: int = 0) -> list:
        """Copies a TIM's palette and image into place; returns the (x, y, w, h) of each block, in words."""
        if _u32(d, at) != 0x10:
            raise DiscError(f"TIM at {at:#x}: bad magic")
        flags = _u32(d, at + 4)
        p, places = at + 8, []
        for _ in range(2 if flags & 8 else 1):
            length, x, y, w, h = struct.unpack_from("<IHHHH", d, p)
            self.words[y:y + h, x:x + w] = np.frombuffer(d, "<u2", w * h, p + 12).reshape(h, w)
            places.append((x, y, w, h))
            p += length
        return places

    def texels(self, tpage: int, clut: int, u: np.ndarray, v: np.ndarray) -> np.ndarray:
        """The raw 15-bit colours a polygon with this tpage and clut reads at texture coordinates u, v (0 to 255)."""
        tx, ty, depth = (tpage & 15) * 64, (tpage >> 4 & 1) * 256, tpage >> 7 & 3
        cx, cy = (clut & 63) * 16, clut >> 6
        y = (ty + v) % 512
        if depth == 2:
            return self.words[y, (tx + u) % 1024]
        if depth == 1:
            idx = self.words[y, (tx + u // 2) % 1024] >> (8 * (u & 1)) & 255
        else:
            idx = self.words[y, (tx + u // 4) % 1024] >> (4 * (u & 3)) & 15
        return self.words[cy, (cx + idx) % 1024]


def rgba(c15: np.ndarray) -> np.ndarray:
    """15-bit colours to 8-bit RGBA. Colour 0 is the GPU's transparent texel."""
    c = np.asarray(c15).astype(np.uint16)
    out = np.stack([(c & 31) << 3, (c >> 5 & 31) << 3, (c >> 10 & 31) << 3, np.where(c == 0, 0, 255)], -1)
    return (out | (out >> 5) * (np.arange(4) < 3)).astype(np.uint8)


# --- the creatures ------------------------------------------------------------------------------------------------

@dataclass
class Creature:
    level: int                        # 1 to 9
    id: int                           # object id, 0x40 to 0x7f
    pack: int                         # index of its part pack in the level's set
    parts: list                       # Model per part
    anims: dict                       # slot name: frames
    u_offset: int = 0
    v_offset: int = 0
    clut_offset: int = 0
    name: str = None
    anim_index: dict = field(default_factory=dict)   # slot name: animation index in the level's set


class Disc:
    def __init__(self, exe: bytes, avatar: bytes):
        self.exe, self.avatar = exe, avatar
        if exe[:8] != b"PS-X EXE":
            raise DiscError(f"{EXE_NAME}: not a PlayStation program")
        n = 0
        while _u32(avatar, 4 * n):
            n += 1
        self.entries = [_u32(avatar, 4 * i) for i in range(n)]

    @classmethod
    def open(cls, path):
        return cls(*read_disc(path))

    def entry(self, n: int) -> int:
        return self.entries[n]

    def exe_bytes(self, address: int, length: int) -> bytes:
        o = address - LOAD_ADDRESS + 0x800
        return self.exe[o:o + length]

    def creature_set(self, level: int) -> tuple[list, list]:
        """The offsets of the part packs and of the animations of a level's creature set."""
        base = self.entry(SET_ENTRY + level - 1)
        nc, na = _u32(self.avatar, base), _u32(self.avatar, base + 4)
        offs = [base + _u32(self.avatar, base + 8 + 4 * i) for i in range(nc + na)]
        return offs[:nc], offs[nc:]

    def records(self, level: int):
        """(object id, record) for every creature the level can draw; a record is (u, v, clut offset, pack, slots)."""
        table = self.exe_bytes(CREATURE_TABLES + 0x380 * (level - 1), 0x380)
        for i in range(64):
            r = table[14 * i:14 * i + 14]
            du, dv, dclut, pack = struct.unpack_from("<BBHh", r)
            if pack >= 0:
                yield 0x40 + i, (du, dv, dclut, pack, {SLOTS[k]: r[6 + k] for k in range(8) if r[6 + k] != 0xff})

    def creatures(self, level: int, names: list = None) -> list:
        packs, anims = self.creature_set(level)
        out = []
        for oid, (du, dv, dclut, pack, slots) in self.records(level):
            out.append(Creature(level, oid, pack, read_pack(self.avatar, packs[pack]),
                                {s: read_animation(self.avatar, anims[a]) for s, a in slots.items()},
                                du, dv, dclut, names[oid] if names and oid < len(names) else None, slots))
        return out

    def vram(self, level: int) -> Vram:
        """Video memory as it holds the level's creature textures."""
        vr = Vram()
        for e in (TEXTURE_ENTRY + 2 * (level - 1), TEXTURE_ENTRY + 2 * (level - 1) + 1):
            vr.load_tim(self.avatar, self.entry(e))
        if level == 7:
            vr.load_tim(self.avatar, self.entry(LEVEL7_EXTRA))
        return vr

    def bank_vram(self) -> Vram:
        """Video memory as it holds the static object bank's textures (see docs/ps1.md)."""
        vr = Vram()
        rows = {}
        for e in (BANK_TEXTURE, *BANK_TEXTURES):
            rows[e] = vr.load_tim(self.avatar, self.entry(e))[0][1]       # the palette block's row
        for e, row in BANK_PALETTE_COPIES:
            vr.words[row] = vr.words[rows[e]]
        return vr

    def bank_objects(self) -> dict:
        """{bank model: [object ids]} for the type 2 objects that the static object drawer draws from the bank."""
        numbers = self.exe_bytes(OBJECT_NUMBERS, 2 * 0x40)
        models = self.exe_bytes(NUMBER_MODELS, 0x40)
        out = {}
        for oid in [0x11, 0x12, 0x13] + list(range(0x150, 0x16d)):
            n = struct.unpack_from("<h", numbers, 2 * ((oid & 0x3f) - 16))[0]
            if n < 0 or n in DRAWN_IN_CODE or models[n] == 0xff:
                continue
            model = 11 if oid == 0x11 else models[n]        # the drawer gives the crossbow bolt 0x11 model 11
            out.setdefault(model, []).append(oid)
        return out

    def bank(self) -> list:
        """The static object bank: one model per item."""
        base = self.entry(BANK_ENTRY)
        n = _u32(self.avatar, base)                    # n offsets; the last marks the end
        offs = struct.unpack_from(f"<{n}I", self.avatar, base + 4)
        return [read_pack(self.avatar, base + offs[k]) for k in range(n - 1)]
