const REPOSITORY = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
const COMMIT = /^[a-f0-9]{40}$/i;

/**
 * Query GitHub public repository and commit metadata endpoints.
 * An optional repository-scoped read-only token raises the API allowance.
 * This verifies metadata; it does not fetch or store repository source.
 */
export async function verifyPublicSource({
  repository,
  commitSha,
  apiToken,
  fetchImpl = globalThis.fetch
} = {}) {
  if (typeof repository !== "string" || !REPOSITORY.test(repository)) {
    throw new Error("SOURCE_REPOSITORY_INVALID");
  }
  if (!COMMIT.test(commitSha ?? "")) {
    throw new Error("SOURCE_COMMIT_INVALID");
  }
  if (typeof fetchImpl !== "function") throw new Error("FETCH_UNAVAILABLE");

  const headers = {
    accept: "application/vnd.github+json",
    "x-github-api-version": "2022-11-28"
  };
  if (apiToken !== undefined && apiToken !== null) {
    if (
      typeof apiToken !== "string" ||
      apiToken.length < 1 ||
      apiToken.length > 8192 ||
      /\\s/.test(apiToken)
    ) {
      throw new Error("PUBLIC_SOURCE_AUTH_INVALID");
    }
    headers.authorization = "Bearer " + apiToken;
  }
  const repoResponse = await fetchImpl(
    "https://api.github.com/repos/" + repository,
    { method: "GET", headers }
  );
  if (!repoResponse?.ok) throw new Error("PUBLIC_SOURCE_LOOKUP_FAILED");

  const repo = await repoResponse.json();
  if (
    repo?.private !== false ||
    repo?.visibility !== "public" ||
    repo?.full_name?.toLowerCase() !== repository.toLowerCase() ||
    !Number.isSafeInteger(repo?.id)
  ) {
    throw new Error("SOURCE_REPOSITORY_NOT_PUBLIC");
  }

  const commitResponse = await fetchImpl(
    "https://api.github.com/repos/" + repository + "/commits/" + commitSha,
    { method: "GET", headers }
  );
  if (!commitResponse?.ok) throw new Error("PUBLIC_SOURCE_COMMIT_LOOKUP_FAILED");

  const commit = await commitResponse.json();
  if (commit?.sha?.toLowerCase() !== commitSha.toLowerCase()) {
    throw new Error("SOURCE_COMMIT_MISMATCH");
  }

  return Object.freeze({
    repositoryId: repo.id,
    fullName: repo.full_name,
    visibility: "public",
    commitSha: commit.sha
  });
}
