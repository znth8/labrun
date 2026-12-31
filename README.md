# LABRUN

Part of the public research ecosystem. Focus: cross-disciplinary literature discovery, evidence synthesis, standards mapping, and research-gap analysis. Read [Research Specialization](RESEARCH_SPECIALIZATION.md) for details.

**LABRUN is a technology researcher.**

It studies public technology and research across disciplines, maps the state of knowledge, compares methods, identifies gaps, and prepares evidence-backed research briefs. LABRUN may conduct bounded public-source metadata discovery; empirical studies, simulations, and prototypes belong to LAB Public.

## Capabilities

- Bounded public-source metadata research using Crossref and Wikipedia.
- Query planning, evidence deduplication, source provenance, provider error records, and SHA-256 evidence manifests.
- Deterministic offline experiments using built-in algorithms and public/synthetic inputs.
- Local task execution, self-checks, tests, and reviewable self-improvements.
- Reproducible JSON results and candidate ZIP packages with integrity manifests for external archive review.
- Offline evidence-review packages from researcher-supplied sources and findings, with citation validation and a SHA-256 manifest.

## Offline evidence-review package

This supplementary tool validates sources and findings that a researcher has already reviewed. It does not fetch papers or invent conclusions.

```bash
python -m labrun_research validate examples/research-review.example.json
python -m labrun_research build examples/research-review.example.json --output ./research-output/review-001
python -m unittest discover -s tests -v
```

The package includes a normalized research record, a cited Markdown report, and an integrity manifest. The public-source discovery engine remains separately bounded and must not be presented as peer review or proof.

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

Package the completed research result for external archive review:
```bash
python -m zenith_engine.engine --task examples/package-research.json
```

Tests:
```bash
python -m compileall -q zenith_engine tests
python -m unittest discover -s tests -v
```

See [Research Engine](docs/RESEARCH_ENGINE.md), [Live Smoke Test](docs/RESEARCH_SMOKE.md), and [Archive Handoff](docs/ARCHIVE_HANDOFF.md).

## Research limits

- Fixed HTTPS metadata providers only: Crossref and English Wikipedia.
- Maximum three distinct queries per task, three results per provider/query, 10-second timeout, 1 MB response ceiling, sequential requests.
- No arbitrary URL crawling, private repositories/data, secrets, credentials, shell execution, remote dispatch, external AI, paid APIs, or shared compute.
- Research results are discovery evidence, not proof, peer review, or independent fact verification. Verify source licenses and attribution before redistribution.

## Artifact archive boundary

Each task output has a stable task ID and SHA-256 digest. Completed research can be packaged into a ZIP with a provenance list, source digest, version, manifest, and review-required redistribution status. An external archive may accept candidates after independent review. Preserve the verified local copy until the archive independently verifies receipt and content. Automated authenticated transfer, deduplication, and archive read-back are not connected; no credentials are stored here.

## Rules

- Accept work only from the an authorized local operator.
- Use public or synthetic inputs only.
- Do not process private repository code or another repository's workload.
- Do not accept arbitrary public requests as work authorization.
- Do not expose secrets, private data, or confidential outputs.
- Respect GitHub Actions limits; no continuous jobs or compute-as-a-service.
- Reuse identical artifacts; version genuine improvements.
- Do not change protected settings or deploy to production without approval.

## Status

Planning, bounded public-source research, deterministic offline experiments, candidate package generation, and CI validation are implemented. Live public research, package manifest validation, and GitHub Actions artifact upload have passed on the tested branch. The offline evidence-review package is a separate local workflow. Authenticated archive transfer, atomic duplicate checking, archive read-back, and verified cleanup remain NOT IMPLEMENTED / NOT TESTED.


## Repository-local worker candidate

A separate worker candidate validates the public LABRUN repository identity and immutable source commit, then runs only the allowlisted build or test task inside a bounded Docker sandbox. The task container has no network, receives a read-only source mount, has no mounted host Docker socket or credentials, and has a size-limited temporary output area. Runtime images use explicit version tags.

The candidate creates a minimal public execution result and SHA-256 manifest, then attaches them only to its own GitHub Actions run for seven-day retention. This is temporary CI evidence, not a downstream archive receipt or durable backup.

External task intake, private-source work, cross-repository dispatch, paid compute, Google Drive transfer, and archive delivery remain disabled. The worker is not considered operational until the rebased exact-head build, unit tests, end-to-end self-check, artifact inspection, and owner acceptance all pass.
