# LABRUN


Part of the public research ecosystem. Focus: cross-disciplinary discovery, scientific and technology literature, evidence synthesis, and emerging research. Read [Research Specialization](RESEARCH_SPECIALIZATION.md) for details.

**LABRUN is a technology researcher.**

It studies public technology, tests useful ideas, and improves its own research and build capabilities.

## Roles

- **Task admission** — accepts only Owner-authorized work within the documented scope.
- **LABRUN** — researches technology and improves itself.
- **Artifact handling** — packages completed results and retains verified provenance.

LABRUN is not a warehouse, public compute service, or worker for other repositories.

## Quick start — local evidence-review package

The current branch includes an offline, standard-library review packager. Supply the sources you actually reviewed and link each finding to source IDs:

```bash
python -m labrun_research validate examples/research-review.example.json
python -m labrun_research build examples/research-review.example.json --output ./research-output/review-001
python -m unittest discover -s tests -v
```

The package contains a normalized research record, a cited Markdown report, and a SHA-256 manifest. The engine validates HTTPS source references and evidence links; it does not fetch papers or invent findings.

## What LABRUN does

- Research public code, tools, standards, and documentation.
- Record useful findings, sources, and licenses.
- Run small, isolated, resource-limited experiments.
- Improve and test LABRUN itself.
- When no task is waiting, continue useful research and maintenance.
- Package completed results with integrity manifests.

## Rules

- Accept work only from the Owner or an explicitly authorized task-admission process.
- Use public, synthetic, or explicitly approved inputs only.
- Do not process private repository code or another repository's workload.
- Do not accept arbitrary public requests as work authorization.
- Do not expose secrets, private data, or confidential outputs.
- Respect GitHub Actions limits. No continuous jobs, compute service, or limit evasion.
- Do not create duplicate artifacts. Reuse an identical artifact record; store a real upgrade as a new version.
- Keep temporary results until any approved recipient confirms receipt and verifies the package. Then clean up temporary copies.
- Test changes before proposing an upgrade. Do not change protected settings or deploy to production without approval.

## Current status

The mission and rules are documented. The offline evidence-review package engine and its CI tests are implemented on the research-expansion branch. Automated external discovery, Factory routing, self-upgrade, and KIT transfer are not yet verified as operational.

See [Research Mission](docs/TECHNOLOGY_RESEARCH_MISSION.md), [Usage Policy](LABRUN_USAGE_POLICY.md), and [Artifact Rules](docs/ARTIFACT_DEDUP_AND_SELF_MAINTENANCE.md).
