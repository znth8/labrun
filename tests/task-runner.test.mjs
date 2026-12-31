import test from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildDockerArgs, resolveTaskSpec } from "../src/task-runner.mjs";

function fixture(run) {
  const root=mkdtempSync(join(tmpdir(),"labrun-task-test-"));
  try{return run(root);}finally{rmSync(root,{recursive:true,force:true});}
}

test("selects only declared Node build and test scripts",()=>{
  fixture(root=>{
    writeFileSync(join(root,"package.json"),JSON.stringify({scripts:{build:"node build.js",test:"node --test"}}));
    assert.deepEqual(resolveTaskSpec(root,"build").args,["run","build"]);
    assert.deepEqual(resolveTaskSpec(root,"test").args,["run","test"]);
  });
});

test("rejects missing scripts and unsupported runtimes",()=>{
  fixture(root=>{
    writeFileSync(join(root,"package.json"),JSON.stringify({scripts:{build:"node build.js"}}));
    assert.throws(()=>resolveTaskSpec(root,"test"),/TASK_SCRIPT_MISSING/);
  });
  fixture(root=>{
    writeFileSync(join(root,"pyproject.toml"),"[project]");
    assert.throws(()=>resolveTaskSpec(root,"test"),/RUNTIME_NOT_SUPPORTED/);
  });
});

test("rejects deploy or arbitrary task types",()=>{
  fixture(root=>{
    assert.throws(()=>resolveTaskSpec(root,"deploy"),/TASK_NOT_ALLOWLISTED/);
    assert.throws(()=>resolveTaskSpec(root,"build"),/RUNTIME_NOT_SUPPORTED/);
  });
});

test("builds a hardened network-disabled digest-pinned container command",()=>{
  fixture(root=>{
    writeFileSync(join(root,"package.json"),JSON.stringify({scripts:{test:"node --test"}}));
    const spec=resolveTaskSpec(root,"test");
    const args=buildDockerArgs({sourceDir:"/tmp/source",outputDir:"/tmp/output",spec,uid:1000,gid:1000});
    for(const flag of ["--network=none","--read-only","--cap-drop=ALL","--security-opt=no-new-privileges",
      "--memory=3g","--memory-swap=3g","--cpus=2","--pids-limit=128"]) assert.ok(args.includes(flag),flag);
    assert.ok(args.some(x=>x.startsWith("node:22-bookworm-slim@sha256:")));
    assert.ok(args.includes("/tmp/source:/workspace:ro"));
    assert.ok(args.includes("/tmp/output:/output:rw"));
    assert.ok(args.includes("/tmp:rw,noexec,nosuid,nodev,size=512m"));
    assert.equal(args.some(x=>x.includes("docker.sock")),false);
    assert.equal(args.includes("npm"),true);
  });
});

test("rejects relative or overlapping sandbox mount paths and invalid user IDs",()=>{
  fixture(root=>{
    writeFileSync(join(root,"package.json"),JSON.stringify({scripts:{test:"node --test"}}));
    const spec=resolveTaskSpec(root,"test");
    assert.throws(()=>buildDockerArgs({sourceDir:"relative",outputDir:"/tmp/out",spec,uid:1000,gid:1000}),/SANDBOX_ARGUMENTS_INVALID/);
    assert.throws(()=>buildDockerArgs({sourceDir:"/tmp/same",outputDir:"/tmp/same",spec,uid:1000,gid:1000}),/SANDBOX_ARGUMENTS_INVALID/);
    assert.throws(()=>buildDockerArgs({sourceDir:"/tmp/src",outputDir:"/tmp/out",spec,uid:0,gid:1000}),/SANDBOX_ARGUMENTS_INVALID/);
  });
});
