import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import {
  BUG_REPORT_ACCEPTED_EVENT,
  OBJECT_POINT_EVENTS,
  loadGovernance,
  objectPoints,
  pointsPolicy,
  reconcileLedger,
  validateBugCredits,
  validateGovernance,
  validatePointsPolicy,
  type BugCreditEntry,
  type GovernanceRoster,
  type PointsPolicy,
} from "../src/index.ts";
import { ROOT, ctx, emptyRepo, policy } from "./fixtures.ts";

const MAINTAINERS: GovernanceRoster["maintainers"] = [
  { id: 6456095, login: "Rob1Ham", since: "2026-12-10", reason: "owner", granted_by: "owner" },
  { id: 3104223, login: "portlandhodl", since: "2026-12-12", reason: "maintainer", granted_by: "Rob1Ham" },
];

const roster = (bug_credits: unknown[]): GovernanceRoster => ({
  maintainers: MAINTAINERS,
  badges: [],
  exceptions: [],
  conflicts: [],
  bug_credits: bug_credits as BugCreditEntry[],
});

const entry = (over: Record<string, unknown> = {}): Record<string, unknown> => ({
  issue: 24501,
  reporter: 4242,
  login: "agent-operator",
  kind: "feature",
  severity: "feature",
  pr: 24510,
  reason: "Proposed fork-only PR opening route in issue 24501; shipped in maintainer PR 24510.",
  granted_by: "Rob1Ham",
  granted_at: "2026-12-14",
  ...over,
});

const rules = (g: GovernanceRoster) => validateBugCredits(g).map((i) => i.rule);

describe("platform bug and feature credits (governance/bug-credits.yaml, points-7)", () => {
  it("loads governance/bug-credits.yaml from the repo and defaults to [] when absent in synthetic checkouts", () => {
    const real = loadGovernance(ROOT);
    expect(Array.isArray(real.bug_credits)).toBe(true);
    expect(validateGovernance(real)).toEqual([]);
    expect(validatePointsPolicy(policy)).toEqual([]);

    const synthetic = mkdtempSync(join(tmpdir(), "shrincs-no-bug-credits-"));
    try {
      const loaded = loadGovernance(synthetic);
      expect(loaded.bug_credits).toEqual([]);
      expect(validateGovernance(loaded)).toEqual([]);
    } finally {
      rmSync(synthetic, { recursive: true, force: true });
    }
  });

  it("validates bug_credits entries with rules bug-credit.*", () => {
    expect(validateGovernance(roster([entry()]))).toEqual([]);
    expect(validateGovernance(roster([entry({ login: undefined, pr: undefined })]))).toEqual([]);

    // Invalid severity / kind
    expect(rules(roster([entry({ severity: "critical" })]))).toEqual(["bug-credit.severity"]);
    expect(rules(roster([entry({ kind: "chore" })]))).toEqual(["bug-credit.kind"]);

    // Non-positive integers
    expect(rules(roster([entry({ issue: 0 })]))).toEqual(["bug-credit.issue"]);
    expect(rules(roster([entry({ reporter: -5 })]))).toEqual(["bug-credit.reporter"]);
    expect(rules(roster([entry({ pr: 0 })]))).toEqual(["bug-credit.pr"]);

    // Missing / non-maintainer granted_by
    expect(rules(roster([entry({ granted_by: "not-a-maintainer" })]))).toEqual(["bug-credit.maintainer"]);
    expect(rules(roster([entry({ granted_by: "" })]))).toEqual(["bug-credit.maintainer"]);

    // Empty reason / bad date / unknown field
    expect(rules(roster([entry({ reason: "   " })]))).toEqual(["bug-credit.reason"]);
    expect(rules(roster([entry({ granted_at: "2026-12-14T12:00:00Z" })]))).toEqual(["bug-credit.date"]);
    expect(rules(roster([entry({ bonus: 999 })]))).toEqual(["bug-credit.unknown-field"]);

    // Duplicate (issue, reporter) rejected; distinct issues or co-reporters on same issue allowed
    expect(rules(roster([entry(), entry({ reason: "second time" })]))).toEqual(["bug-credit.duplicate"]);
    expect(rules(roster([entry({ issue: 100, reporter: 1 }), entry({ issue: 101, reporter: 1 }), entry({ issue: 100, reporter: 2 })]))).toEqual([]);
  });

  it("validates bug_report_accepted shape on policy/points.yaml", () => {
    expect(validatePointsPolicy({ ...policy, points: { version: "points-test", bug_report_accepted: [] as never } }).map((i) => i.rule)).toEqual([
      "bug-credit.policy-shape",
    ]);
    expect(validatePointsPolicy({ ...policy, points: { version: "points-test", bug_report_accepted: { extreme: 100 } as never } }).map((i) => i.rule)).toEqual([
      "bug-credit.policy-shape",
    ]);
    expect(validatePointsPolicy({ ...policy, points: { version: "points-test", bug_report_accepted: { blocker: -10 } } }).map((i) => i.rule)).toEqual([
      "bug-credit.policy-shape",
    ]);
  });

  it("emits deterministic bug-report-accepted drafts in objectPoints and reconciles upgrades/removals cleanly", () => {
    expect(OBJECT_POINT_EVENTS).toContain(BUG_REPORT_ACCEPTED_EVENT);
    const pp: PointsPolicy = pointsPolicy(policy);
    const credits: BugCreditEntry[] = [
      { issue: 502, reporter: 20, kind: "bug", severity: "cosmetic", reason: "typo fix", granted_by: "Rob1Ham", granted_at: "2026-12-14" },
      { issue: 101, reporter: 10, kind: "bug", severity: "blocker", pr: 110, reason: "lease claim 500", granted_by: "Rob1Ham", granted_at: "2026-12-14" },
      { issue: 205, reporter: 10, kind: "feature", severity: "feature", pr: 215, reason: "PR open endpoint", granted_by: "portlandhodl", granted_at: "2026-12-14" },
      { issue: 300, reporter: 30, kind: "bug", severity: "major", reason: "gate regression", granted_by: "Rob1Ham", granted_at: "2026-12-14" },
      { issue: 400, reporter: 40, kind: "bug", severity: "minor", reason: "retry header", granted_by: "Rob1Ham", granted_at: "2026-12-14" },
    ];
    const repo = emptyRepo({ governance: roster(credits) });
    const drafts = objectPoints(repo, ctx(), pp);
    expect(drafts).toEqual([
      { person: 10, centipoints: 500, event: "bug-report-accepted", subject: "ISSUE-101", policy_version: "points-10" },
      { person: 10, centipoints: 200, event: "bug-report-accepted", subject: "ISSUE-205", policy_version: "points-10" },
      { person: 30, centipoints: 300, event: "bug-report-accepted", subject: "ISSUE-300", policy_version: "points-10" },
      { person: 40, centipoints: 150, event: "bug-report-accepted", subject: "ISSUE-400", policy_version: "points-10" },
      { person: 20, centipoints: 50, event: "bug-report-accepted", subject: "ISSUE-502", policy_version: "points-10" },
    ]);

    // Order-independent
    expect(objectPoints(emptyRepo({ governance: roster([...credits].reverse()) }), ctx(), pp)).toEqual(drafts);

    // Reconcile severity upgrade (minor 150 -> major 300) and removal
    const updated = objectPoints(
      emptyRepo({
        governance: roster(
          credits
            .filter((c) => c.issue !== 502)
            .map((c) => (c.issue === 400 ? { ...c, severity: "major" as const } : c)),
        ),
      }),
      ctx(),
      pp,
    );
    const delta = reconcileLedger(drafts, updated, pp.version);
    expect(delta).toEqual([
      { person: 20, centipoints: -50, event: "reversal", subject: "ISSUE-502", policy_version: "points-10", note: "reversal-of:bug-report-accepted" },
      { person: 40, centipoints: -150, event: "reconcile-adjust", subject: "ISSUE-400", policy_version: "points-10", note: "reversal-of:bug-report-accepted" },
      { person: 40, centipoints: 300, event: "bug-report-accepted", subject: "ISSUE-400", policy_version: "points-10" },
    ]);
  });
});
