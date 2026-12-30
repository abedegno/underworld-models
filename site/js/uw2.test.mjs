import { test } from "node:test";
import assert from "node:assert/strict";
import { portraitFrame, spriteIdentity, viewLabel } from "./uw2.js";

test("an empty portrait cannot borrow its neighbour's image", () => {
  const heads = Uint8Array.of(99, 1,2,0, 15,0,0,0, 15,0,0,0, 21,0,0,0, 4,1,1,1,0,42).subarray(1);
  assert.equal(portraitFrame(heads, 0), undefined);
  assert.deepEqual(portraitFrame(heads, 1), {w:1, h:1, pixels:Uint8Array.of(42)});
  assert.equal(portraitFrame(heads, 2), undefined);
  assert.equal(portraitFrame(heads.subarray(0, 20), 1), undefined);
  assert.equal(portraitFrame(undefined, 1), undefined);
});

test("CR30 labels shared crossbow frames only on sword-only models", () => {
  for (const clip of ["attack_stab", "attack_secondary"]) {
    for (const view of [3, 4, 5]) {
      for (const id of ["geoffrey", "lobar", "relk", "jospur", "green-guard", "orange-guard"])
        assert.match(viewLabel("CR30-" + id, view, clip), /DOS crossbow/);
      for (const id of ["dupre", "iolo", "iolo-ethereal", "dorstag"])
        assert.doesNotMatch(viewLabel("CR30-" + id, view, clip), /DOS crossbow/);
    }
  }
  assert.equal(viewLabel("CR30-geoffrey", 4, "attack_bash"), "(front)");
  assert.equal(viewLabel("CR30-relk", 2, "attack_stab"), "(right)");
  assert.equal(viewLabel("CR31-julia", 4, "attack_stab"), "(front)");
});

test("CR16 named ghosts select their own portrait and DOS palette", () => {
  for (const [name, head, palette] of [
    ["molloy", 23, 0], ["helena", 24, 1], ["trystero", 25, 0],
    ["reef", 27, 1], ["silanus", 33, 0], ["beatrice", 72, 1]
  ]) {
    assert.deepEqual(spriteIdentity({id: "CR16-" + name, slot: 0}), [head, palette]);
  }
  for (const slot of [0, 1, 2]) {
    assert.deepEqual(spriteIdentity({id: "CR16", slot}), [null, slot]);
  }
});

test("named unarmoured goblins resolve their own DOS portraits", () => {
  assert.deepEqual(spriteIdentity({id: "CR06-milenus"}), [15, 0]);
  assert.deepEqual(spriteIdentity({id: "CR06-dripper"}), [145, 0]);
  assert.deepEqual(spriteIdentity({id: "CR06-rogwump"}), [9, 0, "GHED"]);
});

test("Borne uses CHARHEAD 2 without changing the shared armoured goblin", () => {
  assert.deepEqual(spriteIdentity({id: "CR07-borne"}), [2, 0]);
  assert.deepEqual(spriteIdentity({id: "CR07", slot: 0}), [null, 0]);
});

test("Freemis and Janar share GHED 10 and the armoured goblin palette", () => {
  for (const id of ["CR07-freemis", "CR07-janar"]) {
    assert.deepEqual(spriteIdentity({id}), [10, 0, "GHED"]);
  }
});

test("Named Trilkhun share GHED 23 and the golden coat sprite", () => {
  for (const id of ["CR12-blackie", "CR12-josie", "CR12-beauty"]) {
    assert.deepEqual(spriteIdentity({id}), [23, 1, "GHED"]);
  }
});

test("Talorids use three portraits with the same CR15 sprite palette", () => {
  assert.deepEqual(spriteIdentity({id: "CR15"}), [20, 0, "GHED"]);
  assert.deepEqual(spriteIdentity({id: "CR15-vorz-ductosnore"}), [152, 0]);
  assert.deepEqual(spriteIdentity({id: "CR15-historian"}), [155, 0]);
});

test("The Listener uses the Imp palette and his own portrait index", () => {
  assert.deepEqual(spriteIdentity({id: "CR04-listener"}), [144, 0]);
  assert.deepEqual(spriteIdentity({id: "CR04", slot: 1}), [null, 1]);
});

import {readFileSync} from "node:fs";
import {sheetPath} from "./uw2.js";

test("each UW2 appearance has a published sheet with a front view and valid animation frames", () => {
  const manifest = JSON.parse(readFileSync(new URL("../../models/uw2/manifest.json", import.meta.url)));
  for (const [id, group] of Object.entries(manifest)) {
    for (const [slot] of Object.keys(group.smooth).entries()) {
      const path = new URL("../" + sheetPath({id, slot}), import.meta.url);
      const png = readFileSync(new URL(path + ".png"));
      const {frames, sequences} = JSON.parse(readFileSync(new URL(path + ".json")));
      assert.ok(sequences.idle[4].length, id);
      for (const index of Object.values(sequences).flat(2)) {
        const f = frames[index];
        assert.ok(f && f.w && f.h && f.sx + f.w <= png.readUInt32BE(16) &&
                  f.sy + f.h <= png.readUInt32BE(20), id);
      }
    }
  }
});

test("CR37 fish uses the green DOS palette independently of its single voxel palette", () => {
  assert.deepEqual(spriteIdentity({id:"CR37-fish",slot:0}), [null,1]);
  for (const name of ["bare","hound","mouth","eye"])
    assert.deepEqual(spriteIdentity({id:"CR37-"+name,slot:0}), [null,0]);
});

test("Void effects use their encounter palettes", () => {
  assert.deepEqual(spriteIdentity({id:"CR37-lightning",slot:0}), [null,1]);
  assert.deepEqual(spriteIdentity({id:"CR37-spiral",slot:0}), [null,0]);
});
