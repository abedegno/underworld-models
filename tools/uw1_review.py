"""Build the web previews from Pass 31. Run from the repository root with UW1_DIR and the extracted uw1 directory."""
import gzip
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from uwmodels import game, gltf, sprites, spritesheet, thumbs, uwvc, uwvx


def clip_bounds(model, mid, grounded):
    # Frame both views against the same visible motion, excluding the
    # submerged portion of the lurker and any collapsed GLB geometry.
    origin = np.array(model.origin, dtype=float) * model.size
    if grounded:
        origin[1] = -.12
    bounds = {}
    for name, frames in model.clips.items():
        points = np.concatenate(frames)[:, :3] * model.size + origin
        if mid == "CR31":
            points = points[points[:, 1] >= 0]
        bounds[name] = np.round([points.min(0), points.max(0) + model.size], 5).tolist()
    return bounds


def export(uw1, src):
    out = Path("models/uw1/v2")
    out.mkdir(parents=True, exist_ok=True)
    refs = Path("site/sprites/uw1")
    pal = game.main_palette(uw1)
    names = game.object_names(uw1)
    groups = {}
    for i, body, aux in game.creature_types(uw1):
        groups.setdefault(f"CR{body:02o}", {}).setdefault(aux, []).append((i, names[i]))
    previews = []
    for mid, info in json.loads(Path(__file__).with_suffix(".json").read_text()).items():
        print(mid, flush=True)
        anims, rows, frames = sprites.read_body(uw1, int(mid[2:], 8))
        mesh = gltf.read(src / (mid + ".glb"))
        pixels = gltf.texture(mesh)[:, :, 0]
        model = uwvx.read(src / (mid + ".vox"))
        assert set(gltf.clip_names(mesh)) == set(model.clips)
        slots = uwvc.used_slots(model)
        colors, variants = [], []
        for index, (aux, ids) in enumerate(groups[mid].items()):
            table = pal[rows[aux]]
            colors.append({i: table[i] for i in slots})
            texture = f"{mid}-{aux}.png"
            label = " / ".join(dict.fromkeys(n for _, n in ids if n)) or info["name"]
            label += " (" + ", ".join(str(i) for i, _ in ids) + ")"
            variants.append(dict(aux=aux, name=label, texture=texture if index else None))
            if index:
                Image.fromarray(table[pixels]).save(out / texture)
            else:
                rgb = gltf.with_texture(mesh, table[pixels])
                (out / (mid + ".glb.gz")).write_bytes(gzip.compress(gltf.tobytes(rgb), 5, mtime=0))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "still.uwvc"
            uwvc.write_uwvc(model, colors, path)
            (out / (mid + ".uwvc.gz")).write_bytes(gzip.compress(path.read_bytes(), 5, mtime=0))
            key = "walking" if mid == "CR34" else "idle"
            still = uwvx.Model(model.size, model.origin, {"still": [model.clips[key][0]]})
            uwvc.write_uwvc(still, colors, path)
            thumbs.render(path).save(Path("site/thumbs/uw1") / f"{mid}-v2.png")
        ref = refs / (mid + ".json")
        if not ref.exists():
            cw, ch, ax, ay, offs = spritesheet.layout(frames)
            pngs = {}
            for aux in groups[mid]:
                pngs[aux] = f"{mid}-{aux}.png"
                spritesheet.sheet(frames, rows[aux], pal).save(refs / pngs[aux])
            ref.write_text(json.dumps(dict(cell=[cw,ch], anchor=[ax,ay], columns=16, scale=.015,
                bounds=[[x,y,x+f.width,y+f.height] for f,(x,y) in zip(frames,offs)],
                anims={k:[i for i in a if i>=0] for k,a in anims.items()}, colourings=pngs), indent=1)+"\n")
        assert all(str(i) in json.loads(ref.read_text())["colourings"] for i in groups[mid])
        first = "walking" if mid == "CR34" else "idle"
        previews.append(dict(id=mid, name=info["name"], clips=sorted(model.clips, key=lambda k:k!=first),
            colourings=variants, grounded=(src / (mid + ".ground")).exists(),
            bounds=clip_bounds(model, mid, (src / (mid + ".ground")).exists()),
            frames={k:len(v) for k,v in model.clips.items()}, sequences=info["sequences"]))
    (out / "index.json").write_text(json.dumps(previews, indent=2)+"\n")


if __name__ == "__main__":
    export(*map(Path, sys.argv[1:]))
