import test from "node:test";
import assert from "node:assert/strict";
import { isApprovedPublicSource, approvedPublicSources } from "../src/project-policy.mjs";

test("approves only the current public LABRUN repository identity", () => {
  assert.equal(isApprovedPublicSource("znth8/labrun", 1515991158), true);
  assert.equal(isApprovedPublicSource("ZNTH8/LABRUN", 1515991158), true);
});

test("denies unknown names, mismatched repository IDs, and private candidates", () => {
  assert.equal(isApprovedPublicSource("znth8/lab", 1515991158), false);
  assert.equal(isApprovedPublicSource("other/labrun", 1515991158), false);
  assert.equal(isApprovedPublicSource("znth8/labrun", 1), false);
});

test("keeps the allowlist explicit", () => {
  assert.deepEqual(approvedPublicSources(), ["znth8/labrun"]);
});
