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

The current worker accepts only the public LABRUN repository itself and verifies its public visibility, immutable repository identity and exact commit through GitHub's public API. It checks out that source into a temporary workspace and removes the workspace after execution.

Build/test code runs in a resource-bounded Docker container with network disabled, read-only source, no credentials, no host Docker socket, and bounded runtime. A minimal public result payload and manifest are generated only after success, then uploaded to the same LABRUN Actions run with 7-day retention.

## Future private execution

No private repository is currently eligible. A future separately authorized private workflow may need transient private source bytes inside an isolated ephemeral worker. Those bytes must never enter this public repository, public Actions logs, caches, public artifacts, releases, issues, or commits. Results must be returned only to the authorized private repository.

When in doubt, deny the job. Never attempt to redact after publishing.


## Artifact manifest v1

Any future output eligible for promotion must be public or synthetic and carry a strict manifest binding the exact public LABRUN repository identity, immutable source commit, successful build/test task, safe basename, allowlisted media type, bounded byte size, SHA-256 and workflow provenance. The payload digest must be verified by the private destination before intake.

A successful LABRUN public build/test run now writes a minimal public result payload and v1 manifest to the current workflow's temporary workspace. The payload is checked against the manifest's byte size and SHA-256, then uploaded only as a short-retention artifact of the same LABRUN Actions run. This is not a repository release, cross-repository transfer, KIT intake, Drive archive or private artifact publication. Private source, private outputs, secrets and private destination credentials remain prohibited in this public repository.


## Latest artifact-manifest validation

- Public LABRUN code/contract head: `9d9792cad04d8eb0f437ce4c96750213b5069cff`.
- Exact-head Actions run [#52448634288](https://github.com/znth8/labrun/actions/runs/52448634288): BUILD_100 passed, 31/31 tests passed, public worker end-to-end self-check passed.
- The v1 manifest binds the public LABRUN repository identity, immutable source commit, successful build/test task, public/synthetic classification, safe filename/type/size, SHA-256 digest and workflow provenance.
- The builder/verifier creates a minimal public result payload and validates the manifest, byte size and SHA-256. The payload and manifest are uploaded only to the same LABRUN Actions run for 7 days. This does not publish a release, transfer to KIT or write to another repository.
- The same-run result artifact from exact-head run [#52490353016](https://github.com/znth8/labrun/actions/runs/52490353016) was downloaded and inspected: exactly two files, a 278-byte public JSON result and its manifest; SHA-256 `8c7e1f19bf881d70534df2904fb1bea4a6fd7c5d34c32676c88b87929d2c86ef` verified in the producer workflow. KIT's pinned synthetic acceptance remains separate; no cross-repository payload transfer or KIT archive has been performed.


## Host metadata token exception

A LABRUN Actions job may expose its short-lived built-in `GITHUB_TOKEN` with `contents: read` only to the host-side public source metadata verifier. The wrapper removes it from its process environment before spawning task-related child processes. Its fixed child-process environment and Docker container do not receive this token. No application/provider secret or private-repository credential is available to task code.
