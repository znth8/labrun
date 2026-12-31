const ZERO_COST_RUNNER = "github-hosted-public";

export function evaluateComputePolicy({
  runner = ZERO_COST_RUNNER,
  workflowRepositoryVisibility = "public",
  relatedProjectUse = false,
  estimatedCostMinor = 0,
  paidFallback = false
} = {}) {
  if (runner !== ZERO_COST_RUNNER) {
    return Object.freeze({ allowed: false, reason: "RUNNER_NOT_APPROVED" });
  }
  if (workflowRepositoryVisibility !== "public") {
    return Object.freeze({ allowed: false, reason: "PUBLIC_WORKFLOW_REPOSITORY_REQUIRED" });
  }
  if (relatedProjectUse !== true) {
    return Object.freeze({ allowed: false, reason: "RELATED_PROJECT_USE_NOT_VERIFIED" });
  }
  if (estimatedCostMinor !== 0 || paidFallback !== false) {
    return Object.freeze({ allowed: false, reason: "ZERO_COST_POLICY_VIOLATION" });
  }
  return Object.freeze({ allowed: true, reason: "PUBLIC_HOSTED_ZERO_COST_PATH" });
}
