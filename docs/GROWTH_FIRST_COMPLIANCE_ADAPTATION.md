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
