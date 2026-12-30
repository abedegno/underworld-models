import {test} from "node:test";
import assert from "node:assert/strict";
import {reviewList, reviewParams} from "./review.mjs";

test("review follows filtered pack order and keeps game-specific object IDs separate", () => {
  const models = ["uw2item", "item", "item", "item"].map((kind, i) =>
    ({kind, id:"OBJ0b7", name:"Popcorn", key:i, pack:i !== 2, batch:i < 3 ? "items22" : undefined}));
  const filters = reviewParams(new URLSearchParams("q=POPCORN&pack=1&status=items22&id=old&view=smooth"));
  assert.equal(filters.size, 3);
  assert.deepEqual(reviewList(models, "item", filters), [models[1]]);
});

test("V1 review sorts by original names and flags models with no V1", () => {
  const models = ["Z", "A", "M"].map((name, i) => ({
    kind:"creature", name, version:2, v1:i === 2 ? null : {name, key:i}
  }));
  const list = reviewList(models, "creature", new URLSearchParams("version=1"));
  assert.deepEqual(list.filter(m => !m.missing).map(m=>m.key), [1, 0]);
  assert.equal(list[1].legacy, true);
});

test("key review follows recipe order and excludes matching UW2 IDs", () => {
  const models = ["OBJ0e7", "OBJ0e1", "OBJ0e3"].map(id => ({kind:"item", batch:"keys", id}));
  models.push({kind:"uw2item", id:"OBJ0e1"}, {kind:"item", id:"OBJ0e0"});
  const list = reviewList(models, "item", new URLSearchParams("status=keys"));
  assert.deepEqual(list.map(m => m.id), ["OBJ0e1", "OBJ0e3", "OBJ0e7"]);
});
