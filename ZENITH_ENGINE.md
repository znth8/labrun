# Repository-local engine

LABRUN now has a bounded Python 3.11+ local task engine under `zenith_engine/` with a LABRUN-specific research adapter.

## Supported tasks
- `research_plan`: produce a structured research plan from a public/synthetic topic; it does not fetch sources.
- `self_check`: report local engine and workspace posture.

## Run
```bash
python -m zenith_engine.engine --task examples/research-plan.json
python -m unittest discover -s tests -v
```

Task envelopes are versioned JSON. Outputs are written once under `artifacts/runs/`; duplicate task IDs fail closed. Symlinks and paths outside the workspace are rejected.

## Boundaries
This is a local task engine, not a public compute service. No shell execution, network access, remote intake, cross-repository dispatch, credentials, shared workers, or paid services. The research-plan adapter records a plan only; actual source research and archive handoff are not yet implemented by this engine. This document covers only local execution, not private architecture maps or internal routing data.