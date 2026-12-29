# LABRUN Data Boundary

## Allowed in this public repository

- Generic worker source code.
- Public documentation and source provenance.
- Public datasets and synthetic fixtures that have been reviewed for publication.
- Build/test metadata that contains no private project details.

## Never publish here

- Any file copied wholesale from a private repository.
- Private LAB or COVEN source, project notes, research outputs, data, history, branches, or issue/PR contents.
- Credentials, vault files, tokens, private keys, passwords, cookies, or authorization headers.
- Private repository names, refs, diffs, logs, or outputs in workflow inputs or public artifacts unless separately approved for disclosure.

## Future private job handling

The public LABRUN repository must never commit private consumer content. A future approved build may need to make private source bytes available temporarily to an isolated ephemeral job workspace; this is unavoidable when actually compiling or testing private source. That temporary processing is not publication, but it is still a security-sensitive data transfer and remains disabled until COVEN authorization and the execution controls in COVEN_AUTHORIZATION_CONTRACT.md are complete.

If the requirement is that no private bytes may enter the execution machine at all, the worker may only process public/synthetic inputs and cannot build the private repository itself.

When in doubt, deny the job. Never attempt to redact after publishing.
