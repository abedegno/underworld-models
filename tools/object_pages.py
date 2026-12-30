"""Prepare gallery files from the unpacked review workspace and each game's data.

Usage: python tools/object_pages.py ITEMS31 UW1_DIRECTORY UW2_DIRECTORY
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from uwmodels import game, gltf, sprites, thumbs, uwvc, uwvx


def display_pair(src, dst, palette):
    model = uwvx.read(src.with_suffix(".vox"))
    colors = {i: palette[i] for i in uwvc.used_slots(model)}
    uwvc.write_uwvc(model, [colors], dst.with_suffix(".uwvc"))
    mesh = gltf.read(src.with_suffix(".glb"))
    indices = gltf.texture(mesh)[:, :, 0]
    rgb = gltf.with_texture(mesh, palette[indices])
    # Object textures in the port store palette indices. Publish true-colour
    # copies with nearest filtering so any GLB viewer can display them.
    rgb.json["samplers"] = [{"magFilter": 9728, "minFilter": 9728}]
    rgb.json["textures"][0]["sampler"] = 0
    rgb.json["materials"][0]["pbrMetallicRoughness"]["metallicFactor"] = 0
    gltf.write(rgb, dst.with_suffix(".glb"))
    return np.ptp(gltf.accessor(mesh, 0), axis=0)


def prepare(base, folder, title):
    src = base / "pack" / title
    palette = game.main_palette(folder)
    icons = sprites.read_gr(folder)
    dst = Path("site/data/objects") / title
    refs = Path("site/sprites") / title / "items"
    for directory in (dst, refs):
        directory.mkdir(parents=True, exist_ok=True)
    entries = []
    for row in json.loads((base / "queue.json").read_text()):
        i = row["id"]
        mid = f"OBJ{i:03x}"
        if not (src / (mid + ".glb")).exists():
            continue
        size = display_pair(src / mid, dst / mid, palette)
        thumbs.render(dst / (mid + ".uwvc")).save(dst / (mid + ".png"))
        icon = Image.fromarray(icons[i])
        assert icon.getbbox(), (title, mid)
        icon.save(refs / (mid + ".png"))
        name = row["item"].replace("_", " ")
        entries.append(dict(game=title, id=mid, name=name[0].upper() + name[1:],
                            flat=bool(size[1] < .55 * max(size))))
        print(title, mid, name, flush=True)
    if title == "uw2":
        display_pair(src / "OBJ12a-fire", dst / "flame", palette)
        for i in (149, 150):
            Image.fromarray(icons[i]).save(refs / f"OBJ{i:03x}.png")
    return entries


if __name__ == "__main__":
    root, uw1, uw2 = map(Path, sys.argv[1:])
    items = prepare(root / "uw1", uw1, "uw1") + prepare(root, uw2, "uw2")
    assert len(items) == len({(r["game"], r["id"]) for r in items}) == 145
    Path("site/data/objects/index.json").write_text(json.dumps(items, indent=2) + "\n")
