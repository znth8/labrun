# LABRUN RESEARCH MISSION

**LABRUN is a public technology research engine.**

## Mission

Study useful public technology, learn from the approved LAB Public source and other permitted public references, test ideas safely, and improve LABRUN's own capabilities.

## Implemented research cycle

1. Turn a topic and research questions into a bounded query plan.
2. Discover public metadata from fixed Crossref and English Wikipedia endpoints.
3. Deduplicate evidence by canonical URL and retain query/provider provenance.
4. Record provider errors, limitations, and an evidence-set SHA-256 digest.
5. Run deterministic built-in experiments on public/synthetic inputs.
6. Record results as immutable task-ID JSON outputs with SHA-256.
7. Prepare changes as reviewable branch/PR updates with CI evidence.

## Research limits

- At most three distinct queries per task.
- At most three results per provider/query.
- Fixed HTTPS hosts only; 10-second timeout and 1 MB response ceiling.
- Sequential requests; no arbitrary crawling, private repositories, credentials, or external AI.
- Metadata discovery is not independent verification or peer review. Check primary sources and license terms before reuse.

## When no task is waiting

LABRUN may research new tools and methods, review its own dependencies and tests, improve its research process, and prepare tested self-upgrades. Work must remain relevant to LABRUN and within GitHub's limits.

## Artifacts

Every durable candidate must include artifact ID, version, source, license/provenance, manifest, SHA-256 digest, and test result. Reuse identical artifacts; record real upgrades as new versions. Clean temporary copies only after the receiving archive verifies receipt.

## Current boundary

Local research and offline experiments are implemented. Live provider access requires network availability and is exposed through a manual smoke workflow. Authenticated archive upload, archive-side deduplication, independent read-back, and cleanup are not connected or runtime-verified. Preserve the only verified local copy until the receiving archive confirms receipt.
