import test from "node:test";
import assert from "node:assert/strict";
import { verifyPublicSource } from "../src/source-verification.mjs";

function response(ok, value) { return { ok, async json() { return value; } }; }

test("verifies public repo identity and immutable commit without credentials", async () => {
  const commit="0123456789abcdef0123456789abcdef01234567";
  const calls=[];
  const fetchImpl=async (url,options)=>{
    calls.push({url,options});
    if(url.endsWith("/repos/znth8/labrun")) return response(true,{id:1515991158,full_name:"znth8/labrun",private:false,visibility:"public"});
    return response(true,{sha:commit});
  };
  const result=await verifyPublicSource({repository:"znth8/labrun",commitSha:commit,fetchImpl});
  assert.equal(result.repositoryId,1515991158);
  assert.equal(result.visibility,"public");
  assert.equal(result.commitSha,commit);
  assert.equal(calls.length,2);
  assert.ok(calls.every(x=>x.url.startsWith("https://api.github.com/repos/")));
  assert.ok(calls.every(x=>!("authorization" in x.options.headers)));
  assert.ok(calls.every(x=>x.options.signal instanceof AbortSignal));
});

test("rejects private repository metadata", async () => {
  await assert.rejects(verifyPublicSource({
    repository:"owner/private-project",commitSha:"0123456789abcdef0123456789abcdef01234567",
    fetchImpl:async()=>response(true,{id:42,full_name:"owner/private-project",private:true,visibility:"private"})
  }),/SOURCE_REPOSITORY_NOT_PUBLIC/);
});

test("rejects unavailable public metadata", async () => {
  await assert.rejects(verifyPublicSource({
    repository:"owner/repo",commitSha:"0123456789abcdef0123456789abcdef01234567",
    fetchImpl:async()=>response(false,{})
  }),/PUBLIC_SOURCE_LOOKUP_FAILED/);
});

test("rejects mismatched immutable commit identity", async () => {
  await assert.rejects(verifyPublicSource({
    repository:"znth8/labrun",commitSha:"0123456789abcdef0123456789abcdef01234567",
    fetchImpl:async url=>url.endsWith("/repos/znth8/labrun")
      ?response(true,{id:1515991158,full_name:"znth8/labrun",private:false,visibility:"public"})
      :response(true,{sha:"fedcba9876543210fedcba9876543210fedcba98"})
  }),/SOURCE_COMMIT_MISMATCH/);
});

test("rejects malformed repository and commit before network access", async () => {
  let calls=0;
  const fetchImpl=async()=>{calls++;return response(true,{});};
  await assert.rejects(verifyPublicSource({repository:"bad name",commitSha:"x",fetchImpl}),/SOURCE_REPOSITORY_INVALID/);
  await assert.rejects(verifyPublicSource({repository:"owner/repo",commitSha:"main",fetchImpl}),/SOURCE_COMMIT_INVALID/);
  assert.equal(calls,0);
});


test("rejects unavailable commit metadata with a distinct error", async () => {
  let calls = 0;
  await assert.rejects(verifyPublicSource({
    repository: "znth8/labrun",
    commitSha: "0123456789abcdef0123456789abcdef01234567",
    fetchImpl: async (url) => {
      calls += 1;
      if (url.endsWith("/repos/znth8/labrun")) {
        return response(true, {id:1515991158,full_name:"znth8/labrun",private:false,visibility:"public"});
      }
      return response(false, {});
    }
  }), /PUBLIC_SOURCE_COMMIT_LOOKUP_FAILED/);
  assert.equal(calls, 2);
});
