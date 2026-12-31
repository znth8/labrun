import { existsSync, readFileSync } from "node:fs";
import { isAbsolute, join, resolve } from "node:path";

const NODE_IMAGE = "node:22-bookworm-slim@sha256:c88745c2d38bc82ba20d2bdfdb18423b1d2b8968dbcfc6dbae140044ed14b31e";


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

  throw new Error("PUBLIC_SOURCE_RUNTIME_NOT_SUPPORTED");
}

export function buildDockerArgs({ sourceDir, outputDir, spec, uid, gid }) {
  if (!isAbsolute(sourceDir ?? "") || !isAbsolute(outputDir ?? "") || resolve(sourceDir) === resolve(outputDir) || !spec || !Number.isSafeInteger(uid) || uid < 1 || !Number.isSafeInteger(gid) || gid < 1) {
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
    "--memory-swap=3g",
    "--ulimit", "nofile=1024:1024",
    "--cpus=2",
    "--user", uid + ":" + gid,
    "--workdir", "/workspace",
    "--volume", sourceDir + ":/workspace:ro",
    "--volume", outputDir + ":/output:rw",
    "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=512m",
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
