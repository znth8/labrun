# Live Research Smoke Test

The live research example is intentionally manual and bounded. It uses public metadata APIs only and does not require secrets.

```bash
python -m zenith_engine.engine --task examples/research-execute.json
```

Acceptance checks:
- Task exits successfully.
- Result JSON reports `network_used: true`.
- Provider counts and evidence count are present.
- Every evidence record has provider, title, URL, and matched query.
- Evidence SHA-256 is 64 hexadecimal characters.
- A second execution with the same task ID is rejected rather than overwriting the first result.

If provider access is unavailable, preserve the error record and retry later with a new task ID. Never bypass host allowlists, timeouts, or response-size bounds.
