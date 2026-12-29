# LABRUN

LABRUN is an independent public worker project for producing LABRUN-owned artifacts from public, synthetic, or explicitly declassified inputs.

LABRUN is **not** a general-purpose compute service, private-repository worker, outsourced development service, or remote job host.

## Mission and task ownership

LABRUN may build, test, and package only work that belongs to the LABRUN project and is explicitly authorized by the Owner.

The intended governance path is Owner or delegated OPS/STEWARD intake → FACTORY → the correct repository owner. FACTORY is the primary operational reviewer and task-envelope owner. COVEN is consulted selectively for ambiguous policy interpretation, elevated risk, security/sensitive-data cases, cross-boundary access, or a scoped grant required by policy. Routine GREEN work within existing delegation does not need a fresh manual COVEN review. Any mandatory identity or grant remains fail-closed. A repository consumer is not an Owner and cannot directly assign work to LABRUN.

FACTORY/COVEN integration is not connected or runtime-verified in this repository. Until the approved contracts, authenticated authorization, and negative tests exist, LABRUN must not accept remote jobs or private-repository source checkouts.

## Prohibited use

LABRUN MUST NOT:
- Accept another repository's request to continue, repair, debug, develop, build, or test that repository's project.
- Check out private repository source or process private datasets on LABRUN's GitHub-hosted runners.
- Act as a free or shared compute service for other repositories.
- Accept direct workflow_dispatch, repository_dispatch, webhook, issue, or API requests as a substitute for Owner authorization through FACTORY/COVEN.
- Publish private outputs, caches, logs, datasets, or source in this public repository.
- Copy secrets, vault data, grants, credentials, signing keys, or private audit material into LABRUN.

A future integration must not reinterpret authorization as permission to move another repository's workload to LABRUN. It may only support requests for already completed, approved artifacts.

## Permitted LABRUN work

- Develop LABRUN's own worker code and public interfaces.
- Build and test LABRUN's own source and synthetic fixtures.
- Create public/synthetic reusable artifacts that belong to the LABRUN project.
- Prepare a versioned release after Owner authorization and applicable quality, provenance, license, and security checks.
- Provide read-only distribution of an already completed artifact when separately authorized.

## GitHub Actions compute boundary

GitHub-hosted compute in LABRUN must be used for LABRUN's own repository work. The fact that LABRUN is public or that standard hosted runners may receive different billing treatment does not make it a general compute service.

Another repository must run its own project build and tests in its own repository context. It may consume a completed artifact; it may not ask LABRUN to run the workload or create a new build for it.

## Artifact and log handling

KIT is the intended central archive for approved artifacts and redacted execution evidence. LABRUN must not hold Google Drive credentials or connect directly to Drive.

When KIT intake is implemented and verified, LABRUN may transfer approved public artifacts, manifests, SHA-256 digests, provenance, test reports, and sanitized logs through a narrow authenticated path.

Until that transfer is verified:
- Do not claim KIT archival is operational.
- Do not store logs or private outputs in commits, releases, caches, or public artifacts.
- GitHub Actions platform logs remain subject to GitHub's own retention settings.
- Never log secrets, private data, or raw confidential payloads.

## Current status

- Repository visibility: public.
- Repository content: public/synthetic/declassified only.
- Remote private-repository job intake: prohibited and disabled.
- COVEN network authorization: not connected or runtime-verified.
- FACTORY task intake: not connected or runtime-verified.
- KIT artifact/log intake: not connected or runtime-verified.
- Worker activation and production integration: not verified.

Documentation describes the target boundary; it does not prove that a worker, integration, or release pipeline is active.


## Growth-first task routing

See [Growth-First, Compliance-Adaptive Operating Amendment](docs/GROWTH_FIRST_COMPLIANCE_ADAPTATION.md). Every request receives intake and an adaptation attempt; routine compliant work proceeds without repeated approval prompts. Existing security, ownership, cost and Owner-reserved boundaries remain in force.


## Sanitized public result artifacts

After a successful public LABRUN build/test job, the worker writes a minimal public result payload and strict v1 manifest. It verifies the payload byte length and SHA-256 before upload. The workflow attaches both files to its own GitHub Actions run for 7 days. This is an execution-evidence artifact, not a cross-repository package release. KIT intake, Drive storage, and private-side promotion remain disabled until the KIT-owned verification gate and authenticated transfer are completed.

## Public worker implementation candidate

The implementation candidate is tracked in [Draft PR #6](https://github.com/znth8/labrun/pull/6). Exact-head run [#52490353016](https://github.com/znth8/labrun/actions/runs/52490353016) passed BUILD_100, unit tests, and the LABRUN-owned public worker self-check. The self-check uploaded a 2-file result artifact (public JSON summary plus v1 SHA-256 manifest) to the same LABRUN Actions run with 7-day retention.

The workflow is restricted to pushes and pull requests in LABRUN. Direct `workflow_dispatch`, repository dispatch, webhook and external job intake are not enabled. The self-check executes only the fixed public `znth8/labrun` source at an immutable commit in a network-disabled Docker sandbox. No other repository's source or compute is accepted.

The candidate remains Draft/unmerged while the LABRUN–KIT synthetic acceptance and independent security/release gates are completed. The result artifact has not been transferred to KIT or Google Drive. COVEN/FACTORY runtime integration and private-source execution remain disconnected and fail-closed.
