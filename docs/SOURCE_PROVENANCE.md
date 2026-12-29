# Source Provenance

LABRUN's initial generic job and resource contracts are adapted from the following public source files in the separate public Runner repository:

| LABRUN component | Public source | Source blob |
|---|---|---|
| src/job-contract.mjs | znth8/Runner/runner-engine/protocol.js | e8ef7ae39e417a2e3416b8a88353f50861983647 |
| src/cost-policy.mjs | znth8/Runner/runner-engine/cost-guard.js | 45d547f42920ccf1e5cffe34bc70584aedd37561 |
| BUILD_100 approach | znth8/Runner/runner-engine/build-gate.mjs | 8ef38cc77e93a65b12eb91705ce91ececeaba69d |

The copied concepts are narrowed for LABRUN. The full Runner daemon, Docker host, queue, provider adapters, credentials, and deployment package are not duplicated.

No source code, files, repository history, artifacts, datasets, or vault contents from the private LAB workspace or COVEN project have been copied into this repository. The COVEN document describes only a proposed public integration contract.
