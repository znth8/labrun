# LABRUN Research Engine

## Capabilities

LABRUN provides four repository-local task types:

- `research_plan`: offline query planning from a public/synthetic topic.
- `research_execute`: bounded public metadata discovery from Crossref and English Wikipedia.
- `experiment`: deterministic built-in text profiling on a supplied public/synthetic text sample.
- `self_check`: inspect local workspace posture and enabled task types.

## Public-source research limits

- Fixed HTTPS hosts only: `api.crossref.org` and `en.wikipedia.org`.
- Up to three distinct queries per task.
- At most three records per provider/query; results are deduplicated by canonical URL.
- Sequential requests, 0.2 second inter-request delay, 10 second timeout, 1 MB response ceiling.
- No arbitrary URL crawling, PDF/document downloads, private repositories, API keys, credentials, or external AI.
- Provider errors are recorded without leaking response bodies or request headers.
- Crossref and Wikipedia are discovery sources. Their metadata is not independent verification, peer review, or proof of a claim.

Run offline planning:

```bash
python -m zenith_engine.engine --task examples/research-plan.json
```

Run the live bounded research example (requires outbound network access):

```bash
python -m zenith_engine.engine --task examples/research-execute.json
```

Run a deterministic offline experiment:

```bash
python -m zenith_engine.engine --task examples/experiment.json
```

Run all tests:

```bash
python -m unittest discover -s tests -v
```

## Result integrity

The engine writes one JSON result per task ID under `artifacts/runs/`, refuses duplicate IDs, and reports a SHA-256 digest. Research results additionally include an evidence-set digest, provider counts, query provenance, and limitations.

## Not yet connected

KIT upload, KIT-side deduplication, independent archive read-back, and verified cleanup are not enabled. Do not delete local verified artifacts until KIT has independently confirmed receipt and digest. No credential or private integration configuration belongs in this public repository.
