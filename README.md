# LABRUN

LABRUN is a dedicated public GitHub-hosted execution worker for approved LAB-related build and test workloads.

## Priority

1. Finish the minimal public worker in this repository.
2. Prove it can execute an allowlisted public build/test job on GitHub-hosted compute.
3. Add the authenticated COVEN allow/deny integration before any private-repository job can be accepted.
4. Only then publish a separate LAB project layer containing reviewed public/synthetic material.

## Current public execution path

- The workflow is manual for public job execution and automatically validates LABRUN pull requests.
- GitHub-hosted ubuntu-latest performs the worker job.
- The current source allowlist contains only this public LABRUN repository as a self-acceptance target. The public LAB project may be added only after its source has been reviewed and separately published.
- The source repository and exact immutable commit SHA are checked against GitHub's public API before checkout.
- Only build and test tasks are accepted.
- Source checkout is ephemeral. Task code runs in a resource-bounded Docker container with network disabled, source mounted read-only, no task credentials, no Docker socket, and a bounded timeout. The host wrapper may use the job's short-lived read-only `GITHUB_TOKEN` only for the two public metadata lookups; it removes that value before child processes and does not pass it to the container.
- The worker returns a minimal public result summary. It does not publish source files or raw task output.

## COVEN and private jobs

COVEN is intended to decide whether a private job is allowed. LABRUN itself must deny private jobs by default and must never trust a caller-supplied allow flag.

The approved authenticated COVEN grant interface is not connected yet. Therefore no private repository can currently submit a runnable job. Do not add private source, credentials, repository identifiers, logs, or outputs to public workflow inputs, artifacts, cache keys, commits, or issues.

## Internal operating boundary

- [Internal Paired Environment Boundary](docs/INTERNAL_PAIRING_BOUNDARY.md) — LABRUN compute ownership, one-way sanitized artifact promotion, and deferred external workload hold.

## Artifact manifest

- `src/artifact-manifest.mjs` defines the deterministic v1 contract for public/synthetic outputs.
- The manifest binds the public LABRUN source commit, successful build/test task, payload filename/type/size/SHA-256 and workflow provenance.
- Manifest validation and byte verification do not upload, publish or transfer artifacts. No private destination credential or cross-repository connection is present.

## Data boundary

- This repository contains only generic code and public documentation.
- No files, source, datasets, experiments, run outputs, credentials, or history are copied from private repositories.
- Future private execution, if separately approved, requires transient isolated processing and private-only result return. It must never publish private source or outputs.

## Source lineage

Generic job-envelope, idempotency, and zero-cost guard concepts are adapted from the separate public Runner repository. The full Runner daemon and Docker/self-hosted host package are not duplicated.

## Status

- Public worker and artifact-manifest source: implemented and exact-head validated on `9d9792cad04d8eb0f437ce4c96750213b5069cff`.
- Exact-head Actions run [#52448634288](https://github.com/znth8/labrun/actions/runs/52448634288): BUILD_100 passed, 31/31 unit tests passed, and public worker end-to-end self-check passed.
- Artifact manifest v1 builder, public/synthetic classification and SHA-256/byte-length verification: tested against the shared synthetic fixture.
- GitHub public metadata verification uses the ephemeral job token with `contents: read`, avoiding unauthenticated API throttling; token is not forwarded to git/Docker task processes or untrusted source.
- Private-repository intake: disabled.
- COVEN authorization: not connected; deny by default.
- Cross-repository artifact promotion/intake: not implemented; KIT manual synthetic verifier is a separate draft workflow and has not been dispatched.
- LAB public layer: not started.
