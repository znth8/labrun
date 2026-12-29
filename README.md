# LABRUN

**LABRUN is a technology researcher.**

It studies public technology, tests useful ideas, and improves its own research and build capabilities.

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

## Rules

- Use public, synthetic, or explicitly approved inputs only.
- Do not process private repository code or another repository's workload.
- Do not accept arbitrary public requests as work authorization.
- Do not expose secrets, private data, or confidential outputs.
- No continuous jobs, compute service, or limit evasion.
- Do not create duplicate artifacts. Reuse identical records; store real upgrades as new versions.
- No KIT transfer or cleanup automation is claimed operational until independently implemented and verified.
- Do not change protected settings or deploy to production without approval.

## Status

The local task engine and offline tests are implemented on the working branch. Automated source research, evidence acquisition, self-upgrade, artifact registry, and KIT transfer remain NOT IMPLEMENTED / NOT TESTED.

See [Research Mission](docs/TECHNOLOGY_RESEARCH_MISSION.md), [Usage Policy](LABRUN_USAGE_POLICY.md), and [Artifact Rules](docs/ARTIFACT_DEDUP_AND_SELF_MAINTENANCE.md).
