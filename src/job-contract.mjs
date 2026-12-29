import { createHash } from "node:crypto";

const ID = /^[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}$/;
const REPOSITORY = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
const COMMIT = /^[a-f0-9]{40}$/i;
const TASKS = new Set(["build", "test"]);
const SENSITIVE_KEY = /(token|secret|password|private.?key|authorization|cookie|credential|access.?key)/i;
const SECRET_VALUE = /(-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bBearer\s+[A-Za-z0-9._~+/-]+=*|\bAKIA[0-9A-Z]{16}\b)/i;

export function assertNoSensitiveMaterial(value) {
  const seen = new Set();

  function visit(current) {
    if (typeof current === "string") {
      if (SECRET_VALUE.test(current)) throw new Error("JOB_SECRET_LIKE_VALUE_FORBIDDEN");
      return;
    }
    if (!current || typeof current !== "object") return;
    if (seen.has(current)) throw new Error("JOB_CIRCULAR_DATA_FORBIDDEN");
    seen.add(current);

    for (const [key, child] of Object.entries(current)) {
      if (SENSITIVE_KEY.test(key)) throw new Error("JOB_SENSITIVE_FIELD_FORBIDDEN");
      visit(child);
    }
    seen.delete(current);
  }

  visit(value);
  return true;
}

export function normalizeJob(input, verifiedSource) {
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    throw new Error("JOB_ENVELOPE_INVALID");
  }

  assertNoSensitiveMaterial(input);

  const {
    requestId,
    sourceRepository,
    sourceCommit,
    dataClass,
    task,
    timeoutSeconds = 600,
    costPolicy = "zero",
    networkAccess = "none"
  } = input;

  if (typeof requestId !== "string" || !ID.test(requestId)) {
    throw new Error("JOB_REQUEST_ID_INVALID");
  }
  if (typeof sourceRepository !== "string" || !REPOSITORY.test(sourceRepository)) {
    throw new Error("JOB_SOURCE_REPOSITORY_INVALID");
  }
  if (!COMMIT.test(sourceCommit ?? "")) {
    throw new Error("JOB_SOURCE_COMMIT_MUST_BE_IMMUTABLE_SHA");
  }
  if (
    verifiedSource?.visibility !== "public" ||
    typeof verifiedSource?.repositoryId !== "number" ||
    verifiedSource.fullName?.toLowerCase() !== sourceRepository.toLowerCase() ||
    verifiedSource.commitSha?.toLowerCase() !== sourceCommit.toLowerCase()
  ) {
    throw new Error("SOURCE_NOT_VERIFIED_PUBLIC_AT_IMMUTABLE_COMMIT");
  }
  if (!["public", "synthetic"].includes(dataClass)) {
    throw new Error("JOB_DATA_CLASS_FORBIDDEN");
  }
  if (!TASKS.has(task)) throw new Error("JOB_TASK_NOT_ALLOWLISTED");
  if (!Number.isSafeInteger(timeoutSeconds) || timeoutSeconds < 1 || timeoutSeconds > 900) {
    throw new Error("JOB_TIMEOUT_OUT_OF_RANGE");
  }
  if (costPolicy !== "zero") throw new Error("NON_ZERO_COST_POLICY_FORBIDDEN");
  if (networkAccess !== "none") throw new Error("NETWORK_ACCESS_NOT_ENABLED_IN_FOUNDATION");

  const idempotencyKey = createHash("sha256")
    .update(JSON.stringify([sourceRepository, sourceCommit.toLowerCase(), task]))
    .digest("hex");

  return Object.freeze({
    protocol: "LABRUN-JOB/1",
    requestId,
    sourceRepository,
    sourceCommit: sourceCommit.toLowerCase(),
    dataClass,
    task,
    timeoutSeconds,
    costPolicy,
    networkAccess,
    idempotencyKey
  });
}
