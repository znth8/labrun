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

## KIT archive and cleanup rule

Approved LABRUN-owned artifacts and sanitized evidence are destined for private `znthapex/kit`. After KIT confirms receipt and an independent read-back verifies the complete inventory and SHA-256 digests, the handed-off payload and temporary staging outputs must be removed from LABRUN. If verification fails, deletion is forbidden. LABRUN retains only its own public source, tests, documentation, public configuration, synthetic fixtures, and a minimal non-sensitive archive receipt. See [KIT Handoff and Post-Verification Purge](docs/KIT_HANDOFF_AND_PURGE.md).

This lifecycle is currently a documented requirement, not an active integration. The current LABRUN tree contains no artifact payload directories to purge. KIT's currently inspected scheduled backup workflow targets `znth8/lab-public`, not `znth8/labrun`; LABRUN-to-KIT intake and purge automation remain unverified.

## Artifact deduplication and autonomous maintenance

LABRUN must not create duplicate artifact payloads: reuse an existing KIT record when artifact identity, version, and SHA-256 match. A real upgrade is a new traceable version; never overwrite the last known-good version. When no authorized task is queued, LABRUN may run bounded self-maintenance and prepare tested LABRUN-only upgrade candidates, but it must not self-escalate permissions, access private repositories, auto-deploy, or publish/merge protected changes without the required approval. See [Artifact Deduplication and Autonomous Maintenance](docs/ARTIFACT_DEDUP_AND_SELF_MAINTENANCE.md).

These are policy requirements, not proof of active automation. Deduplication, idle maintenance, promotion, rollback, and KIT intake remain unverified.
