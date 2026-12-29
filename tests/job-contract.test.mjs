import test from "node:test";
import assert from "node:assert/strict";
import { normalizeJob, assertNoSensitiveMaterial } from "../src/job-contract.mjs";

const validJob = {
  requestId: "labrun-request-001",
  sourceRepository: "znth8/labrun",
  sourceCommit: "0123456789abcdef0123456789abcdef01234567",
  dataClass: "synthetic",
  task: "build",
  timeoutSeconds: 300,
  costPolicy: "zero",
  networkAccess: "none"
};

const verifiedSource = {
  repositoryId: 1515991158,
  fullName: "znth8/labrun",
  visibility: "public",
  commitSha: validJob.sourceCommit
};

test("normalizes an immutable public synthetic job after source verification", () => {
  const job = normalizeJob(validJob, verifiedSource);
  assert.equal(job.protocol, "LABRUN-JOB/1");
  assert.equal(job.task, "build");
  assert.match(job.idempotencyKey, /^[a-f0-9]{64}$/);
});

test("denies missing or mismatched public source verification", () => {
  assert.throws(
    () => normalizeJob(validJob),
    /SOURCE_NOT_VERIFIED_PUBLIC/
  );
  assert.throws(
    () => normalizeJob(validJob, { ...verifiedSource, visibility: "private" }),
    /SOURCE_NOT_VERIFIED_PUBLIC/
  );
  assert.throws(
    () => normalizeJob(validJob, { ...verifiedSource, commitSha: "main" }),
    /SOURCE_NOT_VERIFIED_PUBLIC/
  );
});

test("denies mutable refs", () => {
  assert.throws(
    () => normalizeJob({ ...validJob, sourceCommit: "main" }, verifiedSource),
    /IMMUTABLE_SHA/
  );
});

test("denies unapproved tasks", () => {
  assert.throws(
    () => normalizeJob({ ...validJob, task: "deploy" }, verifiedSource),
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
