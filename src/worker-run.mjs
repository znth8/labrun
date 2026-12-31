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

function childEnvironment(home=tmpdir()) {
  return {PATH:process.env.PATH??"/usr/bin:/bin",HOME:home,GIT_TERMINAL_PROMPT:"0",
    GIT_CONFIG_NOSYSTEM:"1",GIT_CONFIG_GLOBAL:"/dev/null",LC_ALL:"C",LANG:"C"};
}
function run(command,args,options={}) {
  try {
    execFileSync(command,args,{cwd:options.cwd,env:childEnvironment(options.home),stdio:"ignore",
      timeout:options.timeoutMs??120_000,maxBuffer:1024*1024,windowsHide:true});
  } catch { throw new Error(options.failureCode??"PUBLIC_JOB_COMMAND_FAILED"); }
}

export async function runPublicJob(input,{fetchImpl=globalThis.fetch}={}) {
  if (!input || typeof input!=="object" || Array.isArray(input)) throw new Error("JOB_INPUT_INVALID");
  const repository=input.sourceRepository;
  if (typeof repository!=="string" || repository.toLowerCase()!=="znth8/labrun") {
    throw new Error("PUBLIC_SOURCE_NOT_ALLOWLISTED");
  }
  const verifiedSource=await verifyPublicSource({repository,commitSha:input.sourceCommit,fetchImpl});
  if (!isApprovedPublicSource(verifiedSource.fullName,verifiedSource.repositoryId)) {
    throw new Error("PUBLIC_SOURCE_NOT_ALLOWLISTED");
  }
  const job=normalizeJob(input,verifiedSource);
  const costDecision=evaluateComputePolicy({runner:"github-hosted-public",workflowRepositoryVisibility:"public",
    relatedProjectUse:true,estimatedCostMinor:0,paidFallback:false});
  if (!costDecision.allowed) throw new Error(costDecision.reason);

  const root=mkdtempSync(join(tmpdir(),"labrun-job-"));
  const sourceDir=join(root,"source"),outputDir=join(root,"output");
  mkdirSync(sourceDir,{mode:0o700}); mkdirSync(outputDir,{mode:0o700});
  const started=Date.now();
  try {
    run("git",["init","--quiet",sourceDir],{cwd:root,failureCode:"PUBLIC_SOURCE_INIT_FAILED"});
    run("git",["remote","add","origin","https://github.com/"+verifiedSource.fullName+".git"],
      {cwd:sourceDir,failureCode:"PUBLIC_SOURCE_REMOTE_FAILED"});
    run("git",["fetch","--quiet","--depth=1","--no-tags","origin",job.sourceCommit],
      {cwd:sourceDir,timeoutMs:180_000,failureCode:"PUBLIC_SOURCE_FETCH_FAILED"});
    run("git",["checkout","--quiet","--detach","FETCH_HEAD"],
      {cwd:sourceDir,failureCode:"PUBLIC_SOURCE_CHECKOUT_FAILED"});

    const spec=resolveTaskSpec(sourceDir,job.task);
    try {
      execFileSync("docker",["image","inspect",spec.image],{env:childEnvironment(),stdio:"ignore",timeout:30_000,windowsHide:true});
    } catch {
      run("docker",["pull",spec.image],{cwd:root,timeoutMs:240_000,failureCode:"SANDBOX_IMAGE_PULL_FAILED"});
    }
    const uid=typeof process.getuid==="function"?process.getuid():1000;
    const gid=typeof process.getgid==="function"?process.getgid():1000;
    run("docker",buildDockerArgs({sourceDir,outputDir,spec,uid,gid}),
      {cwd:root,timeoutMs:spec.timeoutSeconds*1000,failureCode:"PUBLIC_JOB_EXECUTION_FAILED"});

    return Object.freeze({protocol:job.protocol,requestId:job.requestId,repository:verifiedSource.fullName,
      repositoryId:verifiedSource.repositoryId,commit:job.sourceCommit,task:job.task,state:"SUCCEEDED",
      runner:"github-hosted-public",sandbox:"docker-network-none-readonly-source-no-capabilities",
      durationMs:Date.now()-started});
  } finally {
    rmSync(root,{recursive:true,force:true,maxRetries:3});
  }
}

export function assertPublicWorkflowContext(env=process.env) {
  if (env.GITHUB_ACTIONS !== "true" ||
      env.GITHUB_REPOSITORY !== "znth8/labrun" ||
      env.RUNNER_OS !== "Linux" ||
      !["push", "pull_request"].includes(env.GITHUB_EVENT_NAME)) {
    throw new Error("GITHUB_PUBLIC_WORKFLOW_CONTEXT_REQUIRED");
  }
  return true;
}

async function main() {
  assertPublicWorkflowContext();
  const result=await runPublicJob({requestId:process.env.INPUT_REQUEST_ID??"labrun-manual-"+Date.now(),
    sourceRepository:process.env.INPUT_SOURCE_REPOSITORY,sourceCommit:process.env.INPUT_SOURCE_COMMIT,
    dataClass:"public",task:process.env.INPUT_TASK,timeoutSeconds:900,costPolicy:"zero",networkAccess:"none"});
  const artifact=await writePublicArtifact({result,outputDir:process.env.LABRUN_OUTPUT_DIR??join(process.cwd(),"labrun-artifacts"),
    workflowRunId:Number(process.env.GITHUB_RUN_ID??"1"),workflowRunAttempt:Number(process.env.GITHUB_RUN_ATTEMPT??"1")});
  const summary=["# LABRUN job result","","- State: "+result.state,"- Repository: "+result.repository,
    "- Commit: "+result.commit,"- Task: "+result.task,"- Runner: "+result.runner,"- Sandbox: "+result.sandbox,
    "- Duration: "+result.durationMs+" ms","- Artifact: "+artifact.artifactId,"- SHA-256: "+artifact.sha256,""].join("\n");
  process.stdout.write(summary);
  const summaryPath=process.env.GITHUB_STEP_SUMMARY;
  if(summaryPath) {
    const {appendFileSync}=await import("node:fs");
    appendFileSync(summaryPath,summary,{encoding:"utf8"});
  }
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  main().catch(error=>{process.stderr.write(String(error?.message??"LABRUN_JOB_FAILED")+"\n");process.exitCode=1;});
}
