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

This contract implementation creates and validates metadata only. It does not upload, transfer, publish or persist an artifact. Private source, private outputs, secrets and private destination credentials remain prohibited in this public repository.
