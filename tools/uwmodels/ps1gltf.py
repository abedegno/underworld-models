"""Turns a PlayStation creature (uwmodels.ps1) into a standard glTF 2.0 model with its textures and animations.

The model keeps the PlayStation's structure: one node and mesh per rigid part, and each animation moves the parts
directly, as the game does, so no skin is needed. Every polygon corner keeps its own colour and texture coordinate.

- Axes: a root node turns the PlayStation's (y down, facing -z) into glTF's (y up, facing +z) with a half turn about
  x, and scales its units, about a centimetre each, to metres.
- Lighting is baked into the vertex colours, so the materials are unlit (KHR_materials_unlit). A textured polygon's
  colour scales its texels, 0x80 being 1.0; colours above 0x80, which brighten on the PlayStation, are held at 1.0.
- The texture is an atlas of the texture pages and palettes the creature uses, sampled nearest, with the GPU's
  transparent colour as alpha. Semi-transparent polygons go in a material blended at half strength.
- Each animation slot becomes a clip named after the slot. The data has no timing (the game moves on one frame per AI
  update), so frames are spaced at a chosen rate and held, not blended, unless asked. A part a frame leaves out is
  scaled to zero for that frame, as the game does not draw it.
"""
import io
import numpy as np
from PIL import Image

from . import gltf, ps1

UNITS_PER_METRE = 100.0
NEAREST = 9728


def _linear(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _new() -> gltf.Appender:
    return gltf.Appender(gltf.Glb({"asset": {"version": "2.0", "generator": "underworld-models tools/ps1.py"},
                                   "scene": 0, "scenes": [{"nodes": []}], "nodes": [], "meshes": [],
                                   "materials": [], "accessors": [], "bufferViews": [], "buffers": [{}]}, b""))


def atlas(parts, vram: ps1.Vram, du=0, dv=0, dclut=0):
    """The texels every (tpage, clut) the parts use, cropped to what they read and stacked into one picture.
    Returns the RGBA picture and {(tpage, clut): (u0, v0, y)} giving where each crop starts and lies in it."""
    used = {}
    for m in parts:
        for p in m.prims:
            if p.uv:
                key = (p.tpage, p.clut + dclut)
                for u, v in p.uv:
                    used.setdefault(key, []).append(((u + du) & 255, (v + dv) & 255))
    crops, place, y = [], {}, 0
    for key in sorted(used):
        uv = np.array(used[key])
        u0, v0 = uv.min(0)
        u1, v1 = uv.max(0)
        uu, vv = np.meshgrid(np.arange(u0, u1 + 1), np.arange(v0, v1 + 1))
        crops.append(ps1.rgba(vram.texels(key[0], key[1], uu, vv)))
        place[key] = (int(u0), int(v0), y)
        y += crops[-1].shape[0]
    if not crops:
        return None, {}
    w = max(c.shape[1] for c in crops)
    img = np.zeros((y, w, 4), np.uint8)
    for c, (u0, v0, y0) in zip(crops, place.values()):
        img[y0:y0 + c.shape[0], :c.shape[1]] = c
    return img, place


def _mesh(b: gltf.Appender, model: ps1.Model, place, size, du, dv, dclut, mats) -> int:
    groups = {}                                       # material: positions, colours, uvs
    for p in model.prims:
        mat = ("tex" if p.uv else "flat") + ("_half" if p.semi_transparent else "")
        pos, col, uv = groups.setdefault(mat, ([], [], []))
        for tri in p.triangles():
            for k in tri:
                pos.append(model.verts[p.idx[k]])
                c = np.array(p.colours[k], float)
                if p.uv:
                    c = np.ones(3) if p.raw_texture else np.minimum(c / 128, 1)
                    u0, v0, y0 = place[(p.tpage, p.clut + dclut)]
                    u, v = (p.uv[k][0] + du) & 255, (p.uv[k][1] + dv) & 255
                    uv.append(((u - u0) / size[0], (y0 + v - v0) / size[1]))
                else:
                    c = c / 255
                col.append(np.append(_linear(c), 0.5 if p.semi_transparent else 1.0))
    prims = []
    for mat, (pos, col, uv) in groups.items():
        attrs = {"POSITION": b.accessor(np.array(pos, np.float32), "VEC3", minmax=True),
                 "COLOR_0": b.accessor(np.array(col), "VEC4")}
        if uv:
            attrs["TEXCOORD_0"] = b.accessor(np.array(uv), "VEC2")
        prims.append({"attributes": attrs, "material": mats[mat]})
    b.json["meshes"].append({"primitives": prims})
    return len(b.json["meshes"]) - 1


def _materials(b: gltf.Appender, img) -> dict:
    mats = {}
    if img is not None:
        png = io.BytesIO()
        Image.fromarray(img).save(png, "PNG")
        b.json["images"] = [{"bufferView": b.view(png.getvalue()), "mimeType": "image/png"}]
        b.json["samplers"] = [{"magFilter": NEAREST, "minFilter": NEAREST}]
        b.json["textures"] = [{"source": 0, "sampler": 0}]
    for name in ("flat", "flat_half", "tex", "tex_half"):
        if name.startswith("tex") and img is None:
            continue
        pbr = {"metallicFactor": 0.0, "roughnessFactor": 1.0}
        m = {"name": name, "pbrMetallicRoughness": pbr, "doubleSided": True, "extensions": {"KHR_materials_unlit": {}}}
        if name.startswith("tex"):
            pbr["baseColorTexture"] = {"index": 0}
        if name.endswith("half"):
            m["alphaMode"] = "BLEND"
        elif name.startswith("tex"):
            m["alphaMode"], m["alphaCutoff"] = "MASK", 0.5
        mats[name] = len(b.json["materials"])
        b.json["materials"].append(m)
    b.json["extensionsUsed"] = ["KHR_materials_unlit"]
    return mats


def object_glb(model: int, parts: list, vram: ps1.Vram, name: str = None, extras: dict = None) -> bytes:
    """A static object bank model: no texture offsets, no animations."""
    return creature_glb(ps1.Creature(0, 0, model, parts, {}, name=name or f"object model {model}"), vram,
                        extras=extras)


def creature_glb(cr: ps1.Creature, vram: ps1.Vram, fps: float = 8.0, step: bool = True, extras: dict = None) -> bytes:
    b = _new()
    img, place = atlas(cr.parts, vram, cr.u_offset, cr.v_offset, cr.clut_offset)
    mats = _materials(b, img)
    size = (img.shape[1], img.shape[0]) if img is not None else (1, 1)
    # the rest pose is frame 0 of the combat idle; a model with no animations (an object) keeps its parts as they are
    rest = cr.anims["combat idle"][0] if "combat idle" in cr.anims else {k: (0,) * 6 for k in range(len(cr.parts))}
    root = {"name": cr.name or f"creature {cr.id:#x}", "rotation": [1.0, 0.0, 0.0, 0.0],
            "scale": [1 / UNITS_PER_METRE] * 3, "children": []}
    if extras:
        root["extras"] = extras
    b.json["nodes"].append(root)
    b.json["scenes"][0]["nodes"] = [0]

    def trs(entry, shown=True):
        if entry is None:
            return [0.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0], [0.0, 0.0, 0.0]
        return [float(t) for t in entry[3:]], ps1.quaternion(ps1.rotation(*entry[:3])), [float(shown)] * 3

    for k, m in enumerate(cr.parts):
        t, r, s = trs(rest.get(k))
        node = {"name": f"part{k + 1:02d}", "mesh": _mesh(b, m, place, size, cr.u_offset, cr.v_offset,
                                                            cr.clut_offset, mats),
                "translation": t, "rotation": r, "scale": s}
        root["children"].append(len(b.json["nodes"]))
        b.json["nodes"].append(node)
    anims = []
    for slot, frames in cr.anims.items():
        if not frames:
            continue
        frames = frames + frames[-1:]                 # the last frame is held as long as the others
        times = b.accessor(np.float32(np.arange(len(frames))[:, None] / fps), "SCALAR", minmax=True)
        samplers, channels = [], []
        for k in range(len(cr.parts)):
            poses, last = [], rest.get(k)
            for f in frames:                          # a part left out stays where it was, at scale zero
                last = f.get(k, last)
                poses.append(trs(last, k in f))
            for a, c in zip(poses, poses[1:]):        # keep each turn on the near side for blending
                if np.dot(a[1], c[1]) < 0:
                    c[1][:] = [-q for q in c[1]]
            for path, i, typ in (("translation", 0, "VEC3"), ("rotation", 1, "VEC4"), ("scale", 2, "VEC3")):
                values = np.array([pz[i] for pz in poses])
                if path == "scale" and (values == 1).all():
                    continue
                interp = "STEP" if step or path == "scale" else "LINEAR"
                samplers.append({"input": times, "output": b.accessor(values, typ), "interpolation": interp})
                channels.append({"sampler": len(samplers) - 1, "target": {"node": k + 1, "path": path}})
        anims.append({"name": slot, "samplers": samplers, "channels": channels})
    if anims:
        b.json["animations"] = anims
    return gltf.tobytes(b.glb())
