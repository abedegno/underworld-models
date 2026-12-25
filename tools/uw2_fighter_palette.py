"""Unpack CR00–CR02, CR04, CR05, CR06, CR07, CR12, CR15, CR16, CR20, CR22, CR26 CR30–CR33, CR36 and CR37 models and build the local RGB-to-palette index table from a UW2 installation."""
import argparse
import gzip
import json
import lzma
import shutil
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from uwmodels import uwvc, uwvx
from uwmodels.game import _find, main_palette


def lookup(palette, slots=None):
    # Skip transparency, transfer colours and reserved slots. Red varies fastest.
    blue, green, red = np.indices((32, 32, 32)).reshape(3, -1)
    rgb = np.column_stack((red, green, blue)) * 255 / 31
    if slots is None:
        slots = np.arange(1, 249)
    indices = slots[cKDTree(palette[slots]).query(rgb)[1]]
    return indices.astype(np.uint8).tobytes()


def install_fighters(repo, table, body, fighters, *, shared_voxels=False):
    """Use the gallery source files for the port to avoid another copy in Git."""
    root = repo / "models/uw2"
    for name, folder in fighters:
        stem = body + "-" + name
        dest = repo / "port/uw2" / body / folder
        dest.mkdir(parents=True, exist_ok=True)
        source = root / "voxels" / ((body if shared_voxels else stem) + ".vox")
        packed = source.with_suffix(".vox.xz")
        data = lzma.decompress(packed.read_bytes()) if packed.exists() else source.read_bytes()
        model, _ = uwvx.parse(data)
        if len(model.clips) != 8:
            raise ValueError(f"Expected eight clips for {name}")
        mesh = root / "editable" / (stem + ".glb")
        if mesh.with_suffix(".glb.gz").exists():
            with gzip.open(mesh.with_suffix(".glb.gz")) as src, (dest / "0-smooth.glb").open("wb") as out:
                shutil.copyfileobj(src, out)
        else:
            shutil.copyfile(mesh, dest / "0-smooth.glb")
        (dest / "motion.vox").write_bytes(data)
        (dest / "colours.lut").write_bytes(table)
        print(dest)


def install_small_creatures(repo, palette, uw2):
    # Preserve DOS indices except for extra shades added to the model ramps.
    for body, names, start, stop in (
        ("CR00", ("rotworm", "bloodworm", "white-worm"), 18, 27),
        ("CR01", ("cave-bat", "vampire-bat"), 25, 32),
        ("CR02", ("tan-giant-rat", "grey-giant-rat"), 32, 32),
    ):
        source = repo / "models/uw2/voxels" / (body + ".uwvc")
        if not source.exists():
            source = source.with_suffix(".uwvc.xz")
        _, ramps = uwvc.read_uwvc(source)
        raw = _find(uw2, "CRIT", body + ".00").read_bytes()
        for slot, (name, ramp) in enumerate(zip(names, ramps, strict=True)):
            colours = [ramp[i] for i in range(32)]
            indices = np.frombuffer(raw, np.uint8, 32, slot * 32).copy()
            if start < stop:
                indices[start:stop] = 1 + cKDTree(palette[1:224]).query(colours[start:stop])[1]
            used = np.unique(indices[1:])
            table = lookup(palette, used[used != 0])
            install_fighters(repo, table, body, [(name, str(slot))], shared_voxels=True)
            dest = repo / "port/uw2" / body / str(slot)
            (dest / "model-palettes.json").write_text(json.dumps([colours]))


def install_lethe(repo, palette):
    install_fighters(repo, lookup(palette, np.arange(1, 240)), "CR36", [("lethe", "29")])
    _, (ramp,) = uwvc.read_uwvc(repo / "models/uw2/voxels/CR36-lethe.uwvc")
    # Include the equipment shades beyond the normal 32 colours.
    colours = [ramp[i] for i in range(35)]
    (repo / "port/uw2/CR36/29/model-palettes.json").write_text(json.dumps([colours]))


def install_imps(repo, palette):
    """Install shared CR04 motion with two palettes and the named Imp rig."""
    table = lookup(palette, np.arange(1, 240))
    for key, variants in [
        ("CR04", [("imp", "0"), ("mongbat", "1")]),
        ("CR04-listener", [("listener", "145")]),
    ]:
        _, colours = uwvc.read_uwvc(repo / "models/uw2/voxels" / f"{key}.uwvc.xz")
        install_fighters(repo, table, "CR04", variants, shared_voxels=key == "CR04")
        for (_, folder), colour in zip(variants, colours, strict=True):
            dest = repo / "port/uw2/CR04" / folder
            ramp = [colour[i] for i in range(32)]
            (dest / "model-palettes.json").write_text(json.dumps([ramp]))


def install_morphius(repo, palette):
    # Match the reviewed pack, excluding the high transfer and reserved slots.
    table = lookup(palette, np.arange(1, 240))
    install_fighters(repo, table, "CR05", [("morphius", "30")])
    _, colours = uwvc.read_uwvc(repo / "models/uw2/voxels/CR05-morphius.uwvc")
    ramp = [colours[0][i] for i in range(32)]
    (repo / "port/uw2/CR05/30/model-palettes.json").write_text(json.dumps([ramp]))


def install_named_goblins(repo, palette):
    # Match the reviewed pack, excluding the high transfer and reserved slots.
    table = lookup(palette, np.arange(1, 240))
    groups = {
        "CR06": [("milenus", "16"), ("dripper", "146"), ("rogwump", "147")],
        "CR07": [("borne", "3"), ("freemis", "11"), ("janar", "17")],
    }
    for body, goblins in groups.items():
        install_fighters(repo, table, body, goblins)
        for name, identity in goblins:
            _, colours = uwvc.read_uwvc(repo / f"models/uw2/voxels/{body}-{name}.uwvc")
            ramp = [colours[0][i] for i in range(32)]
            (repo / "port/uw2" / body / identity / "model-palettes.json").write_text(json.dumps([ramp]))


def install_felines(repo, palette):
    """Install the shared DOS slots and individual named coats."""
    table = lookup(palette, np.arange(1, 240))
    _, colours = uwvc.read_uwvc(repo / "models/uw2/voxels/CR12.uwvc.xz")
    cats = [("snow-cat", "0"), ("trilkhun", "1")]
    install_fighters(repo, table, "CR12", cats, shared_voxels=True)
    for (_, folder), colour in zip(cats, colours, strict=True):
        dest = repo / "port/uw2/CR12" / folder
        ramp = [colour[i] for i in range(32)]
        (dest / "model-palettes.json").write_text(json.dumps([ramp]))

    named = [("blackie", "53"), ("josie", "54"), ("beauty", "55")]
    install_fighters(repo, table, "CR12", named)
    for name, folder in named:
        _, (colour,) = uwvc.read_uwvc(repo / f"models/uw2/voxels/CR12-{name}.uwvc")
        dest = repo / "port/uw2/CR12" / folder
        ramp = [colour[i] for i in range(32)]
        (dest / "model-palettes.json").write_text(json.dumps([ramp]))


def install_talorids(repo, palette):
    """Keep the red flash and the nimbus highlights on their reviewed DOS ramps."""
    base = lookup(palette, np.arange(1, 240))
    for name, folder, accents in [
        ("talorid", "0", [76, 74, 33]),
        ("vorz-ductosnore", "153", [88, 87, 33, 29, 27]),
        ("historian", "156", [155, 152, 33]),
    ]:
        shared = folder == "0"
        stem = "CR15" if shared else "CR15-" + name
        _, (colour,) = uwvc.read_uwvc(repo / f"models/uw2/voxels/{stem}.uwvc")
        ramp = [colour[i] for i in range(32)]
        table = bytearray(base)
        for slot, index in enumerate(accents, start=2):
            r, g, b = np.rint(np.asarray(ramp[slot], dtype=float) * 31 / 255).astype(int)
            table[r + 32 * g + 1024 * b] = index
        install_fighters(repo, table, "CR15", [(name, folder)], shared_voxels=shared)
        dest = repo / "port/uw2/CR15" / folder
        (dest / "model-palettes.json").write_text(json.dumps([ramp]))


def install_sentinel(repo, palette):
    # Match the reviewed pack, excluding the high transfer and reserved slots.
    table = lookup(palette, np.arange(1, 240))
    install_fighters(repo, table, "CR22", [("sentinel-868", "74")])
    _, colours = uwvc.read_uwvc(repo / "models/uw2/voxels/CR22-sentinel-868.uwvc")
    ramp = [colours[0][i] for i in range(32)]
    (repo / "port/uw2/CR22/74/model-palettes.json").write_text(json.dumps([ramp]))


def install_great_trolls(repo, palette):
    table = lookup(palette, np.arange(1, 240))
    fighters = [("garg", "4"), ("blog", "101"), ("rawstag", "86")]
    install_fighters(repo, table, "CR20", fighters)
    for name, identity in fighters:
        _, colours = uwvc.read_uwvc(repo / f"models/uw2/voxels/CR20-{name}.uwvc")
        # Slot 32 carries the stone in the extended palette.
        ramp = [colours[0][i] for i in range(35)]
        folder = repo / "port/uw2/CR20" / identity
        (folder / "model-palettes.json").write_text(json.dumps([ramp]))


def install_goblins(repo, palette):
    for body, name in (("CR06", "unarmoured-goblin"), ("CR07", "armoured-goblin")):
        # Match the tested Godot pack. Keep smooth colours in the goblin ramp.
        _, colours = uwvc.read_uwvc(repo / "models/uw2/voxels" / (body + ".uwvc"))
        ramp = [colours[0][i] for i in range(32)]
        # Exclude transparent, black and shadow slots from the smooth lookup.
        slots = cKDTree(palette[1:249]).query(ramp[2:31])[1] + 1
        table = lookup(palette, slots)
        install_fighters(repo, table, body, [(name, "0")], shared_voxels=True)
        dest = repo / "port/uw2" / body / "0"
        (dest / "model-palettes.json").write_text(json.dumps([ramp]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("uw2", type=Path, help="UW2 folder containing DATA/PALS.DAT")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / "port/uw2/CR30"
    palette = main_palette(args.uw2)
    table = lookup(palette)
    install_small_creatures(root.parents[2], palette, args.uw2)
    install_lethe(root.parents[2], palette)
    (root.parent / "CR37/colours.lut").write_bytes(table)
    install_imps(root.parents[2], palette)
    install_morphius(root.parents[2], palette)
    install_named_goblins(root.parents[2], palette)
    install_felines(root.parents[2], palette)
    install_talorids(root.parents[2], palette)
    install_sentinel(root.parents[2], palette)
    install_great_trolls(root.parents[2], palette)
    install_goblins(root.parents[2], palette)
    for mesh in sorted(root.glob("*/0-smooth.glb")):
        voxels = mesh.with_name("motion.vox")
        data = gzip.decompress(mesh.with_name("motion.vox.gz").read_bytes())
        if not data.startswith(b"UWVX\x01"):
            raise ValueError(f"Invalid voxel data for {mesh.parent.name}")
        voxels.write_bytes(data)
        target = mesh.with_name("colours.lut")
        target.write_bytes(table)
        print(target)
    install_fighters(root.parents[2], table, "CR16", (
        ("molloy", "24"), ("helena", "25"), ("trystero", "26"),
        ("reef", "28"), ("silanus", "34"), ("beatrice", "73"),
    ))
    install_fighters(root.parents[2], table, "CR26", (
        ("praecor-loth", "32"), ("prinx", "81"), ("elster", "88"), ("zoranthus", "96"),
        ("zogith", "97"), ("merzan", "105"), ("nystul", "130"), ("nelson", "139"),
    ))
    install_fighters(root.parents[2], table, "CR31", (
        ("julia", "135"), ("mors-gotha", "47"), ("syria", "168"),
        ("guard", "149"), ("warrior", "warrior"),
    ))
    install_fighters(root.parents[2], table, "CR32", (
        ("patterson", "140"), ("charles", "131"),
        ("feridwyn", "143"), ("fissif", "128"),
    ))
    # The compatibility renderer turns index 11 orange on dark trousers.
    navy = table.replace(bytes([11]), bytes([237]))
    install_fighters(root.parents[2], navy, "CR32", (
        ("bishop", "6"), ("marcus", "7"), ("felix", "8"),
        ("ogri", "43"), ("chirl", "52"), ("aron", "56"), ("bishay", "57"),
        ("krilner", "100"), ("ochre", "ochre"),
        ("mokpo", "72"), ("mokpo-ethereal", "80"),
    ))
    install_fighters(root.parents[2], navy, "CR33", (
        ("nell", "138"), ("nanna", "137"), ("mystell", "44"), ("mystell-ethereal", "82"),
    ))
    # Keep Kintara's dark blue tunic on the three tested navy shades.
    kintara = bytearray(navy)
    for blue in range(6, 32):
        for green in range(6):
            for red in range(6):
                if blue >= max(red, green) + 3:
                    kintara[blue * 1024 + green * 32 + red] = 238 if blue < 8 else 229 if blue < 10 else 225
    install_fighters(root.parents[2], kintara, "CR33", (("kintara", "42"),))
