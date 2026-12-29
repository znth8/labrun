# LABRUN TO KIT

**KIT is the warehouse. LABRUN prepares completed artifacts for KIT.**

## What may be sent

Only LABRUN results that are safe for the destination: public or synthetic code, research notes, reusable components, packages, manifests, and sanitized test evidence. Never send secrets, private source, private data, or confidential logs.

## Required package

- Stable artifact ID and semantic version.
- Source/provenance, source URLs, and license/attribution notes.
- Research or experiment result and limitations.
- File manifest, sizes, and SHA-256 digests.
- Unit/CI test result and source commit.
- Duplicate-check key based on artifact ID, version, and digest.

## Required transfer protocol

1. Check whether the same artifact ID, version, and digest already exist in KIT.
2. Reuse an identical record; send a new version only for a real upgrade.
3. Transfer through an authenticated, least-privilege method.
4. KIT independently checks the files and digests.
5. Read the archived package back and compare it with the submitted manifest.
6. Only after successful verification, remove temporary copies from LABRUN.

## Current implementation status

LABRUN currently writes local task-result JSON with SHA-256 digests. A complete package manifest and KIT API/client handshake are not implemented. No credentials or archive tokens are stored here. Do not simulate a successful KIT receipt and do not delete the only verified copy.

## If anything fails

Mark transfer BLOCKED or PARTIAL, preserve the local artifact, record the reason, and retry safely with the same artifact ID and digest.

## Public repository rule

LABRUN is public. Keep only public source, documentation, tests, safe configuration, and synthetic fixtures here. Never commit secrets or private payloads. Deleting a file does not erase its Git history.
