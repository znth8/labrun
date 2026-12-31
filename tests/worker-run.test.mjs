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

import { assertPublicWorkflowContext } from "../src/worker-run.mjs";

test("requires the public repository GitHub Actions push/PR context", () => {
  assert.throws(() => assertPublicWorkflowContext({}), /GITHUB_PUBLIC_WORKFLOW_CONTEXT_REQUIRED/);
  assert.throws(() => assertPublicWorkflowContext({
    GITHUB_ACTIONS:"true",GITHUB_REPOSITORY:"owner/other",RUNNER_OS:"Linux",GITHUB_EVENT_NAME:"push"
  }), /GITHUB_PUBLIC_WORKFLOW_CONTEXT_REQUIRED/);
  assert.throws(() => assertPublicWorkflowContext({
    GITHUB_ACTIONS:"true",GITHUB_REPOSITORY:"znth8/labrun",RUNNER_OS:"Linux",GITHUB_EVENT_NAME:"workflow_dispatch"
  }), /GITHUB_PUBLIC_WORKFLOW_CONTEXT_REQUIRED/);
  assert.equal(assertPublicWorkflowContext({
    GITHUB_ACTIONS:"true",GITHUB_REPOSITORY:"znth8/labrun",RUNNER_OS:"Linux",GITHUB_EVENT_NAME:"pull_request"
  }), true);
});
