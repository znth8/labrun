import { readFile } from "node:fs/promises";

const status = JSON.parse(
  await readFile(new URL("../build-status.json", import.meta.url), "utf8")
);
const allowed = new Set(["DONE", "PARTIAL", "BLOCKED", "NOT TESTED"]);

if (
  status.schemaVersion !== 1 ||
  !Array.isArray(status.requirements) ||
  status.requirements.length === 0
) {
  throw new Error("BUILD_STATUS_INVALID");
}

for (const item of status.requirements) {
  if (
    typeof item.id !== "string" ||
    !allowed.has(item.status) ||
    typeof item.description !== "string"
  ) {
    throw new Error("BUILD_STATUS_ENTRY_INVALID");
  }
}

const done = status.requirements.filter((item) => item.status === "DONE").length;
const total = status.requirements.length;
const percent = Math.floor((done / total) * 100);
const gate = done === total ? "BUILD_100" : "BUILD_INCOMPLETE";

console.log(JSON.stringify({
  scope: status.scope,
  implementation: {
    done,
    total,
    percent,
    gate,
    unfinished: status.requirements.filter((item) => item.status !== "DONE")
  },
  externalGates: status.externalGates ?? [],
  testsAllowed: gate === "BUILD_100"
}, null, 2));

if (gate !== "BUILD_100") process.exitCode = 2;
