const REPOSITORY = /^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/;
const COMMIT = /^[a-f0-9]{40}$/i;
const API_TIMEOUT_MS = 15_000;

async function readPublicJson(url, fetchImpl) {
  const response = await fetchImpl(url, {
    method: "GET",
    headers: { accept: "application/vnd.github+json", "x-github-api-version": "2022-11-28" },
    signal: AbortSignal.timeout(API_TIMEOUT_MS)
  });
  if (!response?.ok) throw new Error("PUBLIC_METADATA_UNAVAILABLE");
  return response.json();
}

/** Verify public metadata only. No credential is sent and no source is executed here. */
export async function verifyPublicSource({repository,commitSha,fetchImpl=globalThis.fetch}={}) {
  if (typeof repository !== "string" || !REPOSITORY.test(repository)) throw new Error("SOURCE_REPOSITORY_INVALID");
  if (!COMMIT.test(commitSha ?? "")) throw new Error("SOURCE_COMMIT_INVALID");
  if (typeof fetchImpl !== "function") throw new Error("FETCH_UNAVAILABLE");

  let repo;
  try { repo = await readPublicJson("https://api.github.com/repos/" + repository, fetchImpl); }
  catch { throw new Error("PUBLIC_SOURCE_LOOKUP_FAILED"); }

  if (!repo || repo.private !== false || repo.visibility !== "public" ||
      repo.full_name?.toLowerCase() !== repository.toLowerCase() || !Number.isSafeInteger(repo.id)) {
    throw new Error("SOURCE_REPOSITORY_NOT_PUBLIC");
  }

  let commit;
  try { commit = await readPublicJson("https://api.github.com/repos/" + repository + "/commits/" + commitSha, fetchImpl); }
  catch { throw new Error("PUBLIC_SOURCE_COMMIT_LOOKUP_FAILED"); }
  if (commit?.sha?.toLowerCase() !== commitSha.toLowerCase()) throw new Error("SOURCE_COMMIT_MISMATCH");

  return Object.freeze({repositoryId:repo.id,fullName:repo.full_name,visibility:"public",commitSha:commit.sha});
}
