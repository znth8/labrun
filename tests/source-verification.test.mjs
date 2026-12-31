import test from "node:test";
import assert from "node:assert/strict";
import { verifyPublicSource } from "../src/source-verification.mjs";

function response(ok, value) {
  return { ok, async json() { return value; } };
}

test("verifies public repository and exact commit without an API token", async () => {
  const commit = "0123456789abcdef0123456789abcdef01234567";
  const calls = [];
  const fetchImpl = async (url, options) => {
    calls.push({ url, options });
    if (url.endsWith("/repos/znth8/labrun")) {
      return response(true, {
        id: 1515991158,
        full_name: "znth8/labrun",
        private: false,
        visibility: "public"
      });
    }
    return response(true, { sha: commit });
  };

  const result = await verifyPublicSource({
    repository: "znth8/labrun",
    commitSha: commit,
    fetchImpl
  });

  assert.equal(result.visibility, "public");
  assert.equal(result.commitSha, commit);
  assert.equal(calls.length, 2);
  assert.equal("authorization" in calls[0].options.headers, false);
  assert.equal("authorization" in calls[1].options.headers, false);
});

test("rejects a private repository", async () => {
  await assert.rejects(
    verifyPublicSource({
      repository: "owner/private-project",
      commitSha: "0123456789abcdef0123456789abcdef01234567",
      fetchImpl: async () => response(true, {
        id: 42,
        full_name: "owner/private-project",
        private: true,
        visibility: "private"
      })
    }),
    /SOURCE_REPOSITORY_NOT_PUBLIC/
  );
});

test("rejects unavailable repository or commit lookups", async () => {
  await assert.rejects(
    verifyPublicSource({
      repository: "owner/repo",
      commitSha: "0123456789abcdef0123456789abcdef01234567",
      fetchImpl: async () => response(false, {})
    }),
    /PUBLIC_SOURCE_LOOKUP_FAILED/
  );
});

