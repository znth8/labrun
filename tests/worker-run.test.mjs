import test from "node:test";
import assert from "node:assert/strict";
import { runPublicJob } from "../src/worker-run.mjs";

test("denies private and unrelated repositories before making network calls", async () => {
  let calls = 0;
  const fetchImpl = async () => {
    calls += 1;
    throw new Error("SHOULD_NOT_BE_CALLED");
  };

  await assert.rejects(
    runPublicJob({
      requestId: "labrun-private-denial",
      sourceRepository: "private-owner/private-project",
      sourceCommit: "0123456789abcdef0123456789abcdef01234567",
      dataClass: "public",
      task: "build"
    }, { fetchImpl }),
    /PUBLIC_SOURCE_NOT_ALLOWLISTED/
  );
  assert.equal(calls, 0);
});

test("denies unrelated source and task at the worker boundary", async () => {
  await assert.rejects(
    runPublicJob({
      requestId: "labrun-task-denial",
      sourceRepository: "other/project",
      sourceCommit: "0123456789abcdef0123456789abcdef01234567",
      dataClass: "public",
      task: "deploy"
    }),
    /PUBLIC_SOURCE_NOT_ALLOWLISTED/
  );
});
