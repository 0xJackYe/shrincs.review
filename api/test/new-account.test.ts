// New accounts (policy/tiers.yaml tiers-6, owner decision 2026-12-14): no entry requirement, and a T1 account younger
// than `new_account.under_days` may take `lease_total` leases in all until promotion or a maintainer's extension.
import { describe, expect, it } from "vitest";
import { loadPolicy, type Tier } from "@shrincs/checker";
import { newAccountAllowance, refreshTier, requirePerson } from "../src/people.ts";
import { AGENT, MIN, POLICY, REAL_ROOT, makeEnv, type TestEnv } from "./helpers.ts";

const capability = { capability: { tracks: ["cryptography", "engineering"], tools: ["python"] } };
const shipped = loadPolicy(REAL_ROOT).tiers as unknown as { version: string; entry_bar: { account_age_days: number }; new_account: { under_days: number; lease_total: number } };

function open(total: number) {
  const policy = structuredClone(POLICY);
  (policy.tiers as unknown as { entry_bar: { account_age_days: number } }).entry_bar.account_age_days = 0;
  (policy.tiers as { new_account?: unknown }).new_account = { under_days: 90, lease_total: total };
  return policy;
}

async function join(env: TestEnv, id: number, login: string, ageDays: number): Promise<string> {
  const t = await env.signIn(id, login, { ageDays });
  await env.req("PUT", "/api/v1/me/profile", { token: t, body: capability });
  return t;
}

const claim = (env: TestEnv, t: string) => env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "unsolicited-finding" } });

describe("new accounts", () => {
  it("the shipped policy has no entry requirement and allows a new account 20 leases", () => {
    expect(shipped.version).toBe("tiers-7");
    expect(shipped.entry_bar.account_age_days).toBe(0);
    expect(shipped.new_account).toEqual({ under_days: 90, lease_total: 20 });
  });

  it("a young account is T1 and is stopped at the allowance; an old account is not", async () => {
    const env = makeEnv({ policy: open(2) });
    env.clock.advance(16 * MIN);
    const young = await join(env, 9101, "young", 5);
    const old = await join(env, 9102, "old", 400);
    expect(requirePerson(env.ctx, 9101).tier).toBe("T1");
    expect((await claim(env, young)).status).toBe(200);
    expect((await claim(env, young)).status).toBe(200);
    expect(newAccountAllowance(env.ctx, requirePerson(env.ctx, 9101))).toEqual({ total: 2, used: 2, under_days: 90 });
    const refused = await claim(env, young);
    expect(refused.status).toBe(403);
    expect(JSON.stringify(await refused.json())).toContain("new-account-leases");
    expect(newAccountAllowance(env.ctx, requirePerson(env.ctx, 9102))).toBeUndefined();
    const firstOld = await claim(env, old);
    expect(firstOld.status).toBe(200);
    expect((await claim(env, old)).status).toBe(200);
    const firstOldId = ((await firstOld.json()) as { lease: { id: string } }).lease.id;
    expect((await env.req("POST", `/api/v1/leases/${firstOldId}/release`, { token: old, body: { reason: "already-reported" } })).status).toBe(200);
    env.clock.advance(61 * MIN);
    expect((await claim(env, old)).status).toBe(200);
  });

  it("an eligibility exception, a throughput profile or tier T2 ends the allowance", async () => {
    const env = makeEnv({ policy: open(1) });
    env.clock.advance(16 * MIN);
    const a = await join(env, 9111, "a", 5);
    const b = await join(env, 9112, "b", 5);
    const c = await join(env, 9113, "c", 5);
    for (const t of [a, b, c]) expect((await claim(env, t)).status).toBe(200);
    for (const t of [a, b, c]) expect((await claim(env, t)).status).toBe(403);
    const ex = (id: number, tier: Tier) => ({ id, login: `u${id}`, tier, reason: "test", issue: 1, granted_by: "Rob1Ham", granted_at: "2026-12-01", expires: "2999-01-01" });
    env.ctx.governance.exceptions = [ex(9111, "T1"), ex(9113, "T2")];
    refreshTier(env.ctx, 9111);
    refreshTier(env.ctx, 9113);
    env.ctx.governance.throughput = [{ id: 9112, login: "b", profile: "partner", reason: "test", granted_by: "Rob1Ham", granted_at: "2026-12-01", expires: "2027-01-01" }];
    for (const t of [a, b, c]) expect((await claim(env, t)).status).toBe(200);
  });
});
