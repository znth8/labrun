import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const NODE_IMAGE = "node:22.24.0-bookworm-slim";
const PYTHON_IMAGE = "python:3.12.16-slim-bookworm";

function readPackage(root) {
  const path = join(root, "package.json");
  if (!existsSync(path)) return null;
  let pkg;
  try {
    pkg = JSON.parse(readFileSync(path, "utf8"));
  } catch {
    throw new Error("PUBLIC_SOURCE_PACKAGE_JSON_INVALID");
  }
  if (!pkg || typeof pkg !== "object" || Array.isArray(pkg)) {
    throw new Error("PUBLIC_SOURCE_PACKAGE_JSON_INVALID");
  }
  return pkg;
}

export function resolveTaskSpec(root, task) {
  if (!["build", "test"].includes(task)) {
    throw new Error("TASK_NOT_ALLOWLISTED");
  }

  const pkg = readPackage(root);
  if (pkg) {
    const script = pkg.scripts?.[task];
    if (typeof script !== "string" || !script.trim()) {
      throw new Error("PUBLIC_SOURCE_TASK_SCRIPT_MISSING");
    }
    return Object.freeze({
      runtime: "node",
      image: NODE_IMAGE,
      command: "npm",
      args: ["run", task],
      timeoutSeconds: task === "test" ? 900 : 600
    });
  }

  if (existsSync(join(root, "pyproject.toml")) || existsSync(join(root, "setup.py"))) {
    return Object.freeze({
      runtime: "python",
      image: PYTHON_IMAGE,
      command: "python3",
      args: task === "test"
        ? ["-B", "-m", "unittest", "discover", "-s", "tests", "-p", "test*.py"]
        : [
            "-B",
            "-c",
            "import ast,pathlib; files=[p for p in pathlib.Path('.').rglob('*.py') if not any(x in {'.git','.venv','venv','node_modules'} for x in p.parts)]; [ast.parse(p.read_text(encoding='utf-8'), filename=str(p)) for p in files]"
          ],
      timeoutSeconds: task === "test" ? 900 : 600
    });
  }

  throw new Error("PUBLIC_SOURCE_RUNTIME_NOT_SUPPORTED");
}

export function buildDockerArgs({ sourceDir, outputDir, spec, uid, gid }) {
  if (!sourceDir || !outputDir || !spec || !Number.isInteger(uid) || !Number.isInteger(gid)) {
    throw new Error("SANDBOX_ARGUMENTS_INVALID");
  }
  return [
    "run", "--rm",
    "--network=none",
    "--read-only",
    "--cap-drop=ALL",
    "--security-opt=no-new-privileges",
    "--pids-limit=128",
    "--memory=3g",
    "--cpus=2",
    "--user", uid + ":" + gid,
    "--workdir", "/workspace",
    "--volume", sourceDir + ":/workspace:ro",
    "--tmpfs", "/output:rw,nosuid,nodev,size=32m",
    "--tmpfs", "/tmp:rw,nosuid,nodev,size=512m",
    "--env", "CI=true",
    "--env", "HOME=/tmp",
    "--env", "PYTHONDONTWRITEBYTECODE=1",
    "--env", "npm_config_offline=true",
    "--env", "npm_config_audit=false",
    "--env", "npm_config_fund=false",
    "--env", "npm_config_update_notifier=false",
    "--entrypoint", spec.command,
    spec.image,
    ...spec.args
  ];
}
