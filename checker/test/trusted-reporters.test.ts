import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";
import {
  activeTrustedReporter,
  bugCreditPoints,
  loadGovernance,
  loadPolicy,
  pointsPolicy,
  validateGovernance,
  type BugCreditEntry,
  type GovernanceRoster,
  type TrustedReporter,
} from "../src/index.ts";

const ROOT = resolve(import.meta.dirname, "..", "..");

describe("governance/trusted-reporters.yaml", () => {
  it("loads MrHodlX cleanly with zero governance validation errors and defaults to [] when absent", () => {
    const g = loadGovernance(ROOT);
    expect(validateGovernance(g)).toEqual([]);
    expect(g.trusted_reporters).toContainEqual(
      expect.objectContaining({
        id: 289396684,
        login: "MrHodlX",
        granted_by: "Rob1Ham",
      }),
    );

    const emptyDir = mkdtempSync(join(tmpdir(), "shrincs-no-trusted-reporters-"));
    try {
      expect(loadGovernance(emptyDir).trusted_reporters).toEqual([]);
    } finally {
      rmSync(emptyDir, { recursive: true, force: true });
    }
  });

  it("validates duplicate ids/logins, maintainer granters, date order, and 366-day term limit", () => {
    const base: GovernanceRoster = {
      maintainers: [{ id: 6456095, login: "Rob1Ham", since: "2026-12-10", reason: "owner", granted_by: "owner" }],
      badges: [],
      exceptions: [],
      conflicts: [],
      trusted_reporters: [
        { id: 289396684, login: "MrHodlX", reason: "trusted", granted_by: "Rob1Ham", granted_at: "2026-12-15", expires: "2027-03-15" },
        { id: 289396684, login: "MrHodlX", reason: "dup id", granted_by: "not-a-maintainer", granted_at: "2026-12-15", expires: "2026-12-15" },
        { id: 999999, login: "mrhodlx", reason: "dup login", granted_by: "Rob1Ham", granted_at: "2026-12-15", expires: "2028-01-01" },
      ],
    };
    const rules = validateGovernance(base).map((i) => i.rule);
    expect(rules).toContain("governance.trusted-reporter-duplicate");
    expect(rules).toContain("governance.trusted-reporter-maintainer");
    expect(rules).toContain("governance.trusted-reporter-expiry");
    expect(rules).toContain("governance.trusted-reporter-term");
  });

  it("checks activeTrustedReporter UTC half-open interval [granted_at, expires)", () => {
    const roster: Pick<GovernanceRoster, "trusted_reporters"> = {
      trusted_reporters: [
        { id: 289396684, login: "MrHodlX", reason: "trusted", granted_by: "Rob1Ham", granted_at: "2026-12-15", expires: "2027-03-15" },
      ],
    };
    expect(activeTrustedReporter(roster, 289396684, "2026-12-14")).toBeUndefined();
    expect(activeTrustedReporter(roster, 289396684, "2026-12-15")?.login).toBe("MrHodlX");
    expect(activeTrustedReporter(roster, 289396684, new Date("2027-03-14T23:59:59Z"))?.login).toBe("MrHodlX");
    expect(activeTrustedReporter(roster, 289396684, "2027-03-15")).toBeUndefined();
    expect(activeTrustedReporter(roster, 12345, "2026-12-15")).toBeUndefined();
  });

  it("waives bug_report_cap_7d for active trusted reporters while keeping the cap for others and expired grants", () => {
    const pp = pointsPolicy(loadPolicy(ROOT));
    expect(pp.bug_report_cap_7d).toBe(1000);
    const trusted: TrustedReporter[] = [
      { id: 289396684, login: "MrHodlX", reason: "trusted", granted_by: "Rob1Ham", granted_at: "2026-12-15", expires: "2027-03-15" },
    ];
    const mk = (issue: number, reporter: number, granted_at: string): BugCreditEntry => ({
      issue,
      reporter,
      kind: "bug",
      severity: "critical", // 300 cp each -> 4 entries = 1200 cp > 1000 cp cap
      reason: `Bug ${issue}`,
      granted_by: "Rob1Ham",
      granted_at,
    });

    // Active trusted reporter receives full 1200 cp (4 * 300 cp) inside a 7-day window.
    const trustedCredits = [mk(1, 289396684, "2026-12-15"), mk(2, 289396684, "2026-12-16"), mk(3, 289396684, "2026-12-17"), mk(4, 289396684, "2026-12-18")];
    const trustedDrafts = bugCreditPoints(trustedCredits, pp, trusted);
    expect(trustedDrafts.map((d) => d.centipoints)).toEqual([300, 300, 300, 300]);

    // Non-trusted reporter is still capped at 1000 cp (300 + 300 + 300 + 100).
    const regularCredits = [mk(11, 500, "2026-12-15"), mk(12, 500, "2026-12-16"), mk(13, 500, "2026-12-17"), mk(14, 500, "2026-12-18")];
    const regularDrafts = bugCreditPoints(regularCredits, pp, trusted);
    expect(regularDrafts.map((d) => d.centipoints)).toEqual([300, 300, 300, 100]);

    // Once the trusted-reporter entry expires on 2027-03-15, the 7-day cap applies again.
    const expiredCredits = [mk(21, 289396684, "2027-03-15"), mk(22, 289396684, "2027-03-16"), mk(23, 289396684, "2027-03-17"), mk(24, 289396684, "2027-03-18")];
    const expiredDrafts = bugCreditPoints(expiredCredits, pp, trusted);
    expect(expiredDrafts.map((d) => d.centipoints)).toEqual([300, 300, 300, 100]);
  });
});
