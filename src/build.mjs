import { execFileSync } from "node:child_process";

const files = [
  "src/job-contract.mjs",
  "src/source-verification.mjs",
  "src/project-policy.mjs",
  "src/cost-policy.mjs",
  "src/task-runner.mjs",
  "src/worker-run.mjs",
  "src/artifact-manifest.mjs",
  "src/public-artifact.mjs",
  "src/public-artifact.mjs",
  "src/coven-gate.mjs",
  "src/build-gate.mjs",
  "tests/job-contract.test.mjs",
  "tests/source-verification.test.mjs",
  "tests/project-policy.test.mjs",
  "tests/task-runner.test.mjs",
  "tests/worker-run.test.mjs",
  "tests/artifact-manifest.test.mjs",
  "tests/public-artifact.test.mjs",
  "tests/public-artifact.test.mjs",
  "tests/coven-gate.test.mjs",
  "tests/cost-policy.test.mjs"
];

for (const file of files) {
  execFileSync(process.execPath, ["--check", file], { stdio: "inherit" });
}

console.log(JSON.stringify({
  state: "BUILD_CHECK_PASSED",
  checkedFiles: files.length,
  dependencies: "none"
}, null, 2));
