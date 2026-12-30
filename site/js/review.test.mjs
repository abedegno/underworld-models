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
