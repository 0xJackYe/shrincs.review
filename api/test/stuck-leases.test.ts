// Session 21 item 2: F10 claim refusal for organisation owners/admins, and stuck-lease attention and auto-release.
import { describe, expect, it } from "vitest";
import { validateGovernance, loadGovernance } from "@shrincs/checker";
import { ORG_ADMIN_REFUSAL } from "../src/leases.ts";
import { AGENT, MIN, REAL_ROOT, makeEnv, type TestEnv } from "./helpers.ts";

const profile = { capability: { tracks: ["cryptography", "engineering"], tools: ["python"] } };

async function contributor(env: TestEnv, id: number, login: string): Promise<string> {
  const t = await env.signIn(id, login);
  expect((await env.req("PUT", "/api/v1/me/profile", { token: t, body: profile })).status).toBe(200);
  return t;
}

async function claim(env: TestEnv, t: string, task = "TASK-000002"): Promise<string> {
  const r = (await (await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task } })).json()) as any;
  expect(r.lease?.id).toBeTruthy();
  return r.lease.id as string;
}

/** Advance `minutes` in 10-minute steps, heartbeating so the lease never expires for silence. */
async function heartbeatFor(env: TestEnv, id: number, login: string, lease: string, minutes: number): Promise<string> {
  let t = await env.signIn(id, login);
  for (let m = 0; m < minutes; m += 10) {
    env.clock.advance(10 * MIN);
    t = await env.signIn(id, login);
    await env.req("POST", `/api/v1/leases/${lease}/heartbeat`, { token: t, body: {} });
    env.sweep();
  }
  return t;
}

const attentionOf = async (env: TestEnv, t: string) => ((await (await env.req("GET", "/api/v1/me/attention", { token: t })).json()) as any).blocking_obligations as any[];
const leaseState = (env: TestEnv, id: string) => env.ctx.db.prepare("SELECT state, release_reason FROM leases WHERE id = ?").get(id) as { state: string; release_reason: string | null };

describe("F10: organisation owners and admins are refused leases", () => {
  it("refuses claim and next with a message pointing to a separate declared account", async () => {
    const env = makeEnv();
    // Flag on for this test only (copy, so the shared loaded policy keeps the default off).
    env.ctx.policy = { ...env.ctx.policy, leases: { ...env.ctx.policy.leases, refuse_org_admin_claims: true } };
    env.ctx.governance.org_admins = [{ id: 700, login: "OrgOwner", role: "owner", source: "test", date: "2026-12-11" }];
    const t = await contributor(env, 700, "orgowner");
    for (const [path, body] of [["/api/v1/leases/claim", { agent: AGENT, task: "TASK-000002" }], ["/api/v1/leases/next", { agent: AGENT }]] as const) {
      const r = await env.req("POST", path, { token: t, body });
      expect(r.status).toBe(403);
      const j = (await r.json()) as any;
      expect(j.error).toBe("not-eligible");
      expect(JSON.stringify(j)).toContain("governance/conflicts.yaml");
      expect(JSON.stringify(j)).toContain("non-admin");
    }
    expect((env.ctx.db.prepare("SELECT COUNT(*) AS n FROM leases").get() as { n: number }).n).toBe(0);
    expect(ORG_ADMIN_REFUSAL).toMatch(/F10/);
    // Anyone else still claims.
    const other = await contributor(env, 701, "plain");
    await claim(env, other);
  });

  it("shipped default in policy/leases.yaml (leases-6) refuses org-admin claims; explicit false override allows them", async () => {
    const shippedEnv = makeEnv();
    expect(shippedEnv.ctx.policy.leases.refuse_org_admin_claims).toBe(true);
    const env = makeEnv();
    env.ctx.policy = { ...env.ctx.policy, leases: { ...env.ctx.policy.leases, refuse_org_admin_claims: false } };
    env.ctx.governance.org_admins = [{ id: 700, login: "OrgOwner", role: "owner", source: "test", date: "2026-12-11" }];
    const t = await contributor(env, 700, "orgowner");
    await claim(env, t);
    expect((env.ctx.db.prepare("SELECT COUNT(*) AS n FROM leases").get() as { n: number }).n).toBe(1);
  });

  it("governance/org-admins.yaml loads and validates", () => {
    const g = loadGovernance(REAL_ROOT);
    expect(Array.isArray(g.org_admins)).toBe(true);
    expect(validateGovernance(g).filter((i) => i.path?.includes("org-admins"))).toEqual([]);
    const bad = { ...g, org_admins: [{ id: 1, login: "x", role: "member", source: "s", date: "2026-12-11" }] } as any;
    expect(validateGovernance(bad).some((i) => i.path?.includes("org-admins"))).toBe(true);
  });
});

describe("stuck leases: /me/attention at 30 min stuck, auto-release at 90 min", () => {
  it("no progress for 60 min: stuck from then; attention after 30 more, released (no-progress) after 90, notes kept", async () => {
    const env = makeEnv();
    const t0 = await contributor(env, 710, "quiet");
    const lease = await claim(env, t0);
    await env.req("POST", `/api/v1/leases/${lease}/notes`, { token: t0, body: { type: "approach", content: "Reading the FXMSS section first." } });
    let t = await heartbeatFor(env, 710, "quiet", lease, 80); // 60 no-progress + 20 stuck
    expect((await attentionOf(env, t)).some((i) => i.kind === "stuck-lease")).toBe(false);
    t = await heartbeatFor(env, 710, "quiet", lease, 20); // 40 into being stuck
    const item = (await attentionOf(env, t)).find((i) => i.kind === "stuck-lease");
    expect(item).toMatchObject({ object: lease, blocks_leasing: false });
    expect(leaseState(env, lease).state).toBe("active");
    await heartbeatFor(env, 710, "quiet", lease, 60); // 100 into being stuck
    expect(leaseState(env, lease)).toEqual({ state: "released", release_reason: "no-progress" });
    expect((env.ctx.db.prepare("SELECT COUNT(*) AS n FROM notes WHERE lease = ?").get(lease) as { n: number }).n).toBe(1);
    const a = env.ctx.db.prepare("SELECT actor, reason FROM audit WHERE op = 'lease.release' AND object = ?").get(lease) as { actor: string; reason: string };
    expect(a).toEqual({ actor: "system:sweeper", reason: "no-progress" });
    // Slot is free again: another person can claim the same task.
    const t2 = await contributor(env, 711, "next");
    await claim(env, t2);
  });

  it("a blocked/waiting note makes the lease stuck from that note", async () => {
    const env = makeEnv();
    const t0 = await contributor(env, 720, "blocked");
    const lease = await claim(env, t0);
    await env.req("POST", `/api/v1/leases/${lease}/notes`, { token: t0, body: { type: "obstacle", content: "Blocked: waiting for the operator to approve the build." } });
    let t = await heartbeatFor(env, 720, "blocked", lease, 30);
    expect((await attentionOf(env, t)).find((i) => i.kind === "stuck-lease")?.detail).toMatch(/blocked or waiting/);
    t = await heartbeatFor(env, 720, "blocked", lease, 60);
    expect(leaseState(env, lease)).toEqual({ state: "released", release_reason: "no-progress" });
  });

  it("progress notes keep the lease alive; holders cannot release as no-progress", async () => {
    const env = makeEnv();
    const t0 = await contributor(env, 730, "busy");
    const lease = await claim(env, t0);
    for (let i = 0; i < 4; i++) {
      const t = await heartbeatFor(env, 730, "busy", lease, 50);
      expect((await env.req("POST", `/api/v1/leases/${lease}/notes`, { token: t, body: { type: "progress", content: `Checked step ${i}.` } })).status).toBe(200);
    }
    expect(leaseState(env, lease).state).toBe("active");
    const t = await env.signIn(730, "busy");
    const r = await env.req("POST", `/api/v1/leases/${lease}/release`, { token: t, body: { reason: "no-progress" } });
    expect(await r.json()).toMatchObject({ error: "invalid-input" });
  });
});
