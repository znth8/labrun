# LABRUN

**LABRUN is a technology researcher.**

It studies public technology, including the approved LAB Public source, tests useful ideas, and improves its own research and build capabilities.

## Capabilities

- Bounded public-source metadata research using Crossref and Wikipedia.
- Query planning, evidence deduplication, source provenance, provider error records, and SHA-256 evidence manifests.
- Deterministic offline experiments using built-in algorithms and public/synthetic inputs.
- Local task execution, self-checks, tests, and reviewable self-improvements.
- Reproducible JSON results and candidate ZIP packages with integrity manifests for KIT intake.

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

Package the completed research result for KIT intake:
```bash
python -m zenith_engine.engine --task examples/package-research.json
```

Tests:
```bash
python -m compileall -q zenith_engine tests
python -m unittest discover -s tests -v
```

See [Research Engine](docs/RESEARCH_ENGINE.md), [Live Smoke Test](docs/RESEARCH_SMOKE.md), and [KIT Handoff](docs/KIT_HANDOFF_AND_PURGE.md).

## Research limits

- Fixed HTTPS metadata providers only: Crossref and English Wikipedia.
- Maximum three distinct queries per task, three results per provider/query, 10-second timeout, 1 MB response ceiling, sequential requests.
- No arbitrary URL crawling, private repositories/data, secrets, credentials, shell execution, remote dispatch, external AI, paid APIs, or shared compute.
- Research results are discovery evidence, not proof, peer review, or independent fact verification. Verify source licenses and attribution before redistribution.

## Artifact and KIT boundary

Each task output has a stable task ID and SHA-256 digest. Completed research can be packaged into a ZIP with a provenance list, source digest, version, manifest, and review-required redistribution status. KIT remains the warehouse of record. LABRUN must preserve its verified local copy until KIT independently verifies receipt and content. Automated authenticated KIT upload, KIT-side deduplication, and independent archive read-back are not connected; no credentials are stored in this repository.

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

Planning, bounded public-source research, deterministic offline experiments, candidate package generation, and CI validation are implemented. Live public research, package manifest validation, and GitHub Actions artifact upload have passed on the tested branch. Authenticated KIT transfer, atomic duplicate checking, archive read-back, and verified cleanup remain NOT IMPLEMENTED / NOT TESTED.
