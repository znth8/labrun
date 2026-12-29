# COVEN Authorization Contract

## Authority

COVEN is the single allow/deny authority for remote jobs. LABRUN is an execution worker, not a policy authority.

## Current integration state

The approved COVEN-to-LABRUN grant interface is not connected. Therefore LABRUN's adapter currently denies every remote job. This is intentional. This document defines the public integration contract; it does not reproduce or describe COVEN's private implementation.

## Required future grant

Before private repository intake is enabled, COVEN must issue a short-lived, single-use, cryptographically signed grant with at least:

- issuer and audience fixed to COVEN and LABRUN;
- an authenticated consumer identity established outside caller input;
- immutable GitHub repository ID and exact commit SHA;
- a narrow task allowlist (initially build/test only);
- maximum runtime and resource limits;
- issue time, expiry, unique grant ID, and revocation/replay status;
- an explicit statement that the workload is related to the authorized project.

LABRUN must verify the signature, issuer, audience, repository ID, commit, task, expiry, and one-time use. Any missing, malformed, expired, revoked, replayed, or unverifiable grant must be denied.

## Key boundary

- COVEN retains the signing private key.
- LABRUN receives only a public verification key.
- No vault file, master password, secret value, signing private key, or policy database is copied into LABRUN.
- A caller-supplied allowed flag, principal, or permission flag is never authoritative.

## Transport and public visibility

The eventual intake should carry only an opaque request reference in public workflow metadata. Repository names, private refs, private source, source diffs, tokens, and job outputs must not be placed in public workflow inputs, logs, artifacts, cache keys, or commits.

A trusted COVEN service must resolve the opaque reference and return the signed authorization result over an authenticated channel. That approved service interface is not connected yet.

## Enablement gate

Do not enable private repository checkout or execution until all of the following are complete:

1. The approved COVEN authenticated grant interface and grant lifecycle are available.
2. A least-privilege GitHub App identity is approved for only the required consumer repositories.
3. Private job source is confined to an ephemeral workspace and excluded from public logs, artifacts, and caches.
4. Results are returned only to the authorized private repository.
5. Negative authorization, expiry, replay, revocation, and cross-repository isolation tests pass.
