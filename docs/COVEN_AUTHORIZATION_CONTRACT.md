# COVEN Authorization Contract

## Authority

COVEN is the single allow/deny authority for remote jobs. LABRUN is an execution worker, not a policy authority.

## Current blocker

The current COVEN implementation is a local single-user CLI and in-process service facade. Its policy library is deny-by-default, but the facade trusts the caller to authenticate the principal. It does not provide an authenticated network API, per-consumer service identity, signed execution grants, or durable replay protection.

For this reason, LABRUN's COVEN adapter currently returns COVEN_AUTHORIZATION_UNAVAILABLE. This is intentional. No remote job can be approved by LABRUN today.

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
- No COVEN vault file, master password, secret value, signing private key, or policy database is copied into LABRUN.
- A caller-supplied allowed=true, principal, or permission flag is never authoritative.

## Transport and public visibility

The eventual intake should carry only an opaque request reference in public workflow metadata. Repository names, private refs, private source, source diffs, tokens, and job outputs must not be placed in public workflow inputs, logs, artifacts, cache keys, or commits.

A trusted COVEN service must resolve the opaque reference and return the signed authorization result over an authenticated channel. This service endpoint does not exist yet.

## Enablement gate

Do not enable private repository checkout or execution until all of the following are complete:

1. COVEN authenticated API and grant lifecycle exist.
2. A least-privilege GitHub App identity is approved for only the required consumer repositories.
3. Private job source is confined to an ephemeral workspace and excluded from public logs, artifacts, and caches.
4. Results are returned only to the authorized private repository.
5. Negative authorization, expiry, replay, revocation, and cross-repository isolation tests pass.
