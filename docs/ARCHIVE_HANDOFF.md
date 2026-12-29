# Candidate archive handoff

**The archive is the warehouse. LABRUN prepares completed artifacts for archive intake.**

## Candidate package now available

The `package_artifact` task creates:
- A versioned ZIP containing the completed research result and `MANIFEST.json`.
- A separate JSON manifest for indexing.
- Source and archive SHA-256 digests.
- Evidence provenance URLs, provider counts, source task identity, and a license-review note.
- An explicit `redistribution_status: review_required` flag.

Example:
```bash
python -m zenith_engine.engine --task examples/research-execute.json
python -m zenith_engine.engine --task examples/package-research.json
```

The package is a candidate for archive intake, not proof of receipt or archive acceptance.

## Required transfer protocol

1. Check whether the same artifact ID, version, and digest already exist in archive.
2. Reuse an identical record; send a new version only for a real upgrade.
3. Transfer through an authenticated, least-privilege method.
4. The archive independently checks the files and digests.
5. Read the archived package back and compare it with the submitted manifest.
6. Only after successful verification, remove temporary copies from LABRUN.

## Current implementation status

Local candidate packaging and manifest verification are implemented and exercised in CI. The workflow retains the candidate package as a GitHub Actions artifact for seven days. Authenticated archive upload, archive-side atomic duplicate checking, independent archive read-back, and cleanup are not implemented or runtime-verified. No credentials or archive tokens are stored here. Do not simulate a successful archive receipt and do not delete the only verified copy.

## If anything fails

Mark transfer BLOCKED or PARTIAL, preserve the local artifact, record the reason, and retry safely with the same artifact ID and digest.

## Public repository rule

LABRUN is public. Keep only public source, documentation, tests, safe configuration, and synthetic fixtures here. Never commit secrets or private payloads. Deleting a file does not erase its Git history.
