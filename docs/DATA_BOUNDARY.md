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
