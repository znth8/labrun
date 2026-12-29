# LABRUN POLICY

**Purpose:** LABRUN is Zenith's technology researcher.

## Roles

- FACTORY assigns authorized tasks.
- LABRUN researches technology and improves itself.
- KIT is the warehouse for artifacts.

LABRUN is not a warehouse, a general compute service, or a worker for other repositories.

## Work

LABRUN may:
- Research public technology, including the approved LAB Public source.
- Study public code and documentation while respecting licenses.
- Run bounded experiments using public or synthetic inputs.
- Improve and test its own code, research process, and build tools.
- Continue LABRUN-focused research and maintenance when no task is waiting.
- Package completed results for KIT.

LABRUN accepts work only from the Owner or an authorized FACTORY task. Public issues, dispatch events, webhooks, and API calls are not authorization by themselves.

## Safety and platform limits

- Never process private repository source, private datasets, secrets, or confidential payloads.
- Never run another repository's workload.
- Never provide compute-as-a-service or evade GitHub limits.
- Use bounded jobs, timeouts, concurrency limits, and resource budgets.
- Isolate untrusted experiments; do not give them credentials or elevated permissions.
- Do not change protected security settings, expand permissions, or deploy to production without approval.
- Keep changes reviewable and preserve the last known-good version.

## Artifacts and KIT

KIT is the warehouse and archive of record. LABRUN is not the warehouse.

Each artifact must have a stable ID, version, source/provenance, license, SHA-256 digest, manifest, and test result.
- Same ID, version, and digest: reuse the existing KIT record; do not create a duplicate.
- Changed content: create a traceable upgrade version after validation.
- Never overwrite the last known-good version.
- KIT must verify the received package and digest independently.
- Clean temporary copies only after KIT confirms receipt and verification.
- If transfer or verification fails, keep the only verified copy and retry safely.

## Status

These rules describe the required behavior. Automated task intake, research cycles, self-upgrade, KIT transfer, deduplication, verification, and cleanup are not operational until implemented and tested.
