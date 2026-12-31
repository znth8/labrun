# Public Worker Isolation Boundary

**Status:** LABRUN-owned repository-local self-check candidate. It does not accept tasks from external repositories or process private data.

## Scope
The worker accepts only the exact public repository identity `znth8/labrun`, an immutable commit SHA verified against GitHub public metadata, the `build` or `test` task names, and public or synthetic inputs.

No PAT, OAuth token, Drive credential, archive credential, webhook, remote-dispatch input, or third-party service credential is used.

## Execution isolation
The host verifies public repository identity and commit metadata, fetches the exact source commit into an ephemeral workspace, and resolves a fixed container runtime. Untrusted build/test code runs inside a digest-pinned official Node container with network disabled, a read-only root filesystem, read-only source, a separate output mount, all Linux capabilities dropped, privilege escalation disabled, bounded memory/CPU/PIDs/file descriptors/time, and a non-root UID/GID matching the runner. No Docker socket, host secret, workflow token, or inherited credential environment enters the container.

The source is not executed on the host. Container image retrieval occurs before untrusted code is executed.

## Artifact boundary
After the self-check succeeds, the worker creates a minimal public JSON result and a strict v1 manifest containing source commit, workflow provenance, file size, and SHA-256. The workflow uploads those two files only to the originating Actions run with seven-day retention. This is temporary CI evidence, not a downstream archive receipt, durable storage, Drive upload, cross-repository transfer, release, or permission to reuse source code.

## Fail-closed rules
- Unknown repository name or repository ID: reject before source fetch.
- Private repository or mismatched immutable commit: reject.
- Mutable branch/tag references: reject.
- Secret-like job fields or values: reject.
- Unknown task, unsupported runtime, non-zero cost policy, or network-enabled request: reject.
- Missing sandbox image, failed build/test, missing output, or digest mismatch: fail the workflow.
- Never dispatch to or accept work from another repository.

The code remains a candidate until the exact PR commit passes BUILD_100, unit tests, and the isolated worker self-check. Owner acceptance and external delivery are separate gates.
