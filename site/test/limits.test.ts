// The status page's limits tables (site/src/lib/limits.ts): tiers as rows, limits as columns, and never raw JSON
// (UX audit item 6).
import { describe, expect, it } from "vitest";
import { humanize, limitsView, tierLabel } from "../src/lib/limits.ts";

// The shape the task API sends (rust-api/src/snapshot.rs): the tiers of policy/tiers.yaml, the rates and the lease rules.
const API = {
  tiers: {
    T0: { leases: 0, open_prs: 0, submissions_per_day: 0 },
    T2: { leases: 6, open_prs: 10, submissions_per_day: 20, accepted_outputs: 3 },
    M: { leases: 10, open_prs: 20, submissions_per_day: null },
    E: { leases: 6, open_prs: 10, submissions_per_day: 20 },
  },
  rates: { version: "rates-4", public_reads_per_minute: 120, backoff: { first_seconds: 30, jitter: true }, windows: [60, 365] },
  leases: { ttl_hours: { "area-review": 24, reproduce: 12 }, max_extensions: 4, hoarding: { cooldown_hours: 2 } },
};

/** Every string a view would print: none of them may look like JSON or a stringified object. */
function noJson(view: ReturnType<typeof limitsView>) {
  const shown = [...(view.tiers?.rows.flatMap((r) => [r.label, ...r.cells]) ?? []), ...(view.tiers?.columns.map((c) => c.label) ?? []), ...view.groups.flatMap((g) => [g.title, ...g.rows.flatMap((r) => [r.key, r.value])])];
  expect(shown.length).toBeGreaterThan(0);
  for (const s of shown) expect(s).not.toMatch(/[{}"]|\[object/);
}

describe("limitsView", () => {
  it("turns the API's tiers into one table: tiers as rows in tier order, limits as columns", () => {
    const { tiers } = limitsView(API);
    expect(tiers).not.toBeNull();
    expect(tiers!.columns).toEqual([
      { key: "leases", label: "Concurrent leases" },
      { key: "open_prs", label: "Open pull requests" },
      { key: "submissions_per_day", label: "Submissions per UTC day" },
      { key: "accepted_outputs", label: "Accepted outputs" },
    ]);
    expect(tiers!.rows.map((r) => r.tier)).toEqual(["T0", "T2", "E", "M"]);
    expect(tiers!.rows.map((r) => r.label)).toEqual(["T0", "T2", "Expert badge", "Maintainer"]);
    expect(tiers!.rows[1]!.cells).toEqual(["6", "10", "20", "3"]);
  });

  it("says 'no cap' for a null limit and 'not set' for a limit a tier does not have", () => {
    const { tiers } = limitsView(API);
    const m = tiers!.rows.find((r) => r.tier === "M")!;
    expect(m.cells).toEqual(["10", "20", "no cap", "not set"]);
  });

  it("pivots flat keys such as T1_leases into the same table", () => {
    const { tiers, groups } = limitsView({ T1_leases: 2, T2_leases: 4, T3_leases: 6 });
    expect(tiers!.columns).toEqual([{ key: "leases", label: "Concurrent leases" }]);
    expect(tiers!.rows).toEqual([
      { tier: "T1", label: "T1", cells: ["2"] },
      { tier: "T2", label: "T2", cells: ["4"] },
      { tier: "T3", label: "T3", cells: ["6"] },
    ]);
    expect(groups).toEqual([]);
  });

  it("flattens every other group into key and value rows, nested keys dotted", () => {
    const { groups } = limitsView(API);
    expect(groups.map((g) => [g.key, g.title])).toEqual([["rates", "Rate limits"], ["leases", "Lease rules"]]);
    expect(groups[0]!.rows).toEqual([
      { key: "version", value: "rates-4" },
      { key: "public_reads_per_minute", value: "120" },
      { key: "backoff.first_seconds", value: "30" },
      { key: "backoff.jitter", value: "yes" },
      { key: "windows", value: "60, 365" },
    ]);
    expect(groups[1]!.rows).toEqual([
      { key: "ttl_hours.area-review", value: "24" },
      { key: "ttl_hours.reproduce", value: "12" },
      { key: "max_extensions", value: "4" },
      { key: "hoarding.cooldown_hours", value: "2" },
    ]);
  });

  it("puts loose scalar keys in one group and never prints an object", () => {
    const view = limitsView({ queue_depth: 12, paused: false, nothing: null, list: [{ a: 1 }, { b: null }] });
    expect(view.tiers).toBeNull();
    expect(view.groups).toEqual([{ key: "general", title: "Other limits", rows: [
      { key: "queue_depth", value: "12" },
      { key: "paused", value: "no" },
      { key: "nothing", value: "none" },
      { key: "list", value: "a: 1, b: none" },
    ] }]);
    noJson(view);
    noJson(limitsView(API));
  });

  it("is empty for an empty or missing object", () => {
    expect(limitsView({})).toEqual({ tiers: null, groups: [] });
    expect(limitsView(null)).toEqual({ tiers: null, groups: [] });
    expect(limitsView(undefined)).toEqual({ tiers: null, groups: [] });
  });
});

describe("labels", () => {
  it("humanize: underscores and hyphens to spaces, first letter upper case", () => {
    expect(humanize("no_reversal_days")).toBe("No reversal days");
    expect(humanize("area-review")).toBe("Area review");
  });
  it("tierLabel names the two tiers that are not T-numbers", () => {
    expect(tierLabel("E")).toBe("Expert badge");
    expect(tierLabel("M")).toBe("Maintainer");
    expect(tierLabel("T1")).toBe("T1");
  });
});
