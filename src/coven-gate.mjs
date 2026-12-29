/**
 * COVEN is the authorization authority.
 *
 * The current COVEN implementation is a local, single-user in-process facade.
 * It has no authenticated service API or signed one-time execution grant.
 * Therefore this adapter deliberately denies every remote job.
 *
 * Do not replace this with a caller-supplied boolean or caller-supplied
 * principal. Enable only after COVEN provides authenticated grant issuance,
 * expiry, revocation, and replay protection.
 */
export const COVEN_GATE_STATUS = Object.freeze({
  connected: false,
  state: "BLOCKED",
  reason: "COVEN_REMOTE_AUTHORIZATION_NOT_AVAILABLE"
});

export function requireCovenApproval() {
  throw new Error("COVEN_AUTHORIZATION_UNAVAILABLE");
}
