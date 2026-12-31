import { createHash, timingSafeEqual } from "node:crypto";

const MAX_PAYLOAD_BYTES = 25 * 1024 * 1024;
const ALLOWED_MEDIA_TYPES = new Set([
  "application/json",
  "application/zip",
  "application/gzip"
]);
const SOURCE = Object.freeze({
  repository: "znth8/labrun",
  repositoryId: 1515991158,
  visibility: "public"
});

function isPlainObject(value) {
  if (value === null || typeof value !== "object" || Array.isArray(value)) return false;
  const prototype = Object.getPrototypeOf(value);
  return prototype === Object.prototype || prototype === null;
}

function hasExactKeys(value, expected) {
  if (!isPlainObject(value)) return false;
  const keys = Object.keys(value);
  return keys.length === expected.length && expected.every((key) => Object.hasOwn(value, key));
}

function fail(code) {
  throw new Error(code);
}

function isText(value, pattern, maxLength) {
  return typeof value === "string" && value.length > 0 &&
    value.length <= maxLength && pattern.test(value);
}

function digest(bytes) {
  return createHash("sha256").update(Buffer.from(bytes)).digest("hex");
}

export function validateArtifactManifest(manifest) {
  if (!hasExactKeys(manifest, [
    "schemaVersion", "artifactId", "artifactVersion", "dataClassification",
    "source", "task", "payload", "provenance"
  ])) fail("ARTIFACT_MANIFEST_SHAPE_INVALID");

  if (manifest.schemaVersion !== 1) fail("ARTIFACT_MANIFEST_VERSION_UNSUPPORTED");
  if (!isText(manifest.artifactId, /^[a-z0-9][a-z0-9._-]{1,63}$/, 64)) {
    fail("ARTIFACT_ID_INVALID");
  }
  if (!isText(manifest.artifactVersion,
    /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?$/, 64)) {
    fail("ARTIFACT_VERSION_INVALID");
  }
  if (!["public", "synthetic"].includes(manifest.dataClassification)) {
    fail("ARTIFACT_DATA_CLASS_NOT_ALLOWED");
  }

  const source = manifest.source;
  if (!hasExactKeys(source, ["repository", "repositoryId", "visibility", "commitSha"]) ||
      source.repository !== SOURCE.repository ||
      source.repositoryId !== SOURCE.repositoryId ||
      source.visibility !== SOURCE.visibility ||
      !isText(source.commitSha, /^[a-f0-9]{40}$/, 40)) {
    fail("ARTIFACT_SOURCE_NOT_ALLOWLISTED");
  }

  const task = manifest.task;
  if (!hasExactKeys(task, ["requestId", "type", "result"]) ||
      !isText(task.requestId, /^[A-Za-z0-9][A-Za-z0-9._:-]*$/, 128) ||
      !["build", "test"].includes(task.type) ||
      task.result !== "succeeded") {
    fail("ARTIFACT_TASK_INVALID");
  }

  const payload = manifest.payload;
  if (!hasExactKeys(payload, ["fileName", "mediaType", "sizeBytes", "sha256"]) ||
      !isText(payload.fileName, /^[A-Za-z0-9][A-Za-z0-9._-]*$/, 128) ||
      payload.fileName.includes("..") ||
      !ALLOWED_MEDIA_TYPES.has(payload.mediaType) ||
      !Number.isSafeInteger(payload.sizeBytes) ||
      payload.sizeBytes < 1 ||
      payload.sizeBytes > MAX_PAYLOAD_BYTES ||
      !isText(payload.sha256, /^[a-f0-9]{64}$/, 64)) {
    fail("ARTIFACT_PAYLOAD_METADATA_INVALID");
  }

  const provenance = manifest.provenance;
  if (!hasExactKeys(provenance, ["builder", "workflowRunId", "workflowRunAttempt"]) ||
      provenance.builder !== "labrun" ||
      !Number.isSafeInteger(provenance.workflowRunId) ||
      provenance.workflowRunId < 1 ||
      !Number.isSafeInteger(provenance.workflowRunAttempt) ||
      provenance.workflowRunAttempt < 1 ||
      provenance.workflowRunAttempt > 10) {
    fail("ARTIFACT_PROVENANCE_INVALID");
  }

  return manifest;
}

export function createArtifactManifest(input) {
  const required = [
    "artifactId", "artifactVersion", "dataClassification", "sourceCommitSha",
    "requestId", "taskType", "workflowRunId", "workflowRunAttempt",
    "payloadFileName", "payloadMediaType", "payloadBytes"
  ];
  if (!hasExactKeys(input, required)) fail("ARTIFACT_BUILD_INPUT_INVALID");
  if (!(input.payloadBytes instanceof Uint8Array)) fail("ARTIFACT_PAYLOAD_BYTES_INVALID");

  const bytes = Buffer.from(input.payloadBytes);
  if (bytes.byteLength < 1 || bytes.byteLength > MAX_PAYLOAD_BYTES) {
    fail("ARTIFACT_PAYLOAD_SIZE_INVALID");
  }

  const manifest = {
    schemaVersion: 1,
    artifactId: input.artifactId,
    artifactVersion: input.artifactVersion,
    dataClassification: input.dataClassification,
    source: {
      repository: SOURCE.repository,
      repositoryId: SOURCE.repositoryId,
      visibility: SOURCE.visibility,
      commitSha: input.sourceCommitSha
    },
    task: {
      requestId: input.requestId,
      type: input.taskType,
      result: "succeeded"
    },
    payload: {
      fileName: input.payloadFileName,
      mediaType: input.payloadMediaType,
      sizeBytes: bytes.byteLength,
      sha256: digest(bytes)
    },
    provenance: {
      builder: "labrun",
      workflowRunId: input.workflowRunId,
      workflowRunAttempt: input.workflowRunAttempt
    }
  };

  return validateArtifactManifest(manifest);
}

export function verifyArtifactPayload(manifest, bytes) {
  validateArtifactManifest(manifest);
  if (!(bytes instanceof Uint8Array)) fail("ARTIFACT_PAYLOAD_BYTES_INVALID");

  const payload = Buffer.from(bytes);
  if (payload.byteLength !== manifest.payload.sizeBytes) {
    fail("ARTIFACT_PAYLOAD_SIZE_MISMATCH");
  }

  const actual = Buffer.from(digest(payload), "hex");
  const expected = Buffer.from(manifest.payload.sha256, "hex");
  if (actual.length !== expected.length || !timingSafeEqual(actual, expected)) {
    fail("ARTIFACT_PAYLOAD_DIGEST_MISMATCH");
  }

  return Object.freeze({
    valid: true,
    sha256: manifest.payload.sha256,
    sizeBytes: payload.byteLength
  });
}
