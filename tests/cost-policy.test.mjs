import test from "node:test";
import assert from "node:assert/strict";
import { evaluateComputePolicy } from "../src/cost-policy.mjs";

test("allows only the related public hosted zero-cost path", () => {
  assert.deepEqual(
    evaluateComputePolicy({ relatedProjectUse: true }),
    { allowed: true, reason: "PUBLIC_HOSTED_ZERO_COST_PATH" }
  );
});

test("denies unrelated use", () => {
  assert.equal(
    evaluateComputePolicy({ relatedProjectUse: false }).allowed,
    false
  );
});

test("denies paid fallback or non-zero estimated cost", () => {
  assert.equal(
    evaluateComputePolicy({ relatedProjectUse: true, paidFallback: true }).allowed,
    false
  );
  assert.equal(
    evaluateComputePolicy({ relatedProjectUse: true, estimatedCostMinor: 1 }).allowed,
    false
  );
});
