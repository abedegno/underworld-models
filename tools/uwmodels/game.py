"""Reads colours from the player's own copy of UW1. Nothing read here is ever written into the repo as a table.

- PALS.DAT: the main palette, 256 colours of three 0..63 values; palette 0 is the one models use.
- CRIT/CRxxPAGE.N00: a creature body's aux palettes, 32 main-palette indices each, as the port's critterloader.cs
  ReadPageFileUW1 reads them (xx is the body's number in octal).
- CRIT/ASSOC.ANM: from byte 256, two bytes for each of the 64 creature types (object 0x40 + n): body, aux palette.
- DATA/STRINGS.PAK: Huffman-coded string blocks; block 4 holds the object names, one per object id.
"""
import struct
from pathlib import Path

import numpy as np


def _find(root: Path, *parts) -> Path:
    """Finds a file case-insensitively, since copies of the game differ in case."""
    p = Path(root)
    for part in parts:
        hits = [c for c in p.iterdir() if c.name.lower() == part.lower()] if p.is_dir() else []
        if not hits:
            raise FileNotFoundError(f"{Path(root, *parts)} not found; is {root} a UW1 folder?")
        p = hits[0]
    return p


def main_palette(uw1: Path) -> np.ndarray:
    d = _find(uw1, "DATA", "PALS.DAT").read_bytes()[:768]
    return (np.frombuffer(d, np.uint8).reshape(256, 3).astype(np.uint16) * 4).clip(0, 255).astype(np.uint8)


def aux_palettes(uw1: Path, body: int) -> np.ndarray:
    d = _find(uw1, "CRIT", f"CR{body:02o}PAGE.N00").read_bytes()
    a = 1
    n = d[a]
    a += 1 + n
    segs = d[a]
    a += 1 + 8 * segs
    count = d[a]
    a += 1
    return np.frombuffer(d, np.uint8, 32 * count, a).reshape(count, 32).copy()


def creature_types(uw1: Path) -> list[tuple[int, int, int]]:
    d = _find(uw1, "CRIT", "ASSOC.ANM").read_bytes()
    return [(0x40 + n, d[256 + 2 * n], d[257 + 2 * n]) for n in range(64)]


def object_names(uw1: Path) -> list[str]:
    """Every object's short name from block 4 of STRINGS.PAK, e.g. "giant rat" for 0x43."""
    d = _find(uw1, "DATA", "STRINGS.PAK").read_bytes()
    nn = struct.unpack_from("<H", d, 0)[0]
    nodes = [d[2 + 4 * i:6 + 4 * i] for i in range(nn)]   # char, parent, left, right; a leaf has left 255
    p = 2 + 4 * nn
    blocks = dict(struct.unpack_from("<HI", d, p + 2 + 6 * i) for i in range(struct.unpack_from("<H", d, p)[0]))
    o = blocks[4]
    ns = struct.unpack_from("<H", d, o)[0]
    base = o + 2 + 2 * ns
    out = []
    for so in struct.unpack_from(f"<{ns}H", d, o + 2):
        q, bit, s = base + so, 0, ""
        while True:
            n = nn - 1
            while nodes[n][2] != 0xff:
                b = d[q] >> (7 - bit) & 1
                bit += 1
                if bit == 8:
                    bit, q = 0, q + 1
                n = nodes[n][3] if b else nodes[n][2]
            if chr(nodes[n][0]) == "|":
                break
            s += chr(nodes[n][0])
        out.append(s.split("&")[0].split("_")[-1])   # "a_giant rat&giant rats" -> "giant rat"
    return out
