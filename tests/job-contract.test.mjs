import test from "node:test";
import assert from "node:assert/strict";
import { normalizeJob, assertNoSensitiveMaterial } from "../src/job-contract.mjs";

const validJob = {
  requestId: "labrun-request-001",
  sourceRepository: "znth8/labrun",
  sourceVisibility: "public",
  sourceCommit: "0123456789abcdef0123456789abcdef01234567",
  dataClass: "synthetic",
  task: "build",
  timeoutSeconds: 300,
  costPolicy: "zero",
  networkAccess: "none"
};

test("normalizes an immutable public synthetic job", () => {
  const job = normalizeJob(validJob);
  assert.equal(job.protocol, "LABRUN-JOB/1");
  assert.equal(job.task, "build");
  assert.match(job.idempotencyKey, /^[a-f0-9]{64}$/);
});

test("denies private source until COVEN integration exists", () => {
  assert.throws(
    () => normalizeJob({ ...validJob, sourceVisibility: "private" }),
    /PRIVATE_SOURCE_REQUIRES_COVEN_GATE/
  );
});

test("denies mutable refs", () => {
  assert.throws(
    () => normalizeJob({ ...validJob, sourceCommit: "main" }),
    /IMMUTABLE_SHA/
  );
});

test("denies unapproved tasks", () => {
  assert.throws(
    () => normalizeJob({ ...validJob, task: "deploy" }),
    /TASK_NOT_ALLOWLISTED/
  );
});

test("rejects sensitive key names and credential-like values", () => {
  assert.throws(
    () => assertNoSensitiveMaterial({ api_token: "not-a-real-token" }),
    /SENSITIVE_FIELD/
  );
  assert.throws(
    () => assertNoSensitiveMaterial({ note: "Bearer abcdefghijklmnop" }),
    /SECRET_LIKE_VALUE/
  );
});
