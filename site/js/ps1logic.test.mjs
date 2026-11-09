// Tests of the PlayStation page's list: node --test site/js/
import { test } from "node:test";
import assert from "node:assert/strict";
import { entries, orderClips, label, levelsText, matches, find } from "./ps1logic.js";

const INDEX = [
  { file: "66-gazer-level4.glb", object_id: "0x66", name: "gazer", levels: [4], clips: { death: 3, "combat idle": 7 } },
  { file: "66-gazer-level2.glb", object_id: "0x66", name: "gazer", levels: [2, 3, 5], clips: { "combat idle": 7 } },
  { file: "4f-creature-level7.glb", object_id: "0x4f", name: "", levels: [7], clips: {} },
  { file: "objects/model03-stone.glb", bank_model: 3, object_ids: ["0x013", "0x153"], names: ["stone", "large boulder"] },
];

test("one entry per creature type, its versions in level order, then the objects", () => {
  const list = entries(INDEX);
  assert.deepEqual(list.map(e => e.key), ["0x4f", "0x66", "model3"]);
  assert.deepEqual(list[1].versions.map(v => v.file), ["66-gazer-level2.glb", "66-gazer-level4.glb"]);
  assert.deepEqual(list[1].versions[1].clips, ["combat idle", "death"]);
  assert.equal(list[2].id, "0x013, 0x153");
});
test("clips in the slots' order", () => assert.deepEqual(orderClips(["death", "bash", "idle", "combat idle"]),
  ["combat idle", "idle", "bash", "death"]));
test("labels and levels", () => {
  const list = entries(INDEX);
  assert.equal(label(list[0]), "unnamed creature");
  assert.equal(label(list[2]), "stone");
  assert.equal(levelsText([7]), "level 7");
  assert.equal(levelsText([2, 3]), "levels 2, 3");
  assert.equal(levelsText([]), "");
});
test("search by name, id or another object's name", () => {
  const [, gazer, stone] = entries(INDEX);
  assert.ok(matches(gazer, "GAZ") && matches(gazer, "0x66") && matches(stone, "boulder") && !matches(stone, "gazer"));
});
test("a file picks its entry and version", () => {
  const list = entries(INDEX);
  assert.deepEqual(find(list, "66-gazer-level4.glb"), { entry: list[1], version: 1 });
  assert.deepEqual(find(list, "nothing.glb"), { entry: list[0], version: 0 });
});
