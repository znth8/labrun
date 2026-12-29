import test from "node:test";
import assert from "node:assert/strict";
import { COVEN_GATE_STATUS, requireCovenApproval } from "../src/coven-gate.mjs";

test("reports COVEN remote authorization as unavailable", () => {
  assert.equal(COVEN_GATE_STATUS.connected, false);
  assert.equal(COVEN_GATE_STATUS.state, "BLOCKED");
});

test("denies remote jobs until COVEN provides an authenticated grant service", () => {
  assert.throws(
    () => requireCovenApproval({ allowed: true }),
    /COVEN_AUTHORIZATION_UNAVAILABLE/
  );
});
