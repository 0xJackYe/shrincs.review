import { describe, expect, it } from "vitest";
import {
  assertAllowedRepo,
  parseArgs,
  parseTimestampMs,
  runRecheck,
  selectStaleGatePrs,
  toggleTrailingSpace,
  type OpenPrSummary,
} from "../ops/recheck-stale-gate.ts";

describe("recheck-stale-gate", () => {
  it("restricts target repositories strictly to shrincsnet/*", () => {
    expect(() => assertAllowedRepo("shrincsnet/shrincs.review")).not.toThrow();
    expect(() => assertAllowedRepo("SatoshiPortal/bdk-hashcover")).toThrow(/restricted to shrincsnet/);
    expect(() => parseArgs(["--repo", "other/repo"])).toThrow(/restricted to shrincsnet/);
  });

  it("parses AWS Lambda LastModified and ISO-8601 timestamps", () => {
    expect(parseTimestampMs("2026-12-16T01:21:21.000+0000")).toBe(Date.parse("2026-12-16T01:21:21.000Z"));
    expect(parseTimestampMs("2026-12-16T01:21:21Z")).toBe(Date.parse("2026-12-16T01:21:21.000Z"));
    expect(() => parseTimestampMs("not-a-date")).toThrow(/invalid timestamp/);
  });

  it("selects only non-draft open PRs whose latest shrincs-gate run failed before cutoff", () => {
    const cutoff = parseTimestampMs("2026-12-16T01:21:21.000+0000");
    const prs: OpenPrSummary[] = [
      // Pre-deploy failure: selected
      {
        number: 41536,
        headRefName: "t/TASK-046050/055741",
        body: "body A",
        statusCheckRollup: [{ name: "shrincs-gate", conclusion: "FAILURE", completedAt: "2026-12-16T01:20:38Z" }],
      },
      // Failed before cutoff, then succeeded after cutoff: NOT selected
      {
        number: 41500,
        headRefName: "t/TASK-046010/055700",
        body: "body B",
        statusCheckRollup: [
          { name: "shrincs-gate", conclusion: "FAILURE", completedAt: "2026-12-16T01:15:00Z" },
          { name: "shrincs-gate", conclusion: "SUCCESS", completedAt: "2026-12-16T01:22:00Z" },
        ],
      },
      // Failed after cutoff: NOT selected
      {
        number: 41565,
        headRefName: "t/TASK-046088/055803",
        body: "body C",
        statusCheckRollup: [{ name: "shrincs-gate", conclusion: "FAILURE", completedAt: "2026-12-16T01:24:09Z" }],
      },
      // Draft PR: NOT selected
      {
        number: 41400,
        headRefName: "t/TASK-046005/055600",
        body: "draft",
        isDraft: true,
        statusCheckRollup: [{ name: "shrincs-gate", conclusion: "FAILURE", completedAt: "2026-12-16T01:10:00Z" }],
      },
      // Different prefix: excluded when headPrefix is set
      {
        number: 41200,
        headRefName: "t/TASK-040001/055100",
        body: "other",
        statusCheckRollup: [{ name: "shrincs-gate", conclusion: "FAILURE", completedAt: "2026-12-16T01:05:00Z" }],
      },
    ];

    const matched = selectStaleGatePrs(prs, cutoff, { headPrefix: "t/TASK-046" });
    expect(matched.map((m) => m.number)).toEqual([41536]);

    const allMatched = selectStaleGatePrs(prs, cutoff);
    expect(allMatched.map((m) => m.number)).toEqual([41200, 41536]);
  });

  it("toggles trailing whitespace reversibly without changing visible content", () => {
    expect(toggleTrailingSpace("hello")).toBe("hello ");
    expect(toggleTrailingSpace("hello ")).toBe("hello");
    expect(toggleTrailingSpace("")).toBe(" ");
  });

  it("defaults to dry-run and only PATCHes PRs when --apply is set", async () => {
    const calls: [string, string[]][] = [];
    const prs: OpenPrSummary[] = [
      {
        number: 41536,
        headRefName: "t/TASK-046050/055741",
        body: "Summary",
        statusCheckRollup: [{ name: "shrincs-gate", conclusion: "FAILURE", completedAt: "2026-12-16T01:20:38Z" }],
      },
    ];
    const run = (cmd: string, args: string[]): string => {
      calls.push([cmd, args]);
      if (cmd === "aws") return "2026-12-16T01:21:21.000+0000\n";
      if (cmd === "gh" && args[0] === "pr") return JSON.stringify(prs);
      return "{}";
    };
    const logs: string[] = [];

    const dry = await runRecheck(parseArgs(["--head-prefix", "t/TASK-046"]), {
      run,
      sleep: async () => {},
      log: (l) => logs.push(l),
    });
    expect(dry.candidates).toHaveLength(1);
    expect(dry.triggered).toBe(0);
    expect(calls.filter(([, a]) => a.includes("PATCH"))).toHaveLength(0);

    const applied = await runRecheck(parseArgs(["--head-prefix", "t/TASK-046", "--apply", "--delay-ms", "0"]), {
      run,
      sleep: async () => {},
      log: (l) => logs.push(l),
    });
    expect(applied.triggered).toBe(1);
    expect(applied.failed).toEqual([]);
    const patchCalls = calls.filter(([, a]) => a.includes("PATCH"));
    expect(patchCalls).toHaveLength(1);
    expect(patchCalls[0]?.[1]).toEqual([
      "api", "--method", "PATCH", "repos/shrincsnet/shrincs.review/pulls/41536", "-f", "body=Summary ",
    ]);
  });
});
