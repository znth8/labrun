# LABRUN USAGE & COMPUTE COMPLIANCE POLICY

**Status:** Mandatory  
**Scope:** LABRUN source, workflows, workers, artifacts, and integrations.

## 1. Project ownership

LABRUN executes only tasks belonging to the LABRUN project and explicitly authorized by the Owner.

The target governance path is Owner or delegated OPS/STEWARD intake → FACTORY → the correct repository owner. FACTORY is the primary operational reviewer and task-envelope owner. COVEN is consulted selectively for ambiguous policy interpretation, elevated risk, security/sensitive-data cases, cross-boundary access, or a scoped grant required by policy. Routine GREEN work within standing delegation does not require a fresh manual COVEN review. Any mandatory identity or grant remains fail-closed. The integration is currently not connected or verified; do not treat this target path as active until implementation and end-to-end evidence exist.

## 2. Prohibited external workloads

LABRUN must not accept requests from another repository to continue, repair, debug, develop, build, test, package, or deploy that repository's project.

LABRUN must not:
- Check out private repository source to execute the consumer's workload.
- Offer public GitHub-hosted runners as compute-as-a-service.
- Accept direct remote job intake, repository dispatch, webhook, API, or workflow calls as an alternative to Owner authorization.
- Use the public status of LABRUN or standard-runner billing treatment as a reason to execute unrelated work.
- Transfer private source, datasets, output, credentials, logs, caches, or vault content into this public repository.

## 3. Allowed execution

Allowed tasks are limited to LABRUN's own source, local contracts, worker code, public/synthetic fixtures, deterministic validation, and Owner-authorized LABRUN artifacts.

Every executable task must have a task ID, defined scope, resource/time limits, expected artifact, validation criteria, and evidence of authorization. Until the FACTORY/COVEN gate is implemented and verified, no externally dispatched task may run.

## 4. Consumer boundary

Other repositories may consume completed artifacts after provenance, version, digest, license, release state, and authorization checks.

Artifact consumption must be read-only and must not:
- Create a new LABRUN task.
- Trigger a rebuild or retest.
- Send consumer source code for processing.
- Expand LABRUN permissions or resource scope.

If an artifact does not exist, the consumer must build its own project locally or the Owner may separately authorize a new LABRUN-owned product task.

## 5. GitHub compute

GitHub Actions compute in LABRUN is reserved for LABRUN's own software project activities. A reusable workflow or remote dispatch path must not be used to run another repository's workload.

The source repository, workflow execution context, billing, and artifact ownership must remain clear. Public repository status is not an exemption from GitHub's applicable terms, product limits, or acceptable-use restrictions.

## 6. COVEN and compliance adaptation

FACTORY is the primary operational reviewer and adapts routine requests under standing policy. COVEN is the independent policy/authorization authority for cases that need it: ambiguous interpretation, elevated risk, security/sensitive data, cross-boundary access, or a grant specifically required by policy. It should identify compliant execution methods and preserve legitimate objectives where possible; it must not arbitrarily reject a request.

Compliance adaptation does not override mandatory restrictions, grant access by default, or authorize private-source processing on LABRUN. Missing or unverifiable authorization means the remote execution path remains unavailable.

## 7. KIT, artifacts, and logs

KIT is the intended archive for approved artifacts and redacted execution evidence. LABRUN must not store Google Drive credentials.

After a secure, verified KIT integration exists, send approved artifact packages, manifests, source commit, workflow/run identity, SHA-256 digest, test results, and sanitized logs to KIT.

Until then, do not claim central archival or automatic transfer is operational. GitHub Actions logs remain governed by GitHub retention settings. Never log secrets or private payloads.

## 8. Required verification

Before worker activation or any artifact distribution integration:
- Verify only LABRUN-owned repository work can execute.
- Add negative tests proving remote private-repository jobs are rejected.
- Verify no private source is checked out or copied into this public repository.
- Verify least-privilege workflow permissions and no secret leakage.
- Verify provenance, artifact digest, license, and release state.
- Verify KIT intake separately and record exact commit and test evidence.

Policy text alone is not technical enforcement. Mark implementation and runtime status only after tests and end-to-end verification.

## 9. Mandatory KIT handoff and post-verification purge

The detailed lifecycle is defined in [KIT Handoff and Post-Verification Purge](docs/KIT_HANDOFF_AND_PURGE.md) and is mandatory. Any LABRUN-owned artifact package eligible for archival must be handed to private `znthapex/kit`, independently verified by read-back and SHA-256/inventory comparison, and then removed from the current LABRUN working tree. LABRUN must not retain duplicate handed-off payloads or temporary staging outputs after verified acceptance. Keep only LABRUN source, tests, public configuration, documentation, synthetic fixtures, and a minimal non-sensitive archival receipt.

**Fail-safe:** never delete the only verified copy. If KIT intake, read-back, or digest verification fails, do not purge; mark the handoff BLOCKED/PARTIAL and retry safely. Ordinary Git deletion does not erase prior commit history. A prior secret/private-data commit is an exposure incident requiring credential rotation and Owner-approved history remediation.

This is a required policy, not proof of an active implementation. KIT handoff automation, purge automation, and negative tests remain NOT IMPLEMENTED / NOT TESTED until runtime evidence exists.

## 10. Artifact deduplication and autonomous maintenance

The detailed requirements are defined in [Artifact Deduplication and Autonomous Maintenance](docs/ARTIFACT_DEDUP_AND_SELF_MAINTENANCE.md) and are mandatory.

- Use a stable logical artifact ID, explicit version, package SHA-256, and per-file manifest.
- If artifact ID, version, and digest match an existing KIT record, reuse that record; do not upload another payload.
- A changed artifact is a candidate upgrade with parent/version provenance, validation evidence, and rollback reference. Never overwrite the last known-good version.
- Concurrent submissions must be deduplicated atomically at KIT intake.
- When no authorized task is queued, LABRUN may run bounded maintenance and prepare LABRUN-only upgrade candidates using its own build automation.
- Idle maintenance must respect time/resource limits and cannot process other repositories' workloads, access private sources, self-grant permissions, access secrets, change protected security controls, auto-deploy, or publish/merge protected changes without required approval.
- Failed validation blocks promotion and preserves the last known-good version.

These are mandatory design rules. Artifact registry/deduplication, atomic KIT intake, autonomous idle maintenance, candidate promotion, rollback automation, and associated tests remain NOT IMPLEMENTED / NOT TESTED until runtime evidence exists.
