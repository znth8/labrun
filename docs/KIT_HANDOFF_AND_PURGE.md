# LABRUN KIT HANDOFF AND POST-VERIFICATION PURGE

**Status:** Required lifecycle policy; runtime automation is not yet implemented or verified.
**Applies to:** LABRUN-owned public/synthetic artifacts and sanitized execution evidence only.

## 1. Repository boundary

LABRUN is a public repository. It may contain only source, configuration, tests, documentation, and fixtures that are safe for unrestricted public disclosure. It must never contain credentials, private source/data, confidential payloads, private logs, vault exports, or private audit material.

A file does not become safe merely because it is intended for later backup. Do not place restricted content in LABRUN at any stage.

## 2. KIT is the archive of record

The private repository `znthapex/kit` is the intended archive of record for approved artifacts and sanitized evidence. LABRUN must not connect directly to Google Drive and must not store Drive credentials. Direct COVEN connectivity is not a prerequisite for routine LABRUN-owned builds; any exceptional authorization must be narrowly scoped and verifiable through the approved governance path.

## 3. Required handoff sequence

For each eligible artifact package:

1. Assign a stable artifact/task ID and record the LABRUN source commit.
2. Validate scope, public classification, provenance, license, sanitization, and test results.
3. Create a deterministic package and compute SHA-256 for every transferred file and the package manifest.
4. Transfer to the designated KIT intake path using an authenticated, least-privilege mechanism. Do not use public commits/releases as a transport for private material.
5. KIT must confirm the destination repository/path, accepted artifact ID, source commit, file inventory, and independently recomputed digest(s).
6. Read the accepted KIT record back and compare the inventory and digests with the source handoff.
7. Only after steps 5–6 pass may the transferred artifact package and temporary working files be purged from LABRUN.
8. Record a small public handoff receipt containing only artifact ID, KIT path, source commit, digest, verification timestamp, and purge result. Do not retain the payload or sensitive execution details in the receipt.

## 4. Purge rules

After verified KIT acceptance, remove from LABRUN:
- The handed-off generated artifact package and its duplicate copies.
- Temporary build outputs and staging directories created solely for that package.
- Sanitized execution files whose retention is not required for LABRUN's own reproducible tests.

Keep only LABRUN-owned source, tests, public configuration, documentation, synthetic fixtures, and the minimal non-sensitive receipt needed to prove archival and purge.

Do not delete source files, active workflow definitions, public documentation, or files needed to reproduce LABRUN itself under the label of artifact cleanup.

Git history is immutable by default. Ordinary file deletion does not erase prior Git history. If a secret or private payload was ever committed, treat it as an exposure incident: stop distribution, rotate/revoke affected credentials, and use the Owner-approved history-remediation procedure. Never claim the data is fully erased merely because the current tree no longer contains it.

## 5. Failure and retry behavior

If transfer, KIT acceptance, read-back, or digest verification fails:
- Do not purge the source package.
- Mark the handoff `BLOCKED` or `PARTIAL`.
- Preserve only the minimum safe staging state needed for retry; never stage restricted content in the public repo.
- Retry idempotently using the same artifact ID and expected digest.
- Escalate only the missing access, approval, or KIT-side action that cannot be completed by LABRUN.

## 6. Required negative tests

Before enabling automatic handoff/purge, tests must prove:
- No purge occurs when KIT is unreachable.
- No purge occurs when the artifact ID, inventory, or digest mismatches.
- No purge occurs on partial upload or failed read-back.
- Successful verified handoff removes the payload from the current LABRUN tree.
- Receipts contain no credentials, private source, raw logs, or confidential payloads.
- LABRUN cannot accept private-repository workloads or broaden its own permissions through the handoff path.

## 7. Current implementation status

As of this policy commit, this file defines the required behavior only. Automated KIT intake, read-back verification, purge execution, and end-to-end negative tests are **NOT IMPLEMENTED / NOT TESTED**. Do not describe the lifecycle as operational until each control has runtime evidence.
