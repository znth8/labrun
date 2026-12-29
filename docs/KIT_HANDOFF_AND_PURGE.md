# LABRUN TO KIT

**KIT is the warehouse. LABRUN sends completed artifacts there.**

## What may be sent

Only LABRUN results that are safe for the destination: public or synthetic code, research notes, reusable components, packages, manifests, and sanitized test evidence. Never send secrets, private source, private data, or confidential logs.

## Transfer steps

1. Give the artifact a stable ID and version.
2. Record source, license/provenance, test result, manifest, and SHA-256 digest.
3. Check whether the same artifact and version already exist in KIT.
4. Reuse an identical record; send a new version only for a real upgrade.
5. Transfer through an authenticated, least-privilege method.
6. KIT independently checks the files and digests.
7. Read the archived package back and compare it with the submitted manifest.
8. Only after successful verification, remove temporary copies from LABRUN.

## If anything fails

Do not delete the only verified copy. Mark the transfer blocked or partial and retry safely with the same artifact ID and digest.

## Public repository rule

LABRUN is public. Keep only public source, documentation, tests, safe configuration, and synthetic fixtures here. Never commit secrets or private payloads. Deleting a file does not erase its Git history.

## Status

Automatic transfer, duplicate checking at KIT, read-back verification, and cleanup are not implemented or runtime-verified yet.
