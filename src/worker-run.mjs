import { execFileSync } from "node:child_process";
import { mkdtempSync, mkdirSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { normalizeJob } from "./job-contract.mjs";
import { verifyPublicSource } from "./source-verification.mjs";
import { evaluateComputePolicy } from "./cost-policy.mjs";
import { isApprovedPublicSource } from "./project-policy.mjs";
import { buildDockerArgs, resolveTaskSpec } from "./task-runner.mjs";
import { writePublicArtifact } from "./public-artifact.mjs";

function run(command, args, options = {}) {
  try {
    execFileSync(command, args, {
      cwd: options.cwd,
      env: {
        PATH: process.env.PATH ?? "/usr/bin:/bin",
        HOME: options.home ?? tmpdir(),
        GIT_TERMINAL_PROMPT: "0",
        GIT_CONFIG_NOSYSTEM: "1",
        GIT_CONFIG_GLOBAL: "/dev/null",
        LC_ALL: "C",
        LANG: "C"
      },
      stdio: "ignore",
      timeout: options.timeoutMs ?? 120000,
      maxBuffer: 1024 * 1024,
      windowsHide: true
    });
  } catch {
    throw new Error(options.failureCode ?? "PUBLIC_JOB_COMMAND_FAILED");
  }
}

export async function runPublicJob(input, { fetchImpl = globalThis.fetch, apiToken } = {}) {
  if (!input || typeof input !== "object") throw new Error("JOB_INPUT_INVALID");

  const repository = input.sourceRepository;
  if (typeof repository !== "string") throw new Error("JOB_SOURCE_REPOSITORY_INVALID");

  const normalizedName = repository.toLowerCase();
  const expectedId = normalizedName === "znth8/labrun" ? 1515991158 : null;
  if (expectedId === null) throw new Error("PUBLIC_SOURCE_NOT_ALLOWLISTED");

  const verifiedSource = await verifyPublicSource({
    repository,
    commitSha: input.sourceCommit,
    apiToken,
    fetchImpl
  });

  if (!isApprovedPublicSource(verifiedSource.fullName, verifiedSource.repositoryId)) {
    throw new Error("PUBLIC_SOURCE_NOT_ALLOWLISTED");
  }

  const job = normalizeJob(input, verifiedSource);
  const costDecision = evaluateComputePolicy({
    runner: "github-hosted-public",
    workflowRepositoryVisibility: "public",
    relatedProjectUse: true,
    estimatedCostMinor: 0,
    paidFallback: false
  });
  if (!costDecision.allowed) throw new Error(costDecision.reason);

  const root = mkdtempSync(join(tmpdir(), "labrun-job-"));
  const sourceDir = join(root, "source");
  const outputDir = join(root, "output");
  mkdirSync(sourceDir);
  mkdirSync(outputDir);

  const started = Date.now();
  try {
    run("git", ["init", "--quiet", sourceDir], {
      cwd: root,
      failureCode: "PUBLIC_SOURCE_INIT_FAILED"
    });
    run("git", ["remote", "add", "origin", "https://github.com/" + verifiedSource.fullName + ".git"], {
      cwd: sourceDir,
      failureCode: "PUBLIC_SOURCE_REMOTE_FAILED"
    });
    run("git", ["fetch", "--quiet", "--depth=1", "--no-tags", "origin", job.sourceCommit], {
      cwd: sourceDir,
      timeoutMs: 180000,
      failureCode: "PUBLIC_SOURCE_FETCH_FAILED"
    });
    run("git", ["checkout", "--quiet", "--detach", "FETCH_HEAD"], {
      cwd: sourceDir,
      failureCode: "PUBLIC_SOURCE_CHECKOUT_FAILED"
    });

    const spec = resolveTaskSpec(sourceDir, job.task);

    // Docker image retrieval happens before untrusted source code is executed.
    // The build/test process itself runs with network disabled, no secrets,
    // no Docker socket, read-only source, bounded CPU/RAM/PIDs, and a timeout.
    try {
      execFileSync("docker", ["image", "inspect", spec.image], {
        stdio: "ignore",
        timeout: 30000
      });
    } catch {
      run("docker", ["pull", spec.image], {
        cwd: root,
        timeoutMs: 240000,
        failureCode: "SANDBOX_IMAGE_PULL_FAILED"
      });
    }

    const uid = typeof process.getuid === "function" ? process.getuid() : 1000;
    const gid = typeof process.getgid === "function" ? process.getgid() : 1000;
    const dockerArgs = buildDockerArgs({ sourceDir, outputDir, spec, uid, gid });

    run("docker", dockerArgs, {
      cwd: root,
      timeoutMs: spec.timeoutSeconds * 1000,
      failureCode: "PUBLIC_JOB_EXECUTION_FAILED"
    });

    return Object.freeze({
      protocol: job.protocol,
      requestId: job.requestId,
      repository: verifiedSource.fullName,
      repositoryId: verifiedSource.repositoryId,
      commit: job.sourceCommit,
      task: job.task,
      state: "SUCCEEDED",
      runner: "github-hosted-public",
      sandbox: "docker-network-none-readonly-source",
      durationMs: Date.now() - started
    });
  } finally {
    rmSync(root, { recursive: true, force: true, maxRetries: 3 });
  }
}

async function main() {
  const apiToken = process.env.LABRUN_GITHUB_READ_TOKEN;
  // Keep the short-lived metadata token out of all child-process environments.
  delete process.env.LABRUN_GITHUB_READ_TOKEN;

  const result = await runPublicJob({
    requestId: process.env.INPUT_REQUEST_ID ?? "labrun-manual-" + Date.now(),
    sourceRepository: process.env.INPUT_SOURCE_REPOSITORY,
    sourceCommit: process.env.INPUT_SOURCE_COMMIT,
    dataClass: "public",
    task: process.env.INPUT_TASK,
    timeoutSeconds: 900,
    costPolicy: "zero",
    networkAccess: "none"
  }, { apiToken });

  const artifact = await writePublicArtifact({
    result,
    outputDir: process.env.LABRUN_OUTPUT_DIR ?? join(process.cwd(), "labrun-artifacts"),
    workflowRunId: Number(process.env.GITHUB_RUN_ID ?? "1"),
    workflowRunAttempt: Number(process.env.GITHUB_RUN_ATTEMPT ?? "1")
  });

  const summary = [
    "# LABRUN job result",
    "",
    "- State: " + result.state,
    "- Repository: " + result.repository,
    "- Commit: " + result.commit,
    "- Task: " + result.task,
    "- Runner: " + result.runner,
    "- Sandbox: " + result.sandbox,
    "- Duration: " + result.durationMs + " ms",
    "- Artifact: " + artifact.artifactId,
    "- SHA-256: " + artifact.sha256,
    ""
  ].join("\n");

  process.stdout.write(summary);
  const summaryPath = process.env.GITHUB_STEP_SUMMARY;
  if (summaryPath) {
    const { appendFileSync } = await import("node:fs");
    appendFileSync(summaryPath, summary, { encoding: "utf8" });
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((error) => {
    process.stderr.write(String(error?.message ?? "LABRUN_JOB_FAILED") + "\n");
    process.exitCode = 1;
  });
}
