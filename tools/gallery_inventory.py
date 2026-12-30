"""Refresh item coverage and UW2 props from local game installs, after object_pages.py."""
import json
import sys
from pathlib import Path

from PIL import Image

from object_pages import display_pair
from uwmodels import game, sprites, thumbs

PROPS = (138, 139, 144, 148)


def generate(uw1, uw2):
    dst = Path("site/data/objects")
    index = dst / "index.json"
    pages = [p for p in json.loads(index.read_text())
             if p["game"] != "uw2" or int(p["id"][3:], 16) not in PROPS]
    original = {r["id"] for r in json.loads(Path("models/uw1/manifest.json").read_text())}
    inventory = {}
    for title, folder in (("uw1", uw1), ("uw2", uw2)):
        names = game.object_names(folder)
        icons = sprites.read_gr(folder)
        refs = Path("site/sprites") / title / "items"
        inventory[title] = {}
        # Exclude CRIT actors, unnamed slots and logic/effect records.
        for i in (*range(64), *range(128, 384)):
            icon = Image.fromarray(icons[i])
            if not names[i] or not icon.getbbox():
                continue
            mid = f"OBJ{i:03x}"
            inventory[title][mid] = names[i][0].upper() + names[i][1:]
            if title == "uw1" and mid in original:
                continue
            icon.save(refs / (mid + ".png"))
    palette = game.main_palette(uw2)
    for mid in [f"OBJ{i:03x}" for i in PROPS] + ["OBJ08a-body", "OBJ08a-lid"]:
        stem = dst / "uw2" / mid
        display_pair(Path("port/uw2") / mid, stem, palette)
        if "-" not in mid:
            thumbs.render(stem.with_suffix(".uwvc")).save(stem.with_suffix(".png"))
            pages.append(dict(game="uw2", id=mid, name=inventory["uw2"][mid], flat=False, prop=True))
    index.write_text(json.dumps(pages, indent=2) + "\n")
    (dst / "inventory.json").write_text(json.dumps(inventory, indent=2) + "\n")


if __name__ == "__main__":
    generate(*map(Path, sys.argv[1:]))
