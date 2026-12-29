# LABRUN Research Engine

## Capabilities

LABRUN provides five repository-local task types:

- `research_plan`: offline query planning from a public/synthetic topic.
- `research_execute`: bounded public metadata discovery from Crossref and English Wikipedia.
- `experiment`: deterministic built-in text profiling on a supplied public/synthetic text sample.
- `package_artifact`: package one completed research result as a ZIP plus an integrity/provenance manifest for independent archive review.
- `self_check`: inspect local workspace posture and enabled task types.

## Public-source research limits

- Fixed HTTPS hosts only: `api.crossref.org` and `en.wikipedia.org`.
- Up to three distinct queries per task.
- At most three records per provider/query; results are deduplicated by URL.
- Sequential requests, 0.2 second inter-request delay, 10 second timeout, 1 MB response ceiling.
- No arbitrary URL crawling, PDF/document downloads, private repositories, API keys, credentials, or external AI.
- Provider errors are recorded without leaking response bodies or request headers.
- Crossref and Wikipedia are discovery sources. Their metadata is not independent verification, peer review, or proof of a claim.

Run offline planning:

```bash
python -m zenith_engine.engine --task examples/research-plan.json
```

Run bounded public research:

```bash
python -m zenith_engine.engine --task examples/research-execute.json
```

Run a deterministic offline experiment:

```bash
python -m zenith_engine.engine --task examples/experiment.json
```

Package the completed research output (run the research task first):

```bash
python -m zenith_engine.engine --task examples/package-research.json
```

Run all tests:

```bash
python -m unittest discover -s tests -v
```

## Result and package integrity

The engine writes one JSON result per task ID under `artifacts/runs/`, refuses duplicate IDs, and reports a SHA-256 digest. Research results additionally include an evidence-set digest, provider counts, query provenance, and limitations.

The package handler accepts only a completed JSON result under `artifacts/runs/`, caps source size at 2 MB, and creates a ZIP with exactly `research-result.json` and `MANIFEST.json`. The separate manifest includes stable artifact ID, semantic version, source digest, evidence count, provenance URLs, license-review note, and an explicit `review_required` redistribution status. Existing package paths are never overwritten.

## Not yet connected

Authenticated external archive upload, archive-side atomic deduplication, independent archive read-back, and verified cleanup are not enabled. Do not delete local verified artifacts until the receiving archive has independently confirmed receipt and digest. No credentials or private integration configuration belongs in this public repository.
