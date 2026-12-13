// Posting the gate's check run: one more attempt after a failure with no HTTP answer, none after an HTTP answer.
import { describe, expect, it } from "vitest";
import { postCompletedCheck } from "../hygiene/adapters.ts";
import { BudgetExhaustedError, GitHubError, RateLimitedError, type CheckRunInput } from "../lib/github.ts";

const run = {
  name: "shrincs-gate", head_sha: "a".repeat(40), external_id: "merge-group", conclusion: "success" as const,
  output: { title: "shrincs-gate: merge group", summary: "prs: 1" },
};

function fake(outcomes: (Error | number)[]) {
  const calls: { input: CheckRunInput; noRetry: boolean | undefined }[] = [];
  const gh = {
    async createCheckRun(input: CheckRunInput, options: { noRetry?: boolean } = {}) {
      calls.push({ input, noRetry: options.noRetry });
      const next = outcomes.shift();
      if (next instanceof Error) throw next;
      return { id: next ?? 1 };
    },
  };
  return { gh, calls };
}

describe("postCompletedCheck", () => {
  it("posts once when the first attempt succeeds", async () => {
    const { gh, calls } = fake([7]);
    await postCompletedCheck(gh, run);
    expect(calls).toHaveLength(1);
    expect(calls[0]?.noRetry).toBe(true);
    expect(calls[0]?.input).toMatchObject({ ...run, status: "completed" });
    expect(calls[0]?.input.completed_at).toMatch(/^\d{4}-\d\d-\d\dT/);
  });

  it("posts the same run once more after a failure with no HTTP answer", async () => {
    const { gh, calls } = fake([new TypeError("fetch failed"), 8]);
    await postCompletedCheck(gh, run);
    expect(calls).toHaveLength(2);
    expect(calls[1]?.noRetry).toBe(true);
    expect(calls[1]?.input).toEqual(calls[0]?.input);
  });

  it("makes two attempts at most", async () => {
    const second = new TypeError("fetch failed");
    const { gh, calls } = fake([new TypeError("fetch failed"), second, 9]);
    await expect(postCompletedCheck(gh, run)).rejects.toBe(second);
    expect(calls).toHaveLength(2);
  });

  it.each([
    ["an HTTP error", new GitHubError(503, "POST", "/repos/shrincsnet/x/check-runs", "unavailable")],
    ["a rate limit", new RateLimitedError(2_100_000)],
    ["an exhausted call budget", new BudgetExhaustedError(200)],
  ])("does not post again after %s", async (_label, error) => {
    const { gh, calls } = fake([error, 10]);
    await expect(postCompletedCheck(gh, run)).rejects.toBe(error);
    expect(calls).toHaveLength(1);
  });
});
