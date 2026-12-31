# Public Worker Isolation Boundary

**Status:** Public repository-local worker candidate. No external task admission or cross-repository execution is enabled.

## Scope

This repository and its workflows may contain only generic worker source, public documentation, reviewed public-source metadata, synthetic fixtures, and sanitized public build/test evidence.

Do not place private source, project notes, datasets, run outputs, logs, cache keys, credentials, tokens, private keys, cookies, authorization headers, or non-public repository identifiers in this repository.

## Execution boundary

- Accept only the exact public source repository and immutable commit allowlisted by the worker implementation.
- Do not accept arbitrary shell commands, arbitrary URLs, arbitrary repositories, or private payloads.
- Build/test execution occurs in an ephemeral, resource-bounded container with network disabled, read-only source, no host Docker socket, and no task credentials.
- Public source metadata is checked through unauthenticated GitHub public endpoints. No workflow token, personal access token, provider secret, or destination credential is passed to the worker or task container.
- Temporary workspaces are removed after execution. Public result artifacts are attached only to the originating Actions run with bounded retention.

## Transfer and release

No cross-repository transfer, private archive upload, Drive connection, external callback, or destination credential is configured. A successful build or same-run Actions artifact upload is not proof of external receipt, acceptance, or publication.

A future external delivery requires its own reviewed contract, independent identity verification, provenance and checksum checks, destination-side quarantine, read-back verification, and explicit authorization. Never delete the only verified copy before the receiving system has independently confirmed receipt.

## Operational status

The documented worker boundary is a public-side design and test constraint. It does not authorize external intake, private-source execution, shared compute, or production integration. Keep the worker fail-closed when identity, source scope, input classification, or artifact evidence is uncertain.
