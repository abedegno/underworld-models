import json
import re
import sys
from pathlib import Path

import pytest

from check_repo import MAX_BYTES
from synth import AUX, PAL, TYPES, make_repo
from uwmodels import export, thumbs

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "site"))
import build  # noqa: E402


@pytest.fixture
def repo(tmp_path):
    src, repo = make_repo(tmp_path)
    shutil_site(repo)
    export.run(None, src, repo, pal=PAL, aux_for=AUX.get, types=TYPES)
    (repo / "site/thumbs/uw1").mkdir(parents=True, exist_ok=True)
    (repo / "shots/uw1").mkdir(parents=True, exist_ok=True)
    for p in (repo / "site/data/uw1").glob("*.uwvc"):
        img = thumbs.render(p, px=128)
        img.save(repo / f"site/thumbs/uw1/{p.stem}.png")
        img.save(repo / f"shots/uw1/{p.stem}.png")
    return repo


def shutil_site(repo):
    import shutil
    shutil.copytree(ROOT / "site", repo / "site", ignore=shutil.ignore_patterns("data", "thumbs", "__pycache__"))


def models(out):
    return json.loads((out / "data/models.json").read_text())


def test_models_json_complete(repo, tmp_path):
    out = tmp_path / "out"
    assert build.build(repo, out) == []
    ms = models(out)
    assert {m["id"] for m in ms} == {"OBJ090", "OBJ0c1", "CR00"}
    for m in ms:
        for k in ("thumb", "shot", "voxels", "download"):
            assert (out / m[k]).exists(), (m["id"], k)
        assert (m["smooth"] is None) == (m["id"] == "OBJ0c1")
        if m["smooth"]:
            assert (out / m["smooth"]).exists()
    cr = next(m for m in ms if m["id"] == "CR00")
    assert cr["clips"] == ["idle", "walking"] and len(cr["colourings"]) == 2
    assert all((out / c["texture"]).exists() for c in cr["colourings"])
    assert next(m for m in ms if m["id"] == "OBJ0c1")["download"].endswith("voxels/OBJ0c1.vox")


def test_playstation_models_copied(repo, tmp_path):
    (repo / "ps1/uw1/objects").mkdir(parents=True)
    (repo / "ps1/uw1/index.json").write_text('[{"file": "objects/model05-barrel.glb", "bank_model": 5}]')
    (repo / "ps1/uw1/objects/model05-barrel.glb").write_bytes(b"glTF")
    out = tmp_path / "out"
    assert build.build(repo, out) == []
    assert (out / "ps1/uw1/index.json").exists() and (out / "ps1/uw1/objects/model05-barrel.glb").exists()
    assert (out / "ps1.html").exists() and (out / "js/ps1.js").exists()
    assert 'href="ps1.html"' in (out / "index.html").read_text()


def test_broken_variant_skipped(repo, tmp_path):
    good, bad = repo / "variants/uw1/shiny", repo / "variants/uw1/broken"
    for d in (good, bad):
        d.mkdir(parents=True)
    (good / "variant.json").write_text('{"name": "shiny", "author": "someone", "of": ["OBJ090"]}')
    (bad / "variant.json").write_text('{"name": "broken", "author": "someone", "of": ["OBJ090"]}')
    import shutil
    shutil.copyfile(repo / "models/uw1/editable/OBJ090.glb", good / "OBJ090.glb")
    for sub in ("site/data/uw1/variants/shiny", "site/thumbs/uw1/variants/shiny"):
        (repo / sub).mkdir(parents=True)
    shutil.copyfile(repo / "site/data/uw1/OBJ090.uwvc", repo / "site/data/uw1/variants/shiny/OBJ090.uwvc")
    shutil.copyfile(repo / "site/thumbs/uw1/OBJ090.png", repo / "site/thumbs/uw1/variants/shiny/OBJ090.png")
    out = tmp_path / "out"
    report = build.build(repo, out)
    assert len(report) == 1 and "broken/OBJ090" in report[0] and "OBJ090.glb" in report[0]
    keys = [m["key"] for m in models(out)]
    assert "shiny/OBJ090" in keys and "broken/OBJ090" not in keys
    v = next(m for m in models(out) if m["key"] == "shiny/OBJ090")
    assert v["variant_of"] == "lantern" and (out / v["smooth"]).exists()


def test_scripts_pinned():
    for page in (ROOT / "site").glob("*.html"):
        text = page.read_text()
        urls = re.findall(r'(?:src|href)="(https?://[^"]+)"', text) + re.findall(r'"(https://cdn[^"]+)"', text)
        for url in urls:
            if "cdn" in url or url.endswith(".js"):
                assert re.search(r"@\d+\.\d+\.\d+/", url), (page.name, url)


def test_site_files_within_repo_limit(repo, tmp_path):
    out = tmp_path / "out"
    build.build(repo, out)
    assert all(p.stat().st_size <= MAX_BYTES for p in out.rglob("*") if p.is_file())


def test_broken_variants_never_stop_the_build(repo, tmp_path):
    import shutil
    a, b, c = (repo / f"variants/uw1/{n}" for n in ("cut", "listy", "badvox"))
    for d in (a, b, c):
        d.mkdir(parents=True)
    good = (repo / "models/uw1/editable/OBJ090.glb").read_bytes()
    (a / "variant.json").write_text('{"name": "cut", "of": ["OBJ090"]}')
    (a / "OBJ090.glb").write_bytes(good[:30])   # a truncated glb
    (b / "variant.json").write_text('["OBJ090"]')   # json, but not an object
    (c / "variant.json").write_text('{"name": "badvox", "of": ["CR00"]}')
    shutil.copyfile(repo / "models/uw1/editable/OBJ090.glb", c / "CR00.glb")   # no clips: the voxels give them
    for n, mid in (("cut", "OBJ090"), ("badvox", "CR00")):
        for sub, ext in (("site/data/uw1/variants", ".uwvc"), ("site/thumbs/uw1/variants", ".png")):
            (repo / sub / n).mkdir(parents=True, exist_ok=True)
        (repo / f"site/thumbs/uw1/variants/{n}/{mid}.png").write_bytes((repo / "site/thumbs/uw1/OBJ090.png").read_bytes())
    (repo / "site/data/uw1/variants/cut/OBJ090.uwvc").write_bytes((repo / "site/data/uw1/OBJ090.uwvc").read_bytes())
    (repo / "site/data/uw1/variants/badvox/CR00.uwvc").write_bytes(b"UWVC\x01")   # truncated
    out = tmp_path / "out"
    report = build.build(repo, out)
    assert len(report) == 3, report
    assert {m["id"] for m in models(out)} == {"OBJ090", "OBJ0c1", "CR00"}


def with_sprites(repo):
    import numpy as np
    from uwmodels import spritesheet
    from uwmodels.sprites import Frame
    f = Frame(2, 2, 1, 2, np.ones((2, 2), np.uint8))
    aux = np.stack([np.arange(32), np.arange(32)]).astype(np.uint8)
    spritesheet.export(None, repo, pal=PAL, body_reader=lambda b: ({"idle_front": [0] + [-1] * 7}, aux, [f]),
                       icons=[np.zeros((4, 4, 4), np.uint8)] * 256)


def test_models_json_has_sprites(repo, tmp_path):
    with_sprites(repo)
    out = tmp_path / "out"
    build.build(repo, out)
    ms = {m["id"]: m for m in models(out)}
    assert ms["CR00"]["sprite"] == {"json": "sprites/uw1/CR00.json"}
    assert [c["aux"] for c in ms["CR00"]["colourings"]] == [0, 1]   # picks the colouring's sprite sheet
    assert ms["OBJ090"]["sprite"] == {"image": "sprites/uw1/OBJ090.png", "scale": 0.02}
    for m in ms.values():
        s = m["sprite"]
        assert (out / (s.get("json") or s["image"])).exists()


def test_missing_sprite_is_null(repo, tmp_path):
    with_sprites(repo)
    (repo / "site/sprites/uw1/CR00.json").unlink()
    out = tmp_path / "out"
    assert build.build(repo, out) == []
    ms = {m["id"]: m for m in models(out)}
    assert ms["CR00"]["sprite"] is None and ms["OBJ090"]["sprite"] is not None


def test_uw2_archived_voxels(repo, tmp_path):
    import gzip
    import lzma

    root = repo / "models/uw2"
    root.mkdir(parents=True, exist_ok=True)
    original = (repo / "site/data/uw1/CR00.uwvc").read_bytes()
    (root / "sample.uwvc.xz").write_bytes(lzma.compress(original))
    (root / "sample.glb").write_bytes((repo / "models/uw1/editable/CR00.glb").read_bytes())
    group = dict(status="Combat review", uwvc="sample.uwvc.xz",
                 smooth={"sample": dict(file="sample.glb", animations=["idle"])})
    (root / "manifest.json").write_text(json.dumps({"CR00": group}))
    out = tmp_path / "out"
    build.build(repo, out)
    entry, = json.loads((out / "data/uw2.json").read_text())
    assert entry["voxels"] == "models/uw2/sample.uwvc.gz"
    assert gzip.decompress((out / entry["voxels"]).read_bytes()) == original
    assert (out / entry["thumb"]).is_file()
    assert (out / entry["smooth"]).read_bytes() == (root / "sample.glb").read_bytes()

    commit = "a" * 40
    build.build(repo, out, pages_commit=commit)
    remote, = json.loads((out / "data/uw2.json").read_text())
    url = f"https://raw.githubusercontent.com/abedegno/underworld-models/{commit}/models/uw2/sample.glb"
    assert remote == dict(entry, smooth=url, download=url)
    assert not (out / entry["smooth"]).exists()
    assert gzip.decompress((out / remote["voxels"]).read_bytes()) == original
    assert (out / remote["thumb"]).is_file()

    group["uwvc"] = "sample.uwvc.gz"
    (root / group["uwvc"]).write_bytes(gzip.compress(original))
    (root / "manifest.json").write_text(json.dumps({"CR00": group}))
    build.build(repo, out, pages_commit=commit)
    direct, = json.loads((out / "data/uw2.json").read_text())
    assert direct["voxels"] == url.replace("sample.glb", "sample.uwvc.gz")
    assert not (out / remote["voxels"]).exists()
    assert (out / direct["thumb"]).is_file()

    (root / "sample.glb").unlink()
    with pytest.raises(FileNotFoundError):
        build.build(repo, out, pages_commit=commit)


def test_published_object_packs():
    from collections import Counter
    from uwmodels import uwvc

    pages = build.object_pages(ROOT)
    assert Counter(m["pack"] for m in pages) == {"uw1": 25, "uw2": 152}
    assert len({m["key"] for m in pages}) == 177
    keys = [m for m in pages if m.get("batch") == "keys"]
    assert [(m["pack"], m["id"]) for m in keys] == [("uw1", f"OBJ{i:03x}") for i in range(225, 232)]
    commit = "b" * 40
    for local, remote in zip(pages, build.object_pages(ROOT, commit), strict=True):
        url = f"https://raw.githubusercontent.com/abedegno/underworld-models/{commit}/site/{local['smooth']}"
        assert remote == (local if local.get("prop") else dict(local, smooth=url, download=url))
    batch = [m for m in pages if m.get("batch") == "items22"]
    assert Counter(m["pack"] for m in batch) == {"uw1": 3, "uw2": 19}
    originals = [build.faithful(ROOT, row) for row in json.loads(
        (ROOT / "models/uw1/manifest.json").read_text()) if row["kind"] == "item"]
    missing = build.missing_items(ROOT, originals + pages)
    assert Counter(m["kind"] for m in missing if m.get("category") in
                   ("Placed item", "Indirect evidence")) == {"uw2item": 44}
    assert not {(m["kind"], m["id"]) for m in batch}.intersection(
        (m["kind"], m["id"]) for m in missing)
    for m in pages:
        assert m["key"] == f'pack-{m["pack"]}-{m["id"]}'
        assert m["sprite"]["image"] == f'sprites/{m["pack"]}/items/{m["id"]}.png'
        model, colors = uwvc.read_uwvc(ROOT / "site" / m["voxels"])
        cells = model.clips["still"][0]
        assert len(cells) and cells[:, :3].max() < (80 if m.get("prop") else 64)
        assert set(uwvc.used_slots(model)) == set(colors[0])
    for mid in ("OBJ095", "OBJ096"):
        assert (ROOT / f"site/sprites/uw2/items/{mid}.png").exists()
    for ext in ("glb", "uwvc"):
        assert (ROOT / f"site/data/objects/uw2/flame.{ext}").exists()


def test_uw1_versioned_gallery(tmp_path):
    import gzip
    import struct
    from uwmodels.uwvc import read_uwvc

    originals = [build.faithful(ROOT, row) for row in json.loads(
        (ROOT / "models/uw1/manifest.json").read_text()) if row["kind"] == "creature"]
    commit = "a" * 40
    pages = build.versioned_creatures(ROOT, tmp_path, originals, commit)
    assert len(pages) == 32
    assert [m["v1"] for m in pages if m["v1"]] == originals
    assert len(originals) == 26
    assert sum(sum(m["frames"].values()) for m in pages) == 1040
    fighter = next(m for m in pages if m["id"] == "CR21")
    assert fighter["frames"]["draw"] == fighter["frames"]["sheathe"] == 15
    assert "draw" not in fighter["v1"]["clips"]
    for m in pages:
        assert m["version"] == 2 and m["key"] == m["id"]
        assert (ROOT / "site" / m["thumb"]).is_file()
        ref = ROOT / "site" / m["sprite"]["json"]
        sprites = json.loads(ref.read_text())
        for c in m["colourings"]:
            assert (ref.parent / sprites["colourings"][str(c["aux"])]).is_file()
        for seq in (m["sequences"] or {}).values():
            assert all(0 <= i < len(sprites["bounds"]) for i in seq)
        assert commit in m["smooth"] and commit in m["voxels"]
        src = ROOT / "models/uw1/v2"
        data = gzip.decompress((src / (m["id"] + ".glb.gz")).read_bytes())
        assert data[:4] == b"glTF" and len(data) == struct.unpack_from("<I", data, 8)[0]
        size = struct.unpack_from("<I", data, 12)[0]
        glb = json.loads(data[20:20+size])
        assert {a["name"] for a in glb["animations"]} == set(m["clips"])
        path = tmp_path / "frames.uwvc"
        path.write_bytes(gzip.decompress((src / (m["id"] + ".uwvc.gz")).read_bytes()))
        model, colors = read_uwvc(path)
        assert {k: len(v) for k, v in model.clips.items()} == m["frames"]
        assert len(colors) == len(m["colourings"])


def test_missing_gallery_coverage():
    originals = json.loads((ROOT / "models/uw1/manifest.json").read_text())
    entries = originals + build.object_pages(ROOT)
    missing = build.missing_items(ROOT, entries)
    keys = {(m["kind"], m["id"]) for m in missing}
    assert len(keys) == len(missing)
    assert keys.isdisjoint((m["kind"], m["id"]) for m in entries)
    assert ("item", "OBJ08b") in keys
    assert ("uw2item", "OBJ095") not in keys
    assert not any(m["kind"] == "uw2" for m in missing)
    assert all((ROOT / "site" / m["thumb"]).is_file() for m in missing)
    for part in ("body", "lid"):
        for ext in ("glb", "uwvc"):
            assert (ROOT / f"site/data/objects/uw2/OBJ08a-{part}.{ext}").is_file()


def test_void_models(tmp_path):
    rows = build.void_models(ROOT, tmp_path)
    assert [row["voidSequence"] for row in rows] == list(range(1, 8))
    for row in rows:
        for field in ("smooth", "voxels", "thumb"):
            assert (tmp_path / row[field]).is_file()
        model, colors = build.read_uwvc(tmp_path / row["voxels"])
        assert len(model.clips["idle"]) == {3: 144, 5: 7, 6: 1, 7: 1}.get(row["voidSequence"], 32)
        assert set(colors[0]) == set(build.uwvc.used_slots(model))
    remote = build.void_models(ROOT, tmp_path / "pages", "test-sha")
    for row in remote:
        assert row["smooth"].startswith("https://raw.githubusercontent.com/abedegno/underworld-models/test-sha/port/uw2/CR37/")
        assert row["download"] == row["smooth"]
    assert not list((tmp_path / "pages").rglob("*.glb"))
