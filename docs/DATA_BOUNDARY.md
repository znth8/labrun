# LABRUN Data Boundary

## Allowed in this public repository

- Generic worker source code.
- Public documentation and source provenance.
- Public datasets and synthetic fixtures reviewed for publication.
- Build/test metadata that contains no private project details.

## Never publish here

- Files copied from private repositories.
- Private source, project notes, research outputs, datasets, run artifacts, or repository history.
- Credentials, vault files, tokens, private keys, passwords, cookies, or authorization headers.
- Private repository names, refs, diffs, logs, or outputs in public workflow inputs or artifacts.

## Public execution

The current worker accepts only an explicitly allowlisted public repository and verifies its public visibility and exact commit through GitHub's public API. It checks out that public commit into a temporary workspace and removes the workspace after execution.

Build/test code runs in a resource-bounded Docker container with network disabled, read-only source, no credentials, no host Docker socket, and bounded runtime. Only a minimal result summary is returned.

## Future private execution

No private repository is currently eligible. A future COVEN-approved workflow may need transient private source bytes inside an isolated ephemeral worker. Those bytes must never enter this public repository, public Actions logs, caches, public artifacts, releases, issues, or commits. Results must be returned only to the authorized private repository.

When in doubt, deny the job. Never attempt to redact after publishing.


## Artifact manifest v1

Any future output eligible for promotion must be public or synthetic and carry a strict manifest binding the exact public LABRUN repository identity, immutable source commit, successful build/test task, safe basename, allowlisted media type, bounded byte size, SHA-256 and workflow provenance. The payload digest must be verified by the private destination before intake.

A successful LABRUN public build/test run now writes a minimal public result payload and v1 manifest to the current workflow's temporary workspace. The payload is checked against the manifest's byte size and SHA-256, then uploaded only as a short-retention artifact of the same LABRUN Actions run. This is not a repository release, cross-repository transfer, KIT intake, Drive archive or private artifact publication. Private source, private outputs, secrets and private destination credentials remain prohibited in this public repository.


## Latest artifact-manifest validation

- Public LABRUN code/contract head: `9d9792cad04d8eb0f437ce4c96750213b5069cff`.
- Exact-head Actions run [#52448634288](https://github.com/znth8/labrun/actions/runs/52448634288): BUILD_100 passed, 31/31 tests passed, public worker end-to-end self-check passed.
- The v1 manifest binds the public LABRUN repository identity, immutable source commit, successful build/test task, public/synthetic classification, safe filename/type/size, SHA-256 digest and workflow provenance.
- The builder/verifier creates and validates metadata only. It does not publish, upload, transfer, persist or write any artifact to another repository.
- The shared fixture is synthetic. KIT's manual-only verifier has not been dispatched; no cross-repository intake has been demonstrated.


## Host metadata token exception

A LABRUN Actions job may expose its short-lived built-in `GITHUB_TOKEN` with `contents: read` only to the host-side public source metadata verifier. The wrapper removes it from its process environment before spawning task-related child processes. Its fixed child-process environment and Docker container do not receive this token. No application/provider secret or private-repository credential is available to task code.
