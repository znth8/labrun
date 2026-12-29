import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  createArtifactManifest,
  validateArtifactManifest,
  verifyArtifactPayload
} from "../src/artifact-manifest.mjs";

const fixturePath = new URL("./fixtures/labrun-artifact-v1.manifest.json", import.meta.url);
const payloadPath = new URL("./fixtures/synthetic-build-summary.json", import.meta.url);
const expected = JSON.parse(readFileSync(fixturePath, "utf8"));
const payload = readFileSync(payloadPath);

function createFixtureManifest(overrides = {}) {
  return createArtifactManifest({
    artifactId: expected.artifactId,
    artifactVersion: expected.artifactVersion,
    dataClassification: expected.dataClassification,
    sourceCommitSha: expected.source.commitSha,
    requestId: expected.task.requestId,
    taskType: expected.task.type,
    workflowRunId: expected.provenance.workflowRunId,
    workflowRunAttempt: expected.provenance.workflowRunAttempt,
    payloadFileName: expected.payload.fileName,
    payloadMediaType: expected.payload.mediaType,
    payloadBytes: payload,
    ...overrides
  });
}

test("creates the exact v1 synthetic fixture accepted by KIT", () => {
  const actual = createFixtureManifest();
  assert.deepEqual(actual, expected);
  assert.equal(validateArtifactManifest(actual), actual);
  assert.deepEqual(verifyArtifactPayload(actual, payload), {
    valid: true,
    sha256: expected.payload.sha256,
    sizeBytes: 111
  });
});

test("rejects private data classification when building a manifest", () => {
  assert.throws(
    () => createFixtureManifest({ dataClassification: "private" }),
    /ARTIFACT_DATA_CLASS_NOT_ALLOWED/
  );
});

test("rejects arbitrary task types when building a manifest", () => {
  assert.throws(
    () => createFixtureManifest({ taskType: "deploy" }),
    /ARTIFACT_TASK_INVALID/
  );
});

test("rejects invalid source commits and request identities", () => {
  assert.throws(
    () => createFixtureManifest({ sourceCommitSha: "not-a-commit" }),
    /ARTIFACT_SOURCE_NOT_ALLOWLISTED/
  );
  assert.throws(
    () => createFixtureManifest({ requestId: "../private" }),
    /ARTIFACT_TASK_INVALID/
  );
});

test("rejects path-bearing payload names", () => {
  assert.throws(
    () => createFixtureManifest({ payloadFileName: "../private.json" }),
    /ARTIFACT_PAYLOAD_METADATA_INVALID/
  );
});

test("rejects digest mismatch and byte-length mismatch", () => {
  const manifest = createFixtureManifest();
  const tampered = Buffer.from(payload);
  tampered[0] ^= 1;
  assert.throws(
    () => verifyArtifactPayload(manifest, tampered),
    /ARTIFACT_PAYLOAD_DIGEST_MISMATCH/
  );
  assert.throws(
    () => verifyArtifactPayload(manifest, Buffer.from("short")),
    /ARTIFACT_PAYLOAD_SIZE_MISMATCH/
  );
});

test("rejects extra fields and malformed provenance", () => {
  const extra = { ...expected, privateSource: "not-allowed" };
  assert.throws(() => validateArtifactManifest(extra), /ARTIFACT_MANIFEST_SHAPE_INVALID/);

  const bad = structuredClone(expected);
  bad.provenance.workflowRunAttempt = 0;
  assert.throws(() => validateArtifactManifest(bad), /ARTIFACT_PROVENANCE_INVALID/);
});

test("rejects non-byte payload values", () => {
  assert.throws(
    () => createFixtureManifest({ payloadBytes: "text" }),
    /ARTIFACT_PAYLOAD_BYTES_INVALID/
  );
});
