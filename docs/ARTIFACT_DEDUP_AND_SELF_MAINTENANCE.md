# LABRUN ARTIFACT RULES

LABRUN researches technology and improves itself. **KIT is the warehouse.**

## No duplicates

Every durable artifact needs:
- Stable artifact ID.
- Version.
- Source and provenance.
- License.
- SHA-256 digest and file manifest.
- Test result.

Rules:
- Same artifact ID, version, and digest: reuse the existing KIT record.
- Changed content: treat it as a new upgrade version, with a link to the previous version.
- Never overwrite the last known-good version.
- Similar filenames alone do not mean two artifacts are identical.

KIT must check for duplicates atomically and verify received files and digests independently.

## Research and self-improvement

When no authorized task is waiting, LABRUN may research public technology, study the approved LAB Public source, inspect its own code and dependencies, run bounded experiments, and prepare improvements to itself.

Experiments must be isolated and use public or synthetic inputs. Do not process private repository code, run another repository's workload, expose secrets, or use GitHub Actions as unlimited compute.

Self-upgrades must be reviewable, tested, and reversible. Failed candidates must not replace the last known-good version.

## Transfer to KIT

Send completed artifacts to KIT with their identity, version, provenance, manifest, digest, and test evidence. Remove temporary copies only after KIT confirms receipt and independent verification. If transfer or verification fails, preserve the only verified copy and retry safely.

## Status

These are design rules. Automated research, artifact registry, deduplication, KIT transfer, verification, and cleanup are not operational until implemented and tested.
