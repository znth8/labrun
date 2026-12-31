import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildDockerArgs, resolveTaskSpec } from "../src/task-runner.mjs";

function fixture(run) {
  const root = mkdtempSync(join(tmpdir(), "labrun-task-test-"));
  try { return run(root); }
  finally { rmSync(root, { recursive: true, force: true }); }
}

test("selects declared Node build and test scripts only", () => {
  fixture((root) => {
    writeFileSync(join(root, "package.json"), JSON.stringify({
      scripts: { build: "node build.js", test: "node --test" }
    }));
    assert.deepEqual(resolveTaskSpec(root, "build").args, ["run", "build"]);
    assert.deepEqual(resolveTaskSpec(root, "test").args, ["run", "test"]);
  });
});

test("supports Python standard-library build/test only", () => {
  fixture((root) => {
    writeFileSync(join(root, "pyproject.toml"), "[project]");
    const build = resolveTaskSpec(root, "build");
    assert.equal(build.command, "python3");
    assert.equal(build.args[0], "-B");
    assert.equal(build.args[1], "-c");
    assert.match(build.args[2], /ast\.parse/);

    const testSpec = resolveTaskSpec(root, "test");
    assert.deepEqual(testSpec.args.slice(0, 4), ["-B", "-m", "unittest", "discover"]);
  });
});

test("rejects missing project scripts and unsupported runtimes", () => {
  fixture((root) => {
    writeFileSync(join(root, "package.json"), JSON.stringify({ scripts: { build: "node build.js" } }));
    assert.throws(() => resolveTaskSpec(root, "test"), /TASK_SCRIPT_MISSING/);
  });
  fixture((root) => {
    assert.throws(() => resolveTaskSpec(root, "deploy"), /TASK_NOT_ALLOWLISTED/);
    assert.throws(() => resolveTaskSpec(root, "build"), /RUNTIME_NOT_SUPPORTED/);
  });
});

test("builds a network-disabled, read-only, resource-bounded Node container command", () => {
  fixture((root) => {
    writeFileSync(join(root, "package.json"), JSON.stringify({
      scripts: { test: "node --test" }
    }));
    const nodeSpec = resolveTaskSpec(root, "test");
    const args = buildDockerArgs({
      sourceDir: "/tmp/source",
      outputDir: "/tmp/output",
      spec: nodeSpec,
      uid: 1000,
      gid: 1000
    });
    assert.ok(args.includes("--network=none"));
    assert.ok(args.includes("--read-only"));
    assert.ok(args.includes("--cap-drop=ALL"));
    assert.ok(args.includes("--memory=3g"));
    assert.ok(args.includes("--cpus=2"));
    assert.ok(args.includes("PYTHONDONTWRITEBYTECODE=1"));
    assert.ok(args.includes("--entrypoint"));
    assert.ok(args.includes("npm"));
    assert.ok(args.includes("/tmp/source:/workspace:ro"));
    assert.ok(args.includes("/output:rw,nosuid,nodev,size=32m"));
    assert.ok(!args.includes("/tmp/output:/output:rw"));
    assert.ok(args.includes("node:22.24.0-bookworm-slim"));
  });
});

test("uses Python itself as the container entrypoint", () => {
  fixture((root) => {
    writeFileSync(join(root, "pyproject.toml"), "[project]");
    const spec = resolveTaskSpec(root, "build");
    const args = buildDockerArgs({
      sourceDir: "/tmp/source",
      outputDir: "/tmp/output",
      spec,
      uid: 1000,
      gid: 1000
    });
    const index = args.indexOf("--entrypoint");
    assert.equal(args[index + 1], "python3");
    assert.equal(args[index + 2], spec.image);
  });
});
