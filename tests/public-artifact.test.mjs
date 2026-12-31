import test from "node:test";
import assert from "node:assert/strict";
import {mkdtemp,readFile,rm} from "node:fs/promises";
import {join} from "node:path";
import {tmpdir} from "node:os";
import {writePublicArtifact} from "../src/public-artifact.mjs";
import {validateArtifactManifest,verifyArtifactPayload} from "../src/artifact-manifest.mjs";

const result={
 protocol:"LABRUN-JOB/1",
 requestId:"labrun-test-run-123",
 repository:"znth8/labrun",
 repositoryId:1515991158,
 commit:"0123456789abcdef0123456789abcdef01234567",
 task:"test",
 state:"SUCCEEDED",
 durationMs:125
};

test("writes a public result artifact and a verifiable SHA-256 manifest",async()=>{
 const dir=await mkdtemp(join(tmpdir(),"labrun-public-artifact-"));
 try{
  const artifact=await writePublicArtifact({result,outputDir:dir,workflowRunId:12345,workflowRunAttempt:1});
  const manifest=JSON.parse(await readFile(artifact.manifestPath,"utf8"));
  const payload=await readFile(artifact.payloadPath);
  assert.equal(validateArtifactManifest(manifest),manifest);
  assert.deepEqual(verifyArtifactPayload(manifest,payload),{valid:true,sha256:manifest.payload.sha256,sizeBytes:payload.byteLength});
  const decoded=JSON.parse(payload.toString("utf8"));
  assert.equal(decoded.repository,"znth8/labrun");
  assert.equal(decoded.classification,"public");
  assert.equal(decoded.sourceCommit,result.commit);
  assert.equal(artifact.sha256,manifest.payload.sha256);
 }finally{await rm(dir,{recursive:true,force:true});}
});

test("refuses a foreign repo before creating any artifact",async()=>{
 const dir=await mkdtemp(join(tmpdir(),"labrun-public-artifact-deny-"));
 try{
  await assert.rejects(()=>writePublicArtifact({result:{...result,repository:"znth8/Runner"},outputDir:dir,workflowRunId:12345}),/PUBLIC_ARTIFACT_RESULT_INVALID/);
  const files=await import("node:fs/promises").then(m=>m.readdir(dir));
  assert.deepEqual(files,[]);
 }finally{await rm(dir,{recursive:true,force:true});}
});

test("refuses invalid run provenance",async()=>{
 const dir=await mkdtemp(join(tmpdir(),"labrun-public-artifact-provenance-"));
 try{
  await assert.rejects(()=>writePublicArtifact({result,outputDir:dir,workflowRunId:0}),/PUBLIC_ARTIFACT_OUTPUT_CONFIG_INVALID/);
 }finally{await rm(dir,{recursive:true,force:true});}
});
