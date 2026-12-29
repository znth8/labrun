# LABRUN

**LABRUN is a technology researcher.**

It studies public technology, including the approved LAB Public source, tests useful ideas, and improves its own research and build capabilities.

## Roles

- **FACTORY** — assigns authorized tasks.
- **LABRUN** — researches technology and improves itself.
- **KIT** — the warehouse for artifacts.

LABRUN is not a warehouse, public compute service, or worker for other repositories.

## What LABRUN does

- Research public code, tools, standards, and documentation.
- Record useful findings, sources, and licenses.
- Run small, isolated, resource-limited experiments.
- Improve and test LABRUN itself.
- When no task is waiting, continue useful research and maintenance.
- Package completed results and send them to KIT.

## Rules

- Accept work only from the Owner or an authorized FACTORY task.
- Use public, synthetic, or explicitly approved inputs only.
- Do not process private repository code or another repository's workload.
- Do not accept arbitrary public requests as work authorization.
- Do not expose secrets, private data, or confidential outputs.
- Respect GitHub Actions limits. No continuous jobs, compute service, or limit evasion.
- Do not create duplicate artifacts. Reuse an identical KIT record; store a real upgrade as a new version.
- Keep temporary results until KIT confirms receipt and verifies the package. Then clean up temporary copies.
- Test changes before proposing an upgrade. Do not change protected settings or deploy to production without approval.

## Local engine

LABRUN now includes a bounded Python task engine. See [ZENITH_ENGINE.md](ZENITH_ENGINE.md).

Supported tasks:
- `research_plan`: produce a structured plan from a public/synthetic topic; it does not fetch sources.
- `self_check`: inspect local workspace posture.

Run:
```bash
python -m zenith_engine.engine --task examples/research-plan.json
python -m unittest discover -s tests -v
```

The engine is local-only and does not perform source acquisition, KIT transfer, or remote task dispatch.

## Current status

The mission and rules are documented. The local engine, offline tests, and example task are implemented on the working branch; CI tests and sample task execution passed on the tested commit. Automated source research, evidence acquisition, self-upgrade, artifact registry, and KIT transfer remain NOT IMPLEMENTED / NOT TESTED.

See [Research Mission](docs/TECHNOLOGY_RESEARCH_MISSION.md), [Usage Policy](LABRUN_USAGE_POLICY.md), [Artifact Rules](docs/ARTIFACT_DEDUP_AND_SELF_MAINTENANCE.md), and [KIT Transfer](docs/KIT_HANDOFF_AND_PURGE.md).
