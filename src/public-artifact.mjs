import {createHash} from "node:crypto";
import {mkdir,writeFile} from "node:fs/promises";
import path from "node:path";
import {createArtifactManifest,verifyArtifactPayload} from "./artifact-manifest.mjs";

function assertResult(result){
 if(!result||typeof result!=="object"||result.protocol!=="LABRUN-JOB/1"||
   result.repository!=="znth8/labrun"||result.repositoryId!==1515991158||
   !/^[a-f0-9]{40}$/.test(result.commit||"")||
   !["build","test"].includes(result.task)||result.state!=="SUCCEEDED"||
   typeof result.requestId!=="string"||!/^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/.test(result.requestId)||
   !Number.isSafeInteger(result.durationMs)||result.durationMs<0){
  throw new Error("PUBLIC_ARTIFACT_RESULT_INVALID");
 }
}
export async function writePublicArtifact({result,outputDir,workflowRunId,workflowRunAttempt=1}={}){
 assertResult(result);
 if(typeof outputDir!=="string"||!path.isAbsolute(outputDir)||
   !Number.isSafeInteger(workflowRunId)||workflowRunId<1||
   !Number.isSafeInteger(workflowRunAttempt)||workflowRunAttempt<1||workflowRunAttempt>10){
  throw new Error("PUBLIC_ARTIFACT_OUTPUT_CONFIG_INVALID");
 }
 const payloadObject={
  schemaVersion:1,
  classification:"public",
  kind:"labrun-worker-result",
  status:"succeeded",
  repository:result.repository,
  repositoryId:result.repositoryId,
  sourceCommit:result.commit,
  task:result.task,
  durationMs:result.durationMs
 };
 const payloadBytes=Buffer.from(JSON.stringify(payloadObject,null,2)+"\n","utf8");
 const requestHash=createHash("sha256").update(result.requestId).digest("hex").slice(0,12);
 const manifest=createArtifactManifest({
  artifactId:"labrun-"+result.task+"-"+requestHash,
  artifactVersion:"0.1.0",
  dataClassification:"public",
  sourceCommitSha:result.commit,
  requestId:result.requestId,
  taskType:result.task,
  workflowRunId,
  workflowRunAttempt,
  payloadFileName:"labrun-result.json",
  payloadMediaType:"application/json",
  payloadBytes
 });
 const verification=verifyArtifactPayload(manifest,payloadBytes);
 await mkdir(outputDir,{recursive:true,mode:0o700});
 const payloadPath=path.join(outputDir,"labrun-result.json");
 const manifestPath=path.join(outputDir,"artifact-manifest.json");
 await writeFile(payloadPath,payloadBytes,{flag:"wx",mode:0o600});
 await writeFile(manifestPath,JSON.stringify(manifest,null,2)+"\n",{flag:"wx",mode:0o600});
 return Object.freeze({payloadPath,manifestPath,artifactId:manifest.artifactId,sha256:verification.sha256,sizeBytes:verification.sizeBytes});
}
