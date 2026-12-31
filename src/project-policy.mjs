/**
 * Public source identities approved for LABRUN's repository-local self-check.
 * Add the public LAB repository only after its source has been reviewed,
 * sanitized, and published as a separate repository.
 */
const APPROVED_PUBLIC_SOURCES = new Map([
  ["znth8/labrun", 1515991158]
]);

export function isApprovedPublicSource(repository, repositoryId) {
  if (typeof repository !== "string" || !Number.isSafeInteger(repositoryId)) return false;
  const expectedId = APPROVED_PUBLIC_SOURCES.get(repository.toLowerCase());
  return expectedId !== undefined && expectedId === repositoryId;
}

export function approvedPublicSources() {
  return Object.freeze([...APPROVED_PUBLIC_SOURCES.keys()]);
}
