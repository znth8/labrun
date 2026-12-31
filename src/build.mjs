import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";

const files = [
  "src/job-contract.mjs", "src/source-verification.mjs", "src/project-policy.mjs",
  "src/cost-policy.mjs", "src/task-runner.mjs", "src/worker-run.mjs",
  "src/artifact-manifest.mjs", "src/public-artifact.mjs", "src/build-gate.mjs",
  "tests/job-contract.test.mjs", "tests/source-verification.test.mjs",
  "tests/project-policy.test.mjs", "tests/task-runner.test.mjs",
  "tests/worker-run.test.mjs", "tests/artifact-manifest.test.mjs",
  "tests/public-artifact.test.mjs", "tests/cost-policy.test.mjs"
];

const duplicates = files.filter((file, index) => files.indexOf(file) !== index);
if (duplicates.length) throw new Error("BUILD_FILE_LIST_DUPLICATE");
const missing = files.filter((file) => !existsSync(new URL("../" + file, import.meta.url)));
if (missing.length) throw new Error("BUILD_FILES_MISSING: " + missing.join(","));

for (const file of files) {
  execFileSync(process.execPath, ["--check", file], { stdio: "inherit", timeout: 15_000 });
}
console.log(JSON.stringify({state:"BUILD_CHECK_PASSED",checkedFiles:files.length,duplicatePaths:0,missingPaths:0,dependencies:"none"},null,2));
