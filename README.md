# LABRUN

LABRUN is an independent public worker project for producing LABRUN-owned artifacts from public, synthetic, or explicitly declassified inputs.

LABRUN is **not** a general-purpose compute service, private-repository worker, outsourced development service, or remote job host.

## Mission and task ownership

LABRUN may build, test, and package only work that belongs to the LABRUN project and is explicitly authorized by the Owner.

LABRUN accepts only Owner-authorized work within its own public repository scope. A repository consumer is not an Owner and cannot directly assign remote work to LABRUN.

External task intake, remote job dispatch, and private-source checkout are not implemented or enabled.

## Prohibited use

LABRUN MUST NOT:
- Accept another repository's request to continue, repair, debug, develop, build, or test that repository's project.
- Check out private repository source or process private datasets on LABRUN's GitHub-hosted runners.
- Act as a free or shared compute service for other repositories.
- Accept direct workflow_dispatch, repository_dispatch, webhook, issue, or API requests as a substitute for Owner authorization.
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

External archive transfer is not implemented or enabled. LABRUN does not hold external storage credentials or connect to third-party archives.

Any future transfer requires a separately reviewed, authenticated, least-privilege intake and independent read-back verification.

Until that transfer is verified:
- Do not claim external archival is operational.
- Do not store logs or private outputs in commits, releases, caches, or public artifacts.
- GitHub Actions platform logs remain subject to GitHub's own retention settings.
- Never log secrets, private data, or raw confidential payloads.

## Current status

- Repository visibility: public.
- Repository content: public/synthetic/declassified only.
- Remote private-repository job intake: prohibited and disabled.
- Private authorization service: not connected or runtime-verified.
- External task intake: not connected or runtime-verified.
- External archive/log intake: not connected or runtime-verified.
- Worker activation and production integration: not verified.

Documentation describes the target boundary; it does not prove that a worker, integration, or release pipeline is active.

## Growth-first task routing

See [Growth-First, Compliance-Adaptive Operating Amendment](docs/GROWTH_FIRST_COMPLIANCE_ADAPTATION.md). Every request receives intake and an adaptation attempt; routine compliant work proceeds without repeated approval prompts. Existing security, ownership, cost and Owner-reserved boundaries remain in force.

See [Public Worker Isolation Boundary](docs/PUBLIC_WORKER_ISOLATION.md).

## Sanitized public result artifacts

After a successful public LABRUN build/test job, the worker writes a minimal public result payload and strict v1 manifest. It verifies the payload byte length and SHA-256 before upload. The workflow attaches both files to its own GitHub Actions run for 7 days. This is an execution-evidence artifact, not a cross-repository package release. External archive storage and cross-repository promotion remain disabled until an independently reviewed transfer contract and authenticated verification path exist.

## Public worker implementation candidate

The implementation candidate is tracked in [Draft PR #6](https://github.com/znth8/labrun/pull/6). Exact-head run [#52490353016](https://github.com/znth8/labrun/actions/runs/52490353016) passed BUILD_100, unit tests, and the LABRUN-owned public worker self-check. The self-check uploaded a 2-file result artifact (public JSON summary plus v1 SHA-256 manifest) to the same LABRUN Actions run with 7-day retention.

The workflow is restricted to pushes and pull requests in LABRUN. Direct `workflow_dispatch`, repository dispatch, webhook and external job intake are not enabled. The self-check executes only the fixed public `znth8/labrun` source at an immutable commit in a network-disabled Docker sandbox. No other repository's source or compute is accepted.

The candidate remains Draft/unmerged while independent security, release, and artifact-integrity gates are completed. The result artifact has not been transferred outside its originating Actions run. External coordinator integration and private-source execution remain disconnected and fail-closed.
