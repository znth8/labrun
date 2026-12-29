# Growth-First, Compliance-Adaptive Operating Amendment

**Owner directive:** 2026-12-29  
**Policy:** Accept every request as an intake; adapt the method to applicable policy; do not create avoidable process barriers to growth.  
**Scope:** This is a policy/design amendment. It does not claim that cross-repository runtime integrations are active.

## Non-negotiable operating principle

Every request must be received, recorded, understood, and given a good-faith path to completion. A request must not be rejected merely because its initial format, implementation method, target sequence, or proposed tool is unsuitable.

The default response is **ADAPT AND PROCEED**, not reject. Preserve the legitimate objective and change the method, scope, sequence, data handling, destination, or implementation so it fits the applicable rules.

"All requests are accepted" means every request receives intake and an adaptation attempt. It does **not** mean every requested action, permission, data transfer, or outcome is automatically authorized.

## Canonical route

1. **Requesting repository** submits its objective and relevant context to **OPS / STEWARD**.
2. **OPS / STEWARD** checks the requester's identity, mandate, ownership and standing delegation; it records the request and forwards it to **FACTORY**. OPS must not create needless approval loops for work already inside standing authority.
3. **FACTORY** is the primary intake and operational reviewer. It checks completeness, duplicates, scope, dependencies, feasibility, priority, resource limits, and the owning repository. It adapts ordinary workflow details and prepares the task.
4. **COVEN** is consulted selectively for policy interpretation, uncertain/exceptional cases, cross-boundary access, sensitive data, security/permission changes, or elevated risk. COVEN supplies compliance rules and an independent decision where required; it is not a manual checkpoint for every routine task.
5. **FACTORY** records the result and places a compliant, authorized task in its ready queue.
6. The correct execution owner performs the work in its own repository and compute context. **Runner** and **LABRUN** are restricted to their own project-owned work; they are not shared build/repair workers for other repositories.
7. **KIT** archives completed artifacts and sanitized evidence after its archive interface is implemented and verified. Artifact retrieval is read-only and must not trigger execution.

## Risk-based routing

- **GREEN:** Routine, reversible, zero-cost work within existing permissions. FACTORY may validate and move it forward automatically; no repeated Owner prompt or manual COVEN review.
- **AMBER:** Bounded work within an existing standing delegation. FACTORY applies the required scope, tests, backup, least privilege, audit and rollback checks. Consult COVEN only where interpretation or a cross-boundary authorization is needed.
- **RED:** Actions reserved to the Owner under the canonical policy remain gated. Do not execute them by relabeling or adapting around the gate. Continue independent, separable work while the specific gated action waits.
- **BLACK:** Prohibited actions remain prohibited. Do not disguise, route around, or implement them.

No approval is needed for an adaptation that remains inside existing authority, permissions, zero-cost limits and approved scope. This directive is not blanket approval for billing, paid services, privileged credentials, permission expansion, destructive/irreversible operations, confidential-data egress, external publication, or high-risk production changes.

## Required behavior when a method fails policy

1. Keep the original objective open and recorded.
2. Identify the exact non-compliant method or constraint.
3. Propose and select the nearest compliant alternative.
4. Continue any safe, independent portion immediately.
5. Escalate only the precise portion that genuinely requires a separate authority or missing prerequisite.
6. If no compliant path exists, hold only that portion, state the concrete reason, and preserve alternatives for reconsideration. Never falsely report it as authorized or completed.

## Anti-bureaucracy requirements

- Do not send routine tasks through duplicate reviews.
- Reuse valid decisions, grants, test evidence and artifacts while they remain in scope and unexpired.
- Prefer machine-readable policy checks and automatic routing over manual approval requests.
- Do not make COVEN a mandatory human-style stop for every task.
- Do not let a policy check silently erase, downgrade or indefinitely stall a legitimate request.
- Record the adaptation and reason in the task audit trail.

## Boundary and implementation status

This amendment changes the intended policy and routing contract. It does not itself activate network APIs, remote dispatch, credentials, cross-repository access, worker queues, or KIT transfers. Each integration must remain disabled until its own authentication, least-privilege, negative tests, security checks and end-to-end evidence pass. Each repository retains its own code, data, compute and release boundaries.

## LABRUN responsibilities

LABRUN accepts only authorized tasks that belong to the LABRUN project and comply with its public, synthetic or explicitly declassified input boundary. It performs its own project work in its own compute context. It is not a shared build/repair worker for other repositories. Valid LABRUN-owned objectives must be adapted to compliant methods rather than rejected for an unsuitable initial method.


## Automatic safety adaptation, safe artifacts and restricted incident history

### 1. Default action: sanitize, adapt, continue

When a request or its inputs contain credentials/secrets, cost exposure, or dangerous/unsafe operations, do not simply discard the entire legitimate objective. Automatically transform the working plan to the nearest permitted method and continue all separable safe work.

- **Secrets and sensitive values:** redact from task envelopes, prompts passed downstream, generated files, logs, test fixtures, artifact metadata and archive packages. Replace with clearly marked placeholders such as `[REDACTED_SECRET]` or synthetic test values. Do not copy raw secret values into the audit trail or KIT. Preserve original source history unless an authorized repository owner separately changes it; sanitizing a derived copy is not permission to destructively rewrite history or revoke/rotate credentials.
- **Credentials already exposed:** prevent further propagation, mark the exposure in restricted incident history, and notify the responsible security/credential owner through the approved channel. Credential revocation/rotation and permission changes remain subject to the applicable privileged-action controls; do not pretend redaction has rotated a credential.
- **Cost exposure:** adapt to the zero-cost baseline (IDR 0 / USD 0), existing free quota, local/offline execution, smaller bounded workloads, or a deferred non-paid alternative. Never enable billing, paid APIs, subscriptions, paid compute, paid fallback, hidden metered overage or quota bypass. If no zero-cost path exists, hold only the cost-dependent portion and still produce a safe plan/specification or partial artifact where useful.
- **Dangerous or disallowed operations:** remove unsafe instructions, code paths, payloads, or operational steps from the executable plan and derived artifact. Replace them with defensive, preventive, simulated, synthetic, sandboxed, or otherwise compliant alternatives that preserve the legitimate objective. Do not reproduce actionable harmful details in the safe artifact or ordinary logs.
- **No safe equivalent:** isolate and hold only the irreducibly unsafe or unauthorized portion. Continue independent safe portions and produce a safe status/report artifact explaining the limitation and alternatives.

### 2. Safe artifact is required

For every adapted request, FACTORY must attempt to produce a useful safe deliverable rather than ending with a rejection. Depending on the task, this may be sanitized code/documentation, a safe implementation, synthetic test fixture, defensive checklist, migration plan, analysis, or a partial artifact plus explicit blocked-scope note.

Every artifact must carry, as applicable:
- Unique task and artifact IDs; version and owning repository.
- Original objective in a non-sensitive summary, adapted method and reason.
- Source commit/reference and provenance without secret values.
- Data classification and sanitization status.
- Relevant tests/checks and their actual results.
- SHA-256 digest where supported, acceptance status, and limitations.
- No embedded credentials, dangerous operational payloads, or unauthorized data.

A safe artifact must not be falsely labelled complete if only a partial or substitute deliverable was produced. State precisely what is complete and what remains held.

### 3. Restricted history for dangerous/high-risk cases

Create a dedicated, access-controlled safety incident history for cases involving dangerous requests, unsafe payloads, attempted policy bypass, secret exposure, or other material security events. Record only the minimum metadata needed for audit and prevention:

- Incident ID, related task ID, timestamp, requesting repository and authenticated principal/reference.
- Broad risk category and severity; a short non-actionable description of the issue.
- Detection source/rule ID and policy version.
- Adaptation/remediation applied, safe alternative selected, and affected scope.
- Safe artifact ID/digest and test/verification outcome.
- Whether the unsafe portion was isolated, deferred, or escalated; responsible reviewer and final disposition.
- Access, retention and review metadata.

Never store raw passwords, tokens, private keys, secret values, exploit payloads, harmful step-by-step instructions, or unnecessary personal data in this history. Keep any unavoidable forensic evidence in a separately approved restricted security system with its own access and retention controls; do not put it in general repository logs or ordinary KIT archives. Do not silently delete incident history or alter audit evidence to hide an event.

### 4. Responsibility

- **OPS / STEWARD:** ensure the request is accepted, scoped, and routed; record the decision reference without copying sensitive content.
- **FACTORY:** primary intake and adaptation owner; generate the safe artifact and ensure unsafe/costly portions are not dispatched.
- **COVEN:** maintain policy rules and review exceptional or ambiguous cases; routine known-safe adaptations need not wait for manual review.
- **Runner / LABRUN:** execute only adapted, authorized tasks within their own project and compute boundaries; reject unsafe inputs at the execution boundary and return safe evidence.
- **KIT:** archive only sanitized, approved artifacts and minimum safe audit metadata. Keep restricted dangerous-case history in a separately permissioned audit area; KIT must not become a repository for raw secrets or harmful payloads.

### 5. Enforcement and truthful status

These are mandatory design requirements. Until automated redaction, zero-cost enforcement, safe-artifact generation, restricted history access controls and negative tests are implemented and verified, report them as policy-defined/planned rather than active runtime protections. Fail closed for the unsafe portion, not for unrelated safe work.
