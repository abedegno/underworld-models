"""Reads the 3D creatures of the PlayStation Ultima Underworld from your own disc (format: docs/ps1.md).

Usage:
  python tools/ps1.py roster DISC [--uw1 UW1]
      Lists every creature each level can draw: its part pack, texture offsets and animation per slot.
  python tools/ps1.py gltf DISC OUT [--uw1 UW1] [--fps 8] [--blend] [--level N]
      Writes each creature as a glTF model (.glb) with its textures and animations, and OUT/index.json. A creature
      whose model differs between levels gets a file for each version, named after the first level it appears on.
      Also writes the twelve models of the static object bank (barrel, chest, ...) as OUT/objects/.
  python tools/ps1.py dump DISC LEVEL ID OUT.json
      Writes one creature's parts and animation frames as JSON, for tools/ps1retarget.py and tools/ps1skin.py.

DISC is track 1 of the disc as a .bin (raw 2352-byte sectors) or .iso, or a folder holding SLPS_007.42 and
DATA/AVATAR.. UW1 is your DOS UW1 folder, read only for the creatures' names. The output is made from the disc, so it
is the game's own artwork: keep it out of this repo (see docs/ps1.md).
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from uwmodels import game, ps1, ps1gltf  # noqa: E402


def slug_text(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def slug(cr):
    return slug_text(cr.name) if cr.name else "creature"


def roster(disc, names):
    for lev in range(1, 10):
        packs, anims = disc.creature_set(lev)
        print(f"level {lev}: {len(packs)} packs, {len(anims)} animations")
        for cr in disc.creatures(lev, names):
            offs = f"  uv+({cr.u_offset},{cr.v_offset}) clut+{cr.clut_offset}" if (cr.u_offset or cr.v_offset or
                                                                                   cr.clut_offset) else ""
            slots = ", ".join(f"{s} {cr.anim_index[s]} ({len(f)} fr)" for s, f in cr.anims.items())
            print(f"  {cr.id:#04x} {cr.name or '':16} pack {cr.pack:2} ({len(cr.parts):2} parts){offs}  {slots}")


def export(disc, names, out: Path, fps, blend, levels):
    out.mkdir(parents=True, exist_ok=True)
    versions = {}                                       # id: {hash: [glb, creature, levels]}
    for lev in levels:
        vram = disc.vram(lev)
        for cr in disc.creatures(lev, names):
            data = ps1gltf.creature_glb(cr, vram, fps, not blend)
            v = versions.setdefault(cr.id, {}).setdefault(hashlib.sha1(data).hexdigest(), [cr, []])
            v[1].append(lev)
    index = []
    for oid in sorted(versions):
        many = len(versions[oid]) > 1
        for cr, levs in versions[oid].values():
            name = f"{oid:02x}-{slug(cr)}" + (f"-level{levs[0]}" if many else "") + ".glb"
            extras = {"object_id": oid, "levels": levs, "source": "PlayStation Ultima Underworld, read by tools/ps1.py"}
            vram = disc.vram(levs[0])
            (out / name).write_bytes(ps1gltf.creature_glb(cr, vram, fps, not blend, extras))
            index.append({"file": name, "object_id": f"{oid:#04x}", "name": cr.name, "levels": levs, "pack": cr.pack,
                          "parts": len(cr.parts), "clips": {s: len(f) for s, f in cr.anims.items()}})
            print(f"{name}: levels {levs}, {len(cr.parts)} parts, clips {', '.join(cr.anims)}")
    (out / "objects").mkdir(exist_ok=True)
    vram = disc.bank_vram()
    users = disc.bank_objects()
    for k, parts in enumerate(disc.bank()):
        ids = users.get(k, [])
        oname = names[ids[0]] if names and ids else None
        file = f"objects/model{k:02d}" + (f"-{slug_text(oname)}" if oname else "") + ".glb"
        extras = {"bank_model": k, "object_ids": ids, "source": "PlayStation Ultima Underworld, read by tools/ps1.py"}
        (out / file).write_bytes(ps1gltf.object_glb(k, parts, vram, oname, extras))
        index.append({"file": file, "bank_model": k, "object_ids": [f"{i:#05x}" for i in ids],
                      "names": [names[i] for i in ids] if names else None, "parts": len(parts)})
        print(f"{file}: objects {', '.join(f'{i:#x}' for i in ids)}")
    (out / "index.json").write_text(json.dumps(index, indent=1) + "\n")
    print(f"{len(index)} models in {out}")


def dump(disc, level, oid, path):
    cr = next((c for c in disc.creatures(level) if c.id == oid), None)
    if cr is None:
        sys.exit(f"no creature {oid:#x} on level {level}")
    parts = [{"verts": m.verts.tolist(), "tris": [[p.idx[k] for k in t] for p in m.prims for t in p.triangles()]}
             for m in cr.parts]
    anims = {s: [[[k + 1, *e] for k, e in sorted(f.items())] for f in frames] for s, frames in cr.anims.items()}
    Path(path).write_text(json.dumps({"level": level, "id": oid, "parts": parts, "anims": anims}))
    print(f"{oid:#x} on level {level}: {len(parts)} parts, clips {', '.join(anims)}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("roster")
    r.add_argument("disc")
    r.add_argument("--uw1")
    g = sub.add_parser("gltf")
    g.add_argument("disc")
    g.add_argument("out", type=Path)
    g.add_argument("--uw1")
    g.add_argument("--fps", type=float, default=8.0)
    g.add_argument("--blend", action="store_true", help="blend between frames instead of holding each one")
    g.add_argument("--level", type=int, action="append", help="only this level (may be repeated)")
    d = sub.add_parser("dump")
    d.add_argument("disc")
    d.add_argument("level", type=int)
    d.add_argument("id", type=lambda s: int(s, 0))
    d.add_argument("out")
    a = ap.parse_args(argv)
    disc = ps1.Disc.open(a.disc)
    names = game.object_names(Path(a.uw1)) if getattr(a, "uw1", None) else None
    if a.cmd == "roster":
        roster(disc, names)
    elif a.cmd == "gltf":
        export(disc, names, a.out, a.fps, a.blend, a.level or range(1, 10))
    else:
        dump(disc, a.level, a.id, a.out)


if __name__ == "__main__":
    main()
