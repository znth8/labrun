# LABRUN local Forge intake contract (schema v1)

**Status: local-only acceptance. External intake and remote dispatch are disabled.**

This adapter is deliberately separate from the existing CLI. It accepts a strict
version-1 envelope in-process and delegates the validated task to the existing
`zenith_engine.engine.run_task` runtime. It does not start a server, register a
webhook, use credentials, or establish an authenticated cross-repository channel.

## Envelope

Required top-level fields are exact (unknown or missing fields are rejected):

- `schema_version`: integer `1`
- `job_id`: 1–64 character stable identifier
- `sender_identity`: pinned local acceptance identity
- `receiver_repository_id`: `znth8/labrun`
- `capability`: `research.execute.public_metadata`
- `idempotency_key`: 16–128 character stable key
- `payload`: task schema v1 with `task_type=research_execute` and public inputs

The sender pin is a local test identity, **not proof of authenticated FORGE
identity**. Do not expose `submit` over a network until Owner-approved transport,
authentication, authorization, and replay policy are implemented.

## Persistence and execution

SQLite reserves the idempotency key before execution. Replaying an identical
envelope returns its prior receipt without executing the runtime again. Reusing
the key with changed content is rejected. A failed execution remains terminal;
recovery requires a separately authorized new job ID rather than implicit retry.

The adapter writes the existing LABRUN task JSON, calls
`zenith_engine.engine.run_task`, then creates a result envelope containing
runtime status, artifact manifest, provenance, SHA-256, and a relative result
reference. Read-back reopens the result and verifies the artifact digest.

## Acceptance

Run:

```bash
python -m unittest tests.test_local_intake -v
python -m unittest discover -s tests -v
```

The tests stub only the public metadata provider responses; the actual LABRUN
task runtime, task validation, output writer, SQLite ledger, manifest creation,
and read-back logic execute. This proves the local receiver contract and runtime
path, not a FORGE-to-LABRUN network handoff.

## Remaining bilateral gate

FORGE must later produce this exact envelope through an Owner-approved
authenticated transport, read the acknowledgement/result reference, retrieve
the result, and independently verify the artifact SHA-256. Until then the
system remains **LOCAL-ONLY / NOT BILATERAL E2E**.
