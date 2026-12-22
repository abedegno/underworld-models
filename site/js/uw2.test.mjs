import { test } from "node:test";
import assert from "node:assert/strict";
import { portraitFrame } from "./uw2.js";

test("an empty portrait cannot borrow its neighbour's image", () => {
  const heads = Uint8Array.of(99, 1,2,0, 15,0,0,0, 15,0,0,0, 21,0,0,0, 4,1,1,1,0,42).subarray(1);
  assert.equal(portraitFrame(heads, 0), undefined);
  assert.deepEqual(portraitFrame(heads, 1), {w:1, h:1, pixels:Uint8Array.of(42)});
  assert.equal(portraitFrame(heads, 2), undefined);
  assert.equal(portraitFrame(heads.subarray(0, 20), 1), undefined);
  assert.equal(portraitFrame(undefined, 1), undefined);
});
