# LABRUN ARTIFACT DEDUPLICATION AND AUTONOMOUS MAINTENANCE

**Status:** Required design policy; runtime implementation and tests are not yet verified.

## 1. Artifact identity and no-duplicate rule

Every produced artifact must have:
- A stable logical `artifact_id` derived from its product/purpose, independent of filename.
- A semantic version (or explicit build revision) for intentional upgrades.
- A SHA-256 digest of the exact packaged bytes and a manifest of file paths, sizes, and per-file digests.
- Source repository, source commit, build/workflow identity, creation time, classification, license/provenance, and test status.

Before archiving, LABRUN/KIT intake must check both logical identity and content digest:
- If the same artifact version and digest already exist, do not upload another payload. Record/reuse the existing KIT record and return its reference.
- If bytes are identical but metadata differs, do not create a second payload; append/update a non-sensitive provenance receipt where supported.
- If the logical artifact is the same but content differs, treat it as a candidate new version, not a duplicate. Require validation and an explicit version/revision relationship.
- Never overwrite a verified prior version in place. Preserve version history according to KIT retention policy.
- Different artifacts with coincidentally similar names must not be merged without matching identity and provenance.

The deduplication check must be atomic or protected against concurrent uploads. A preflight-only check is insufficient where two workers can upload simultaneously.

## 2. Upgrade policy

An upgrade is a new, traceable version of an existing artifact. It must record:
- Parent artifact ID and previous version/digest.
- New version and digest.
- Change summary and source commit.
- Build and test evidence, compatibility notes, and rollback reference.

A changed digest alone does not prove an upgrade is valid. Failed or unverified candidates must not replace the current stable version. Keep the last known-good version available for rollback.

## 3. Autonomous maintenance when no task is queued

When the authorized task queue is empty, LABRUN may enter a bounded self-maintenance cycle using its own build automation. Permitted activities:
- Inspect LABRUN-owned code, dependencies, workflows, documentation, and test health.
- Run existing tests, lint, dependency/security checks, and reproducible self-builds within configured resource limits.
- Identify and prioritize LABRUN-specific bugs, stale dependencies, reliability improvements, and documentation gaps.
- Prepare upgrade candidates on an isolated branch, build and test them, generate a report, and package eligible public artifacts for KIT.

The idle cycle must not:
- Accept or invent work for another repository.
- Check out private repositories or process private data.
- Access COVEN, retrieve secrets, expand permissions, or mint credentials.
- Modify authentication, authorization, security policy, branch protection, or other protected controls.
- Merge to the default branch, publish releases, deploy production, incur unapproved paid usage, or delete/replace stable artifacts without the required Owner approval.
- Run indefinitely. Enforce schedule, concurrency, time, and compute budgets, with a clear stop condition.

## 4. Promotion and rollback

Self-generated changes remain candidates until checks pass. Use a branch/PR or equivalent reviewable change set with test evidence. Routine low-risk maintenance may follow a separately approved standing policy if one exists; otherwise do not auto-merge. Security-sensitive changes, permission changes, production deployment, external publication, and destructive operations remain approval-gated.

On test failure, stop promotion, preserve the last known-good version, record the failure, and continue only with independent safe maintenance tasks.

## 5. KIT archive interaction

KIT remains the archive of record. Deduplication must be enforced at KIT intake as well as by LABRUN preflight. LABRUN must use an authenticated least-privilege transfer path. For private packages, encryption must occur before transfer using an approved public key; private decryption keys must not be placed in LABRUN or its public repository.

Purge temporary/payload copies from LABRUN only after KIT confirms acceptance and independent read-back verifies artifact identity, inventory, and digests. If a matching artifact already exists in KIT, verify that existing record before treating it as the accepted archive. Never delete the only verified copy.

## 6. Required tests before activation

- Same artifact ID + same version + same digest results in one stored payload and a reused reference.
- Same artifact ID + changed digest creates a version candidate, never an overwrite.
- Different artifact IDs remain distinct even when filenames match.
- Concurrent identical submissions do not create duplicate payloads.
- KIT unavailable, conflict, or digest mismatch causes no purge.
- Successful verified archival permits only the approved temporary/payload cleanup.
- Empty task queue triggers bounded LABRUN-only maintenance, not external task intake.
- Time/resource limits stop the cycle as configured.
- Failed tests prevent promotion and preserve the last known-good version.
- No self-escalation of permissions, secret access, auto-deployment, or unapproved publication is possible.

## 7. Implementation status

This document defines intended behavior. Artifact registry/deduplication, atomic KIT intake, autonomous idle maintenance, candidate promotion, rollback automation, and the tests above are **NOT IMPLEMENTED / NOT TESTED** until runtime evidence is recorded.
