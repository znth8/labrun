# LABRUN

LABRUN is a small, public GitHub-hosted execution worker for LAB-related build and research workloads that are explicitly approved for execution.

## Priority

1. Build the minimal worker engine in this public repository.
2. Add COVEN authorization as a fail-closed gate before accepting jobs from private consumer repositories.
3. Prove one permitted consumer integration.
4. Only then extract and publish the reviewed public/synthetic portion of LAB as a separate project layer.

## Execution model

The intended compute is a GitHub-hosted runner executing a workflow owned by this public repository. A reusable workflow called by a private repository is not the intended compute path because it runs on the caller's runner.

The first implementation is limited to LABRUN's own public worker and public/synthetic fixtures. Remote private-repository jobs remain disabled until the approved COVEN grant interface, authenticated intake, repository association, and safe result-return path are implemented and reviewed.

## Data boundary

- This repository must contain only public, synthetic, or explicitly declassified material.
- Never copy private source, experiments, notes, datasets, run outputs, credentials, tokens, private keys, or repository history into LABRUN.
- Never copy vault data, policy grants, credentials, master-password material, signing private keys, or audit contents into LABRUN.
- Do not print private source, payloads, environment values, tokens, or raw build output into public Actions logs.
- Do not upload private outputs as public artifacts, caches, releases, issues, or commits.
- A future approved private job may need its source checked out transiently on an ephemeral worker. That is not the same as publishing it, but the bytes will exist in the worker workspace while the job runs. Such execution is disabled until the approved authorization design is ready.

## COVEN gate

COVEN is the authorization authority. LABRUN must deny by default and must not trust a caller-supplied allowed flag, principal, repository name, or permission claim.

The COVEN integration is not connected yet. Until the approved authenticated grant interface is available and verified, private consumer jobs remain disabled. COVEN's private implementation and secrets stay in its own repository.

Only the public integration contract may be maintained here; no internal COVEN source or vault data is copied.

## Source lineage

The public Runner repository is the source for generic job-envelope, idempotency, and zero-cost guard concepts. LABRUN will reuse only the minimum generic parts needed; it will not duplicate the full Docker/self-hosted Runner daemon.

The private LAB workspace is a future reference for a separately reviewed public/synthetic LAB layer. No LAB source or data has been copied into this repository.

## Status

- Repository visibility: public.
- Worker activation: not yet implemented.
- COVEN authorization: not connected; deny by default.
- Private-repository intake: disabled.
- LAB public layer: not started.
- Tests and remote integration: not run.
