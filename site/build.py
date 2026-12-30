"""Builds the site into an output folder: the pages, the model files they show, and data/models.json.

Usage: python site/build.py REPO OUT [--pages-commit SHA]
Variants come from variants/uw1/<name>/: a variant.json ({"name", "author", "of"}), the variant's <id>.glb files,
and its display voxels in site/data/uw1/variants/<name>/<id>.uwvc (pack.py writes them). A variant that is missing a
file is skipped with a message, and the rest of the site is still built.
"""
import argparse
import gzip
import json
import lzma
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from uwmodels import gltf, thumbs, uwvx, uwvc  # noqa: E402
from uwmodels.uwvc import read_uwvc  # noqa: E402

GITHUB = "https://github.com/abedegno/underworld-models/blob/main/"


def clips_of(glb: Path, uwvc: Path):
    if glb and glb.exists():
        names = gltf.clip_names(gltf.read(glb))
        if names:
            return names
    return list(read_uwvc(uwvc)[0].clips) if uwvc.exists() else []


def faithful(repo: Path, e: dict) -> dict:
    mid = e["id"]
    glb = repo / f"models/uw1/editable/{mid}.glb"
    vox = repo / f"models/uw1/voxels/{mid}.vox"
    uwvc = repo / f"site/data/uw1/{mid}.uwvc"
    smooth = glb.exists()   # a voxel-master item may still have a smooth model to show
    source = f"models/uw1/editable/{mid}.glb" if e["master"] == "smooth" else f"models/uw1/voxels/{mid}.vox"
    return {
        "key": mid, "id": mid, "kind": e["kind"], "name": e["name"], "variant_of": None, "master": e["master"],
        "thumb": f"thumbs/uw1/{mid}.png",
        "shot": f"shots/uw1/{mid}.png" if (repo / f"shots/uw1/{mid}.png").exists() else None,
        "smooth": f"models/uw1/editable/{mid}.glb" if smooth else None,
        "voxels": f"data/uw1/{mid}.uwvc",
        "clips": clips_of(glb, uwvc) if e["kind"] == "creature" else [],
        "colourings": [{"name": c["name"], "texture": f"data/uw1/{mid}-{c['aux']}.png", "aux": c["aux"]} for c in e["colourings"]],
        "download": source, "github": GITHUB + source,
        "howto": GITHUB + ("docs/blender.md" if source.endswith(".glb") else "docs/magicavoxel.md"),
        "sprite": sprite(repo, e),
    }


def sprite(repo: Path, e: dict):
    """The original sprite's files for the page (site/sprites/uw1/), or None when they are missing."""
    mid = e["id"]
    if e["kind"] == "creature":
        return {"json": f"sprites/uw1/{mid}.json"} if (repo / f"site/sprites/uw1/{mid}.json").exists() else None
    return {"image": f"sprites/uw1/{mid}.png", "scale": 0.02} if (repo / f"site/sprites/uw1/{mid}.png").exists() else None


def variants(repo: Path, known: dict, report: list) -> list:
    out = []
    root = repo / "variants/uw1"
    for vdir in sorted(root.glob("*/")) if root.exists() else []:
        try:
            info = json.loads((vdir / "variant.json").read_text())
            if not isinstance(info, dict) or not isinstance(info.get("of", []), list):
                raise ValueError('it must be an object with "of", a list of model ids')
        except (OSError, ValueError) as err:
            report.append(f"variants/uw1/{vdir.name}: skipped, its variant.json cannot be used ({err})")
            continue
        for mid in info.get("of", []):
            try:
                entry = variant_entry(repo, vdir, info, str(mid), known)
            except Exception as err:   # a broken file in one variant must never stop the site's build
                entry = f"skipped, it cannot be read ({type(err).__name__}: {err})"
            if isinstance(entry, str):
                report.append(f"variants/uw1/{vdir.name}/{mid}: {entry}")
            else:
                out.append(entry)
    return out


def variant_entry(repo, vdir, info, mid, known):
    """A variant's models.json entry, or a string saying why it is skipped."""
    glb, uwvc = vdir / f"{mid}.glb", repo / f"site/data/uw1/variants/{vdir.name}/{mid}.uwvc"
    thumb = repo / f"site/thumbs/uw1/variants/{vdir.name}/{mid}.png"
    if mid not in known:
        return "skipped, no faithful model of that name"
    missing = [p.name for p in (glb, uwvc, thumb) if not p.exists()]
    if missing:
        return f"skipped, missing {', '.join(missing)}"
    gltf.read(glb)
    read_uwvc(uwvc)
    base = known[mid]
    rel = f"variants/uw1/{vdir.name}/{mid}.glb"
    return {**base, "key": f"{vdir.name}/{mid}", "name": f"{base['name']} ({info.get('name', vdir.name)})",
            "variant_of": base["name"], "author": info.get("author"), "master": "smooth",
            "thumb": f"thumbs/uw1/variants/{vdir.name}/{mid}.png", "smooth": rel,
            "voxels": f"data/uw1/variants/{vdir.name}/{mid}.uwvc",
            "clips": clips_of(glb, uwvc) if base["kind"] == "creature" else [],
            "colourings": [], "download": rel, "github": GITHUB + rel, "howto": GITHUB + "docs/blender.md"}


def void_models(repo, out, pages_commit=None):
    root = Path("port/uw2/CR37")
    if not (repo / root).exists():
        return []
    entries = []
    for seq, folder, name in [(1, "hound", "Red hound"), (2, "mouth", "Fanged mouth"),
                              (3, "spiral", "Spiral"), (4, "fish", "Flying fish"),
                              (5, "lightning", "Lightning"), (6, "bare", "Bare skull"),
                              (7, "eye", "Floating eye")]:
        src = repo / root / folder
        code = f"CR37-{folder}"
        stem = "models/uw2/void/" + code
        (out / stem).parent.mkdir(parents=True, exist_ok=True)
        glb = root / folder / "0-smooth.glb"
        if not (repo / glb).is_file():
            raise FileNotFoundError(glb)
        if pages_commit:
            smooth = f"https://raw.githubusercontent.com/abedegno/underworld-models/{pages_commit}/{glb}"
        else:
            smooth = stem + ".glb"
            shutil.copyfile(repo / glb, out / smooth)
        model = uwvx.read(src / "motion.vox")
        palette, = json.loads((src / "model-palettes.json").read_text())
        colors = {i: palette[i] for i in uwvc.used_slots(model)}
        voxel = out / (stem + ".uwvc")
        uwvc.write_uwvc(model, [colors], voxel)
        thumb = f"thumbs/uw2/{code}.png"
        (out / thumb).parent.mkdir(parents=True, exist_ok=True)
        thumbs.render(voxel, 0).save(out / thumb)
        entries.append(dict(key="uw2-" + code, kind="uw2", id=code, name=name,
                            status="Ethereal Void", voidSequence=seq, slot=0,
                            thumb=thumb, smooth=smooth, voxels=stem + ".uwvc",
                            clips=["idle"], colourings=[], download=smooth,
                            github=GITHUB + str(root / folder / "0-smooth.glb"),
                            howto=GITHUB + str(root / "README.md")))
    return entries


def build_uw2(repo: Path, out: Path, pages_commit=None):
    root = repo / "models/uw2"
    entries = []

    def publish(path):
        src = root / path
        if pages_commit and not path.endswith(".xz"):
            if not src.is_file():
                raise FileNotFoundError(src)
            return f"https://raw.githubusercontent.com/abedegno/underworld-models/{pages_commit}/models/uw2/{path}"
        # Keep large voxel sets lossless in Git. Browsers can decode gzip directly.
        relative = "models/uw2/" + (path[:-3] + ".gz" if path.endswith(".xz") else path)
        dest = out / relative
        dest.parent.mkdir(parents=True, exist_ok=True)
        if path.endswith(".xz"):
            with lzma.open(src) as stream, gzip.GzipFile(dest, "wb", compresslevel=4, mtime=0) as output:
                shutil.copyfileobj(stream, output)
        else:
            shutil.copyfile(src, dest)
        return relative

    manifest = root / "manifest.json"
    groups = json.loads(manifest.read_text()) if manifest.exists() else {}
    for code, group in groups.items():
        # The compact Lethe bake includes his equipment on the same grid.
        source = next((f for f in group.get("compact", []) if f.endswith(".uwvc.gz")), group.get("uwvc"))
        voxels = publish(source) if source else None
        for slot, (name, model) in enumerate(group["smooth"].items()):
            smooth = publish(model["file"])
            stem = Path(smooth.removesuffix(".gz")).stem
            key = "uw2-" + stem
            thumb = "thumbs/uw2/" + stem + ".png"
            if voxels:
                (out / thumb).parent.mkdir(parents=True, exist_ok=True)
                local = root / source if not source.endswith(".xz") else out / voxels
                if voxels.endswith(".gz"):
                    with tempfile.TemporaryDirectory() as tmp:
                        expanded = Path(tmp) / "motion.uwvc"
                        expanded.write_bytes(gzip.decompress(local.read_bytes()))
                        thumbs.render(expanded, slot).save(out / thumb)
                else:
                    thumbs.render(local, slot).save(out / thumb)
            elif not (out / thumb).is_file():
                raise ValueError(f"Missing smooth thumbnail for {name}")
            clips = model["animations"]
            entries.append(dict(
                key=key, kind="uw2", id=code, name=name[0].upper() + name[1:],
                status=group["status"], smooth=smooth, voxels=voxels, slot=slot,
                thumb=thumb, clips=sorted(clips, key=lambda c: c != "idle"), colourings=[],
                download=smooth, github=GITHUB + "models/uw2/" + model["file"],
                howto=GITHUB + "models/uw2/README.md"))
    for entry in entries:
        if entry["id"] in ("CR37-0", "CR37-1"):
            entry["name"] = "Red winged skull" if entry["id"] == "CR37-0" else "Green winged skull"
    entries.extend(void_models(repo, out, pages_commit))
    entries.sort(key=lambda e: e["name"].lower())
    (out / "data/uw2.json").write_text(json.dumps(entries, separators=(",", ":")))


def versioned_creatures(repo, out, entries, pages_commit):
    """Keep stable creature keys. The original page remains selectable under v1."""
    folder = "models/uw1/v2/"
    index = repo / folder / "index.json"
    if not index.exists():
        return entries
    base = folder
    if pages_commit:
        base = f"https://raw.githubusercontent.com/abedegno/underworld-models/{pages_commit}/" + folder
    else:
        shutil.copytree(repo / folder, out / folder)

    def asset(name):
        if not (repo / folder / name).is_file():
            raise FileNotFoundError(name)
        return base + name

    by_key = {entry["key"]: entry for entry in entries}
    for row in json.loads(index.read_text()):
        mid = row["id"]
        old = by_key.get(mid)
        for colour in row["colourings"]:
            if colour["texture"]:
                colour["texture"] = asset(colour["texture"])
        glb = asset(mid + ".glb.gz")
        by_key[mid] = dict(row, key=mid, kind="creature", version=2, v1=old,
                           thumb=f"thumbs/uw1/{mid}-v2.png", shot=old and old["shot"],
                           smooth=glb, voxels=asset(mid + ".uwvc.gz"), download=glb,
                           github=GITHUB + folder + mid + ".glb.gz",
                           howto="https://github.com/abedegno/underworld-models/releases/tag/uw1-creatures-v2",
                           sprite=dict(json=f"sprites/uw1/{mid}.json"))
    return list(by_key.values())


def object_pages(repo, pages_commit=None):
    index = repo / "site/data/objects/index.json"
    if not index.exists():
        return []
    pages = []
    for row in json.loads(index.read_text()):
        game, mid = row["game"], row["id"]
        stem = f"data/objects/{game}/{mid}"
        sprite = f"sprites/{game}/items/{mid}.png"
        for file in [stem + ext for ext in (".png", ".uwvc", ".glb")] + [sprite]:
            if not (repo / "site" / file).is_file():
                raise ValueError(f"Missing object comparison file: {file}")
        pages.append(dict(
            key=f"pack-{game}-{mid}", kind="item" if game == "uw1" else "uw2item",
            id=mid, name=row["name"], pack=game, flat=row["flat"], clips=[], colourings=[],
            thumb=stem + ".png", smooth=stem + ".glb", voxels=stem + ".uwvc",
            sprite=dict(image=sprite, scale=.02), download=stem + ".glb",
            github=GITHUB + "site/" + stem + ".glb",
            howto="https://github.com/abedegno/underworld-models/releases/tag/uw-items-v1"))
        if pages_commit and not row.get("prop"):
            url = f"https://raw.githubusercontent.com/abedegno/underworld-models/{pages_commit}/site/{stem}.glb"
            pages[-1].update(smooth=url, download=url)
        if row.get("batch"):
            pages[-1]["batch"] = row["batch"]
            pages[-1]["howto"] = GITHUB + "README.md"
        if row.get("prop"):
            pages[-1]["howto"] = GITHUB + "models/uw2/props/README.md"
            pages[-1]["prop"] = True
    return pages


def missing_items(repo, entries):
    inventory = repo / "site/data/objects/inventory.json"
    if not inventory.exists():
        return []
    usage_file = inventory.with_name("usage.json")
    usage = json.loads(usage_file.read_text()) if usage_file.exists() else {}
    missing = []
    for game, names in json.loads(inventory.read_text()).items():
        kind = "item" if game == "uw1" else "uw2item"
        available = {m["id"] for m in entries if m["kind"] == kind}
        if game == "uw2":
            # Torch and candle have an interactive Lit switch.
            for base, lit in (("OBJ091", "OBJ095"), ("OBJ092", "OBJ096")):
                if base in available:
                    available.add(lit)
        for mid, name in names.items():
            if mid in available:
                continue
            thumb = f"sprites/{game}/items/{mid}.png"
            if not (repo / "site" / thumb).is_file():
                raise FileNotFoundError(thumb)
            info = usage.get(game, {}).get(mid, {})
            missing.append(dict(kind=kind, id=mid, name=name, thumb=thumb, missing=True, **info))
    return sorted(missing, key=lambda m: m["name"].lower())


def build(repo: Path, out: Path, pages_commit=None) -> list:
    repo, out = Path(repo), Path(out)
    report = []
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(repo / "site", out, ignore=shutil.ignore_patterns("build.py", "__pycache__"))
    for sub in ("models/uw1/editable", "models/uw1/voxels", "shots/uw1", "ps1/uw1"):
        if (repo / sub).exists():
            shutil.copytree(repo / sub, out / sub)
    manifest = json.loads((repo / "models/uw1/manifest.json").read_text())
    entries = [faithful(repo, e) for e in manifest]
    known = {e["id"]: e for e in entries}
    vs = variants(repo, known, report)
    for v in vs:
        dst = out / v["smooth"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / v["smooth"], dst)
    (out / "data").mkdir(exist_ok=True)
    entries = versioned_creatures(repo, out, entries, pages_commit)
    objects = object_pages(repo, pages_commit)
    if pages_commit:
        # Keep interactive prop parts local. Only omit the copies served from GitHub.
        for item in objects:
            if item["smooth"].startswith("https://"):
                (out / item["thumb"]).with_suffix(".glb").unlink()
    order = sorted(entries + objects, key=lambda e: e["name"].lower())
    with_variants = []
    for e in order:
        with_variants.append(e)
        if not e.get("pack"):
            with_variants += [v for v in vs if v["id"] == e["id"]]
    (out / "data/models.json").write_text(json.dumps(with_variants, separators=(",", ":")))
    (out / "data/missing.json").write_text(json.dumps(missing_items(repo, order)))
    build_uw2(repo, out, pages_commit)
    (out / ".nojekyll").write_text("")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--pages-commit", help="Serve browser-ready UW2 assets from this GitHub commit")
    args = parser.parse_args()
    if args.pages_commit and not re.fullmatch(r"[0-9a-f]{40}", args.pages_commit):
        parser.error("Expected a full commit SHA")
    for line in build(args.repo, args.out, args.pages_commit):
        print(line)
    if args.pages_commit:
        size = sum(p.stat().st_size for p in args.out.rglob("*") if p.is_file())
        print(f"Pages files total {size:,} bytes")
        if size > 950_000_000:
            sys.exit("Pages build exceeds 950 MB. Leave room for archive overhead.")
