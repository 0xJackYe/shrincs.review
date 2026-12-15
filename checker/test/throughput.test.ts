import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { loadGovernance, loadPolicy, profileFloor, resolveThroughput, throughputGrant, validateThroughput, type GovernanceRoster, type Policy } from "../src/index.ts";

const ROOT = resolve(import.meta.dirname, "..", "..");
const POLICY = loadPolicy(ROOT);

const roster = (throughput: unknown[]): GovernanceRoster => ({ maintainers: [], badges: [], exceptions: [], conflicts: [], throughput: throughput as GovernanceRoster["throughput"] });
const entry = (over: Record<string, unknown> = {}) => ({ id: 42, login: "pat", profile: "partner", reason: "partner lab", granted_by: "Rob1Ham", granted_at: "2026-12-10", expires: "2027-03-10", ...over });
const rules = (policy: Policy, g: GovernanceRoster) => validateThroughput(policy, g).map((i) => i.rule);
const withProfiles = (profiles: Record<string, unknown>): Policy => ({ ...POLICY, throughput: { version: "throughput-test", profiles } as Policy["throughput"] });

describe("throughput validation (rules throughput.*)", () => {
  it("the repository's policy and governance files are valid", () => {
    expect(validateThroughput(POLICY, loadGovernance(ROOT))).toEqual([]);
    expect(validateThroughput(POLICY, roster([entry()]))).toEqual([]);
  });

  it("rejects unknown profiles, missing expiry, duplicate IDs and bad terms", () => {
    expect(rules(POLICY, roster([entry({ profile: "vip" })]))).toEqual(["throughput.unknown-profile"]);
    const { expires: _e, ...noExpiry } = entry();
    expect(rules(POLICY, roster([noExpiry]))).toEqual(["schema.required"]);
    expect(rules(POLICY, roster([entry(), entry({ reason: "again" })]))).toEqual(["throughput.duplicate-id"]);
    expect(rules(POLICY, roster([entry({ expires: "2026-12-10" })]))).toEqual(["throughput.expiry"]);
    expect(rules(POLICY, roster([entry({ expires: "2028-01-01" })]))).toEqual(["throughput.expiry"]);
    expect(rules(POLICY, roster([entry({ extra: 1 })]))).toEqual(["schema.unknown-field"]);
    expect(rules(POLICY, roster([entry({ login: undefined })]))).toEqual([]); // login is optional
  });

  it("rejects profile values below the most generous T1-T3/E default, slower intervals and unknown limits", () => {
    const floor = profileFloor(POLICY);
    expect(floor.open_prs).toBe(Math.max(...["T1", "T2", "T3", "E"].map((t) => POLICY.tiers.tiers[t]!.open_prs)));
    expect(floor.follow_ups_per_window).toBe(500);
    expect(POLICY.throughput.version).toBe("throughput-8");
    expect(POLICY.throughput.profiles).toMatchObject({
      partner: { follow_ups_per_window: 1000 },
      backlog: { follow_ups_per_window: 1000 },
      "high-volume": { follow_ups_per_window: 2000 },
      "leases-20": { leases: 20 },
      unrestricted: { follow_ups_per_window: 50000 },
    });
    expect(rules(withProfiles({ p: { open_prs: floor.open_prs } }), roster([]))).toEqual([]);
    expect(rules(withProfiles({ p: { open_prs: floor.open_prs! - 1 } }), roster([]))).toEqual(["throughput.below-default"]);
    expect(rules(withProfiles({ p: { follow_ups_per_window: floor.follow_ups_per_window } }), roster([]))).toEqual([]);
    expect(rules(withProfiles({ p: { follow_ups_per_window: floor.follow_ups_per_window! - 1 } }), roster([]))).toEqual(["throughput.below-default"]);
    expect(rules(withProfiles({ p: { submissions_per_day: 5 } }), roster([]))).toEqual(["throughput.below-default"]); // T1 default but below T3's
    expect(rules(withProfiles({ p: { next_task_min_interval_seconds: Number(POLICY.rates.next_task_min_interval_seconds) + 1 } }), roster([]))).toEqual(["throughput.below-default"]);
    expect(rules(withProfiles({ p: { next_task_min_interval_seconds: 0 } }), roster([]))).toEqual(["throughput.policy-shape"]);
    expect(rules(withProfiles({ p: { leases: floor.leases! } }), roster([]))).toEqual([]);
    expect(rules(withProfiles({ p: { leases: floor.leases! - 1 } }), roster([]))).toEqual(["throughput.below-default"]);
    expect(rules(withProfiles({ p: { quorum: 1 } }), roster([]))).toEqual(["throughput.unknown-limit"]);
    expect(rules(withProfiles({ P: {} }), roster([]))).toEqual(["throughput.policy-shape"]);
  });
});

describe("throughput resolution", () => {
  it("a missing key is the tier default; profile values only ever raise", () => {
    const pol = withProfiles({ p: { open_prs: 300 } });
    const r = resolveThroughput(pol, "T2", "p");
    const d = resolveThroughput(pol, "T2", null);
    expect(r.open_prs).toBe(300);
    expect({ ...r, open_prs: 0 }).toEqual({ ...d, open_prs: 0 });
    const low = withProfiles({ low: { open_prs: 1, pushes_per_hour: 1, heartbeat_min_interval_seconds: 9999 } });
    expect(resolveThroughput(low, "T3", "low")).toEqual(resolveThroughput(low, "T3", null));
    expect(resolveThroughput(POLICY, "M", "partner").submissions_per_day).toBeNull(); // unlimited stays unlimited
    expect(resolveThroughput(POLICY, "T0", "partner")).toEqual(resolveThroughput(POLICY, "T0", null));
    const l20 = resolveThroughput(POLICY, "T3", "leases-20");
    const t3 = resolveThroughput(POLICY, "T3", null);
    expect(l20).toEqual({ ...t3, leases: 20 });
    expect(throughputGrant(loadGovernance(ROOT), 265734969, new Date("2026-12-15T15:30:00Z"))).toMatchObject({
      active: true,
      grant: { id: 265734969, login: "Sikloon-btc", profile: "leases-20" },
    });
  });

  it("active from granted_at up to, not including, the expires day (UTC)", () => {
    const g = roster([entry({ granted_at: "2026-12-10", expires: "2026-12-20" })]);
    expect(throughputGrant(g, 42, new Date("2026-12-09T23:59:59Z"))).toBeNull();
    expect(throughputGrant(g, 42, new Date("2026-12-10T00:00:00Z"))?.active).toBe(true);
    expect(throughputGrant(g, 42, new Date("2026-12-19T23:59:59Z"))?.active).toBe(true);
    expect(throughputGrant(g, 42, new Date("2026-12-20T00:00:00Z"))?.active).toBe(false);
    expect(throughputGrant(g, 7, new Date("2026-12-15T00:00:00Z"))).toBeNull();
  });
});
