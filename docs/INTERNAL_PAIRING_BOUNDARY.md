# Internal Paired Environment Boundary

**Owner direction:** 2026-12-29  
**Operating mode:** INTERNAL_PAIR_ONLY / EXTERNAL_DEFERRED

## 1. Operating scope

LABRUN is in one isolated internal pairing with exactly one Owner-controlled private reusable-component registry.

This is a logical governance and artifact-promotion boundary, not a shared VM, runner, filesystem, workspace, credential, service account or unrestricted network.

- LABRUN owns its task definitions, workflows, and execution compute.
- The private counterpart owns its source code, local builds, registry, admission and private intake.
- Each repository validates its own source on compute allocated to its own workflows.
- The standalone Runner repository is not the compute provider for LABRUN.
- No other repository or external consumer is an active workload in this phase.

The private counterpart's repository name, URL, IDs, refs and internal details are intentionally omitted from this public repository.

## 2. Public LABRUN boundary

This repository and its workflows may contain only:
- generic worker code and public documentation;
- reviewed public source and synthetic fixtures;
- public task metadata, logs and summaries;
- sanitized public/synthetic build outputs and manifests.

They must never contain:
- private source, package contents or project notes;
- private repository names, URLs, IDs, refs or diffs;
- credentials, tokens, private keys, cookies or authorization headers;
- private task payloads, logs, artifacts, cache keys or outputs.

LABRUN currently accepts only the declared public `build` and `test` tasks and the exact public self-acceptance source allowlist. Do not broaden that allowlist or accept arbitrary shell commands.

## 3. Artifact promotion (not active)

A future one-way promotion may allow LABRUN to produce a public/synthetic artifact and manifest containing:
- immutable source commit and task identity;
- artifact ID, version, SHA-256 digest and byte size;
- build/test evidence and provenance;
- public/synthetic data classification and license/source status.

The private destination must initiate ingestion from its own workflow and independently verify the manifest and digest. LABRUN must not receive private-destination or Drive write credentials.

No private artifact or source may ever flow from the private destination into LABRUN. This repository must not be used as a staging point for private binaries or package contents.

The exact transfer mechanism is NOT IMPLEMENTED. It requires independent security review, negative tests and an isolated end-to-end acceptance run.

## 4. External requests — automatic deferral, no execution

Repositories outside this pair remain FROZEN.

When a future private intake control is available, requests from any other repository should be classified automatically as `DEFERRED_EXTERNAL` and recorded as metadata-only entries in a private queue. Public LABRUN must not receive the external repository identity or private task details merely to record that request.

During the hold, external requests must not trigger:
- checkout, clone or source download;
- workflow dispatch, runner allocation or build/test;
- artifact transfer, package publication or adoption;
- credential issuance, permission grants or callbacks.

This automatic private intake is a future capability and is NOT ACTIVE. No public issue/form/webhook intake is enabled for external workloads.

## 5. Authorization and release gates

The authorization control plane remains fail-closed. Any future grant must bind an exact consumer repository, artifact ID/version/digest, operation and expiry, with revocation and audit.

Before the internal pair is considered functional:
1. LABRUN BUILD_100, unit tests and public worker self-check must pass on the exact proposed commit.
2. Its public/synthetic data boundary and sandbox properties must remain verified.
3. The task/artifact manifest must be deterministic and versioned.
4. The private destination must verify and admit a sanitized synthetic artifact in its own workflow.
5. A pinned consumer-adoption test must pass without exposing private source.
6. Independent security review and Owner acceptance must record the exact commits and evidence.

External work remains frozen even after CI passes. A separate Owner decision is required to open any external phase.

## 6. Current status

- Public worker foundation: implemented on the draft PR branch.
- Latest tested candidate commit: `f18c3bad3f6403d1ae0fec7534db3af1afb3393f`.
- Exact-head Actions run [#52490353016](https://github.com/znth8/labrun/actions/runs/52490353016): BUILD_100, unit tests, and the LABRUN-owned public worker self-check all passed. The self-check uploaded a two-file sanitized result artifact to the same LABRUN Actions run with 7-day retention.
- The public workflow now runs only on LABRUN push/pull-request events. Direct workflow_dispatch and external job intake are disabled.
- Artifact manifest v1 builder, strict validation, payload byte-size and SHA-256 digest verification are implemented and tested against a shared synthetic fixture with KIT.
- COVEN authorization: fail-closed; not connected to LABRUN.
- Artifact promotion to private destination: not implemented.
- Automatic private external queue: not implemented.
- Drive archive: not configured.
- External workloads and private-source execution: disabled.

**Status:** Public-side isolation policy documented. No cross-repository access, private data transfer, external intake automation or production integration is active.


## Artifact manifest v1 contract

The LABRUN side now defines a deterministic v1 manifest builder/validator and SHA-256 payload verifier. A real same-run result artifact from commit `f18c3bad3f6403d1ae0fec7534db3af1afb3393f` was generated and attached to LABRUN Actions run `52490353016`. KIT has a matching synthetic acceptance verifier pinned to this exact public commit, but that KIT verifier has not yet been run. No transfer to KIT, Drive access or private intake has occurred. The KIT-owned pull/verification workflow and cross-repository transfer remain NOT IMPLEMENTED pending SECURE review and Owner approval.


## Public metadata verification token boundary

The worker's host-side source metadata lookup may use the workflow's short-lived built-in `GITHUB_TOKEN` with the already-declared `contents: read` permission. It is used only for the public LABRUN repository and exact commit metadata endpoints. The wrapper removes `LABRUN_GITHUB_READ_TOKEN` from its process environment immediately after reading it; child git commands receive a fixed environment allowlist, and Docker task containers receive no token, secrets or credentials. No PAT, stored secret, cross-repository credential or private-repository permission is added.
