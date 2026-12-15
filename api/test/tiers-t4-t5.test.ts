import { describe, expect, it } from "vitest";
import { loadGovernance, resolveThroughput } from "@shrincs/checker";
import { control } from "../src/ops.ts";
import { computeTier, effectiveTier, isMaintainer, limits, limitsKey, refreshTier, requirePerson, tierSource } from "../src/people.ts";
import { SCHNITZEL_ID, isSchnitzel } from "../src/throughput.ts";
import { MIN, POLICY, REAL_ROOT, makeEnv } from "./helpers.ts";

describe("earned high-throughput tiers T4 and T5 (tiers-7)", () => {
  const baseInputs = (over: Record<string, number | boolean> = {}): Record<string, number | boolean> => ({
    accepted_outputs: 10,
    accepted_distinct_days: 2,
    reversal_last_30d: true, // historical points-policy re-settlements must not block T4/T5 when quality metrics pass
    matched_reviews: 10,
    matched_distinct_days: 2,
    match_rate: 0.85,
    independence_violations: 0,
    centipoints: 3000,
    findings_refuted: 0,
    findings_accepted: 5,
    ...over,
  });

  it("promotes high-accuracy contributors to T4 and T5 via review or hybrid volume while rejecting spam and negative-point accounts", () => {
    const env = makeEnv();

    // T4 via primary review volume (50+ matched reviews, >=85% match rate, >=25 pts, >=75% finding precision)
    expect(computeTier(env.ctx, true, baseInputs({ matched_reviews: 55, match_rate: 0.86, centipoints: 3200 }))).toBe("T4");

    // T4 via hybrid volume (25+ matched reviews AND 50+ accepted outputs)
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({ matched_reviews: 38, matched_distinct_days: 4, accepted_outputs: 67, accepted_distinct_days: 2, match_rate: 0.884, centipoints: 21761 }),
      ),
    ).toBe("T4");

    // T5 via primary review volume (150+ matched reviews across 3+ days, >=90% match rate, >=100 pts, >=85% finding precision)
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({ matched_reviews: 163, matched_distinct_days: 3, match_rate: 0.926, findings_accepted: 13, findings_refuted: 2, centipoints: 14886 }),
      ),
    ).toBe("T5");

    // T5 via hybrid volume (40+ matched reviews AND 150+ accepted outputs across 3+ days)
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({
          matched_reviews: 41,
          matched_distinct_days: 3,
          accepted_outputs: 254,
          accepted_distinct_days: 2,
          match_rate: 0.911,
          findings_accepted: 230,
          findings_refuted: 18,
          centipoints: 37087,
        }),
      ),
    ).toBe("T5");

    // Spam / negative-point guard: high volume with negative points or poor finding precision stays T3
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({ matched_reviews: 133, accepted_outputs: 239, match_rate: 0.858, findings_accepted: 182, findings_refuted: 168, centipoints: -9547 }),
      ),
    ).toBe("T3");
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({ matched_reviews: 95, accepted_outputs: 94, match_rate: 0.922, findings_accepted: 53, findings_refuted: 75, centipoints: 5000 }),
      ),
    ).toBe("T3");

    // Small-sample finding refutation guard (<5 decided findings: >1 refutation blocks T4; >0 blocks T5)
    expect(computeTier(env.ctx, true, baseInputs({ matched_reviews: 60, findings_accepted: 2, findings_refuted: 2, centipoints: 5000 }))).toBe("T3");
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({ matched_reviews: 160, matched_distinct_days: 3, match_rate: 0.92, findings_accepted: 3, findings_refuted: 1, centipoints: 15000 }),
      ),
    ).toBe("T4");

    // Independence violation blocks T3, T4, and T5
    expect(
      computeTier(
        env.ctx,
        true,
        baseInputs({ matched_reviews: 200, matched_distinct_days: 4, match_rate: 0.95, reversal_last_30d: false, independence_violations: 1, centipoints: 20000 }),
      ),
    ).toBe("T2");
  });

  it("scales concurrent leases, open PRs, and API rate limits at T4 and T5, and supports admin cap on T4/T5", async () => {
    const env = makeEnv();
    await env.signIn(8104, "tier4-op");
    await env.signIn(8105, "tier5-op");
    env.ctx.governance.exceptions = [
      { id: 8104, login: "tier4-op", tier: "T4", reason: "test", issue: 1, granted_by: "Rob1Ham", granted_at: "2026-12-01", expires: "2027-03-01" },
      { id: 8105, login: "tier5-op", tier: "T5", reason: "test", issue: 2, granted_by: "Rob1Ham", granted_at: "2026-12-01", expires: "2027-03-01" },
    ];
    refreshTier(env.ctx, 8104);
    refreshTier(env.ctx, 8105);

    const l4 = limits(env.ctx, requirePerson(env.ctx, 8104));
    expect(l4.leases).toBe(50);
    expect(l4.open_prs).toBe(600);
    expect(l4.submissions_per_day).toBe(600);
    expect(l4.throughput.limits).toMatchObject({
      leases: 50,
      open_prs: 600,
      contributor_mutations_per_minute: 180,
      next_task_min_interval_seconds: 2,
      heartbeat_min_interval_seconds: 60,
      job_quota_per_day: 25,
      follow_ups_per_window: 2000,
    });

    const l5 = limits(env.ctx, requirePerson(env.ctx, 8105));
    expect(l5.leases).toBe(200);
    expect(l5.open_prs).toBe(2000);
    expect(l5.submissions_per_day).toBe(2000);
    expect(l5.throughput.limits).toMatchObject({
      leases: 200,
      open_prs: 2000,
      contributor_mutations_per_minute: 600,
      next_task_min_interval_seconds: 1,
      heartbeat_min_interval_seconds: 30,
      job_quota_per_day: 100,
      follow_ups_per_window: 10000,
    });

    // Admin tier cap control accepts T4 and T5
    expect(control(env.ctx, "operator:ssm", { action: "cap", scope: "tier:T4", leases: 30, reason: "test tier cap" }, "req-t4")).toEqual({
      action: "cap",
      scope: "tier:T4",
      leases: 30,
    });
    expect(limits(env.ctx, requirePerson(env.ctx, 8104)).leases).toBe(30);
    control(env.ctx, "operator:ssm", { action: "uncap", scope: "tier:T4", reason: "clear test tier cap" }, "req-t4-u");
    expect(limits(env.ctx, requirePerson(env.ctx, 8104)).leases).toBe(50);
  });

  it("treats T1+ eligibility exceptions as a floor rather than a ceiling when computed tier advances", async () => {
    const env = makeEnv();
    await env.signIn(8201, "early-excepted", { ageDays: 10, contributions: 0 });
    env.ctx.governance.exceptions = [
      { id: 8201, login: "early-excepted", tier: "T1", reason: "new account", issue: 99, granted_by: "Rob1Ham", granted_at: "2026-12-01", expires: "2027-03-01" },
    ];
    refreshTier(env.ctx, 8201);
    expect(requirePerson(env.ctx, 8201).tier).toBe("T1");
    expect(tierSource(env.ctx, requirePerson(env.ctx, 8201))).toBe("exception");

    // Once the account ages in (or under open entry bar) and earns T4 reviews, the T1 exception does not hold it back
    env.ctx.db.prepare("UPDATE people SET created_at = '2020-01-01T00:00:00Z' WHERE id = 8201").run();
    for (let i = 1; i <= 55; i++) {
      const day = i <= 25 ? "2026-12-08T12:00:00Z" : "2026-12-09T12:00:00Z";
      env.ctx.db.prepare("INSERT INTO review_history (reviewer, author, subject, matched, violation, at, source) VALUES (8201, 9999, ?, 1, 0, ?, 'test')").run(`FND-9${i}`, day);
    }
    env.ctx.db.prepare("INSERT INTO ledger (person, centipoints, event, subject, policy_version, at) VALUES (8201, 3500, 'finding-accepted', 'FND-8201', 'points-10', '2026-12-09T12:00:00Z')").run();
    refreshTier(env.ctx, 8201);
    const promoted = requirePerson(env.ctx, 8201);
    expect(promoted.tier).toBe("T4");
    expect(tierSource(env.ctx, promoted)).toBe("computed");
    expect(limits(env.ctx, promoted).leases).toBe(50);
  });

  it("preserves all existing permissions and limits for maintainers, Schnitzel, badge holders, and profile holders", async () => {
    const env = makeEnv();
    env.clock.advance(5 * 24 * 60 * MIN); // 2026-12-15T12:00Z
    const realGov = loadGovernance(REAL_ROOT);
    env.ctx.governance = structuredClone(realGov);

    // 1. Schnitzel (750999): keeps unrestricted profile (5000 leases, 10000 open PRs, 100000 submissions/day) and all exemptions even at T4/T5
    await env.signIn(SCHNITZEL_ID, "Schnitzel");
    for (let i = 1; i <= 60; i++) {
      const day = i <= 30 ? "2026-12-13T12:00:00Z" : "2026-12-14T12:00:00Z";
      env.ctx.db.prepare("INSERT INTO review_history (reviewer, author, subject, matched, violation, at, source) VALUES (?, 9999, ?, 1, 0, ?, 'test')").run(SCHNITZEL_ID, `FND-S${i}`, day);
    }
    env.ctx.db.prepare("INSERT INTO ledger (person, centipoints, event, subject, policy_version, at) VALUES (?, 500000, 'finding-accepted', 'FND-S0', 'points-10', '2026-12-14T12:00:00Z')").run(SCHNITZEL_ID);
    refreshTier(env.ctx, SCHNITZEL_ID);
    const schnitzel = requirePerson(env.ctx, SCHNITZEL_ID);
    expect(schnitzel.tier).toBe("T4");
    expect(isSchnitzel(SCHNITZEL_ID, env.ctx)).toBe(true);
    const sLim = limits(env.ctx, schnitzel);
    expect(sLim.leases).toBe(5000);
    expect(sLim.open_prs).toBe(10000);
    expect(sLim.submissions_per_day).toBe(100000);
    expect(sLim.lease_penalty).toBe(false);
    expect(sLim.throughput.profile?.name).toBe("unrestricted");
    expect(sLim.throughput.limits).toEqual(resolveThroughput(POLICY, "T4", "unrestricted"));

    // 2. Maintainers (Rob1Ham, portlandhodl, nhamilton1): keep maintainer role, unlimited submissions_per_day (null), M limitsKey, and >=T3 effectiveTier
    for (const m of realGov.maintainers) {
      await env.signIn(m.id, m.login);
      refreshTier(env.ctx, m.id);
      const row = requirePerson(env.ctx, m.id);
      expect(isMaintainer(env.ctx, m.id)).toBe(true);
      expect(tierSource(env.ctx, row)).toBe("maintainer");
      expect(limitsKey(env.ctx, row)).toBe("M");
      expect(["T3", "T4", "T5"]).toContain(effectiveTier(env.ctx, row));
      const mLim = limits(env.ctx, row);
      expect(mLim.submissions_per_day).toBeNull();
      expect(mLim.leases).toBe(250);
      expect(mLim.open_prs).toBe(2500);
      expect(mLim.throughput.limits.contributor_mutations_per_minute).toBe(600);
      expect(mLim.throughput.limits.next_task_min_interval_seconds).toBe(1);
      expect(mLim.throughput.limits.heartbeat_min_interval_seconds).toBe(30);
    }

    // 3. Non-maintainer Expert Badge holder: gets E at T1-T3, and gets T4/T5 limits (never capped down to E's 12) when promoted to T4
    await env.signIn(8301, "expert-t4");
    env.ctx.governance.badges.push({ id: 8301, login: "expert-t4", path: 4, reason: "crypto", granted_by: "Rob1Ham", date: "2026-12-12" });
    expect(limitsKey(env.ctx, requirePerson(env.ctx, 8301))).toBe("E");
    env.ctx.governance.exceptions.push({ id: 8301, login: "expert-t4", tier: "T4", reason: "test", issue: 3, granted_by: "Rob1Ham", granted_at: "2026-12-12", expires: "2027-03-12" });
    refreshTier(env.ctx, 8301);
    expect(limitsKey(env.ctx, requirePerson(env.ctx, 8301))).toBe("T4");
    expect(limits(env.ctx, requirePerson(env.ctx, 8301)).leases).toBe(50);

    // 4. High-volume profile holder (modl21, 50266466): at T4 gets max of T4 and high-volume on every limit (50 leases from T4, 1000 open PRs from high-volume)
    await env.signIn(50266466, "modl21");
    env.ctx.governance.exceptions.push({ id: 50266466, login: "modl21", tier: "T4", reason: "test", issue: 4, granted_by: "Rob1Ham", granted_at: "2026-12-12", expires: "2027-03-12" });
    refreshTier(env.ctx, 50266466);
    const hvLim = limits(env.ctx, requirePerson(env.ctx, 50266466));
    expect(hvLim.leases).toBe(50);
    expect(hvLim.open_prs).toBe(1000);
  });
});
