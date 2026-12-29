# LABRUN

**LABRUN is a technology researcher.**

It studies public technology, including the approved LAB Public source, tests useful ideas, and improves its own research and build capabilities.

## Roles

- **FACTORY** — assigns authorized tasks.
- **LABRUN** — researches technology and improves itself.
- **KIT** — the warehouse for artifacts.

LABRUN is not a warehouse, public compute service, or worker for other repositories.

## Capabilities

- Bounded public-source metadata research using Crossref and Wikipedia.
- Query planning, evidence deduplication, source provenance, provider error records, and SHA-256 evidence manifests.
- Deterministic offline experiments using built-in algorithms and public/synthetic inputs.
- Local task execution, self-checks, tests, and reviewable self-improvements.
- Reproducible JSON outputs under `artifacts/runs/`.

## Quick start

Python 3.11+; core engine uses only the standard library.

Offline plan:
```bash
python -m zenith_engine.engine --task examples/research-plan.json
```

Bounded public-source research (network required):
```bash
python -m zenith_engine.engine --task examples/research-execute.json
```

Deterministic offline experiment:
```bash
python -m zenith_engine.engine --task examples/experiment.json
```

Tests:
```bash
python -m compileall -q zenith_engine tests
python -m unittest discover -s tests -v
```

See [Research Engine](docs/RESEARCH_ENGINE.md) and [Live Smoke Test](docs/RESEARCH_SMOKE.md).

## Research limits

- Fixed HTTPS metadata providers only: Crossref and English Wikipedia.
- Maximum three distinct queries per task, three results per provider/query, 10-second timeout, 1 MB response ceiling, sequential requests.
- No arbitrary URL crawling, private repositories/data, secrets, credentials, shell execution, remote dispatch, external AI, paid APIs, or shared compute.
- Research results are discovery evidence, not proof, peer review, or independent fact verification. Verify source licenses and attribution before redistribution.

## Artifact and KIT boundary

Each task output has a stable task ID and SHA-256 digest. KIT remains the warehouse of record. LABRUN must preserve its verified local copy until KIT independently verifies receipt and content. Automated KIT upload, deduplication, read-back, and cleanup are not yet connected; no credentials are stored in this repository.

## Rules

- Accept work only from the Owner or an authorized FACTORY task.
- Use public or synthetic inputs only.
- Do not process private repository code or another repository's workload.
- Do not accept arbitrary public requests as work authorization.
- Do not expose secrets, private data, or confidential outputs.
- Respect GitHub Actions limits; no continuous jobs or compute-as-a-service.
- Reuse identical artifacts; version genuine improvements.
- Do not change protected settings or deploy to production without approval.

## Status

The local engine supports planning, bounded public metadata research, deterministic offline experiments, and self-check. Unit/CI tests validate the engine and provider handling with mocked responses. Live network research is available through a manual GitHub Actions workflow and still requires its own successful runtime smoke test. KIT transfer and independent archive verification remain NOT IMPLEMENTED / NOT TESTED.

See [Research Mission](docs/TECHNOLOGY_RESEARCH_MISSION.md), [Usage Policy](LABRUN_USAGE_POLICY.md), [Artifact Rules](docs/ARTIFACT_DEDUP_AND_SELF_MAINTENANCE.md), and [KIT Transfer](docs/KIT_HANDOFF_AND_PURGE.md).
