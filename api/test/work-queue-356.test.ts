// Issue 356 (work-queue policy): the stuck rule and the notes cap, blocked notes that say the opposite, which
// releases start the REQ-216 cooldown, where the cooldown applies, the claim-side review-debt count, and the
// next-task tie-break on fulfilled slots. Runs on the repository policy (policy/leases.yaml leases-5).
import { describe, expect, it } from "vitest";
import type { Tier } from "@shrincs/checker";
import { refreshTier } from "../src/people.ts";
import { AGENT, MIN, makeEnv, type TestEnv } from "./helpers.ts";

const HOUR = 60 * MIN;
const profile = { capability: { tracks: ["cryptography", "engineering"], tools: ["python"] } };

function setTier(env: TestEnv, id: number, tier: Tier): void {
  env.ctx.governance.exceptions = [...env.ctx.governance.exceptions.filter((e) => e.id !== id), { id, login: `u${id}`, tier, reason: "test", issue: 1, granted_by: "u1", granted_at: "2000-01-01", expires: "2999-01-01" }];
  refreshTier(env.ctx, id);
}

async function contributor(env: TestEnv, id: number, login: string): Promise<string> {
  const t = await env.signIn(id, login);
  expect((await env.req("PUT", "/api/v1/me/profile", { token: t, body: profile })).status).toBe(200);
  return t;
}

const leaseState = (env: TestEnv, id: string) => env.ctx.db.prepare("SELECT state, release_reason, hard_deadline FROM leases WHERE id = ?").get(id) as { state: string; release_reason: string | null; hard_deadline: string };
const note = (env: TestEnv, t: string, lease: string, type: string, content: string) => env.req("POST", `/api/v1/leases/${lease}/notes`, { token: t, body: { type, content } });
const attention = async (env: TestEnv, t: string) => ((await (await env.req("GET", "/api/v1/me/attention", { token: t })).json()) as { blocking_obligations: { kind: string; object: string }[] }).blocking_obligations;

describe("the stuck rule and the notes cap (issue 356, item 1)", () => {
  it("a 48 h lease with its four extensions runs to its 144 h deadline on progress notes alone", async () => {
    const env = makeEnv();
    const leases = env.ctx.policy.leases;
    expect([leases.max_extensions, leases.extension_fraction_of_ttl, leases.notes_per_lease]).toEqual([4, 0.5, 40]);
    expect(leases.notes_cap_exempt_types).toEqual(["progress"]);
    // Every kind at 48 h, the longest TTL in policy/leases.yaml (crosstest-adapter, model-section, proof-*, explainer-module).
    expect(Math.max(...Object.values(leases.ttl_hours))).toBe(48);
    env.ctx.policy = { ...env.ctx.policy, leases: { ...leases, ttl_hours: Object.fromEntries(Object.keys(leases.ttl_hours).map((k) => [k, 48])) } };
    let t = await contributor(env, 3561, "deep");
    const r = (await (await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "TASK-000002" } })).json()) as { lease: { id: string; issued_at: string } };
    const lease = r.lease.id;
    const issued = new Date(r.lease.issued_at).getTime();
    for (let i = 1; i <= 4; i++) expect((await env.req("POST", `/api/v1/leases/${lease}/extend`, { token: t, body: {} })).status).toBe(200);
    expect(new Date(leaseState(env, lease).hard_deadline).getTime() - issued).toBe(144 * HOUR);
    // The pace the stuck rule allows: a note at least every 150 minutes (60 no-progress + 90 to release). Post one
    // every 140 minutes and heartbeat every 20, up to an hour before the hard deadline.
    let sinceNote = 0;
    let notes = 0;
    for (let m = 20; m <= 143 * 60; m += 20) {
      env.clock.advance(20 * MIN);
      if (m % (12 * 60) === 0) t = await env.signIn(3561, "deep");
      expect((await env.req("POST", `/api/v1/leases/${lease}/heartbeat`, { token: t, body: {} })).status).toBe(200);
      sinceNote += 20;
      if (sinceNote >= 140) {
        expect((await note(env, t, lease, "progress", `Checked part ${notes}.`)).status).toBe(200);
        notes++;
        sinceNote = 0;
      }
      env.sweep();
      expect(leaseState(env, lease).state, `at minute ${m}`).toBe("active");
    }
    expect(notes).toBeGreaterThan(leases.notes_per_lease); // 61 notes: the old cap would have released it near 100 h
    // Other note types still count toward the cap.
    for (let i = 0; i < leases.notes_per_lease; i++) {
      env.clock.advance(3000); // under the per-minute mutation limit
      expect((await note(env, t, lease, "approach", `Plan ${i}.`)).status).toBe(200);
    }
    expect(await (await note(env, t, lease, "outcome", "one too many")).json()).toMatchObject({ error: "limit-reached", reason: "notes-per-lease" });
  });
});

describe("blocked notes that say the opposite (issue 356, item 2)", () => {
  it.each([
    ["progress", "No longer blocked: the build passes now."],
    ["progress", "Was stuck on the vector format, now fixed."],
    ["outcome", "Not waiting on anything; the write-up is next."],
  ])("a %s note %j is progress, not a blocked note", async (type, content) => {
    const env = makeEnv();
    const t = await contributor(env, 3562, "unblocked");
    const lease = ((await (await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "TASK-000002" } })).json()) as { lease: { id: string } }).lease.id;
    expect((await note(env, t, lease, type, content)).status).toBe(200);
    for (let m = 0; m < 50; m += 10) {
      env.clock.advance(10 * MIN);
      await env.req("POST", `/api/v1/leases/${lease}/heartbeat`, { token: t, body: {} });
      env.sweep();
    }
    // 50 minutes on: a blocked note would show at 30 and release at 90; progress keeps it clear for 60.
    expect((await attention(env, t)).some((i) => i.kind === "stuck-lease")).toBe(false);
    for (let m = 0; m < 50; m += 10) {
      env.clock.advance(10 * MIN);
      await env.req("POST", `/api/v1/leases/${lease}/heartbeat`, { token: t, body: {} });
      env.sweep();
    }
    expect(leaseState(env, lease).state).toBe("active"); // 100 minutes: a blocked note would have released it at 90
  });

  it("an obstacle note that says blocked still makes the lease stuck from that note", async () => {
    const env = makeEnv();
    expect(env.ctx.policy.leases.stuck?.blocked_note_types).toEqual(["obstacle"]);
    const t = await contributor(env, 3563, "blocked");
    const lease = ((await (await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "TASK-000002" } })).json()) as { lease: { id: string } }).lease.id;
    expect((await note(env, t, lease, "obstacle", "Blocked: waiting for the operator.")).status).toBe(200);
    for (let m = 0; m < 100; m += 10) {
      env.clock.advance(10 * MIN);
      await env.req("POST", `/api/v1/leases/${lease}/heartbeat`, { token: t, body: {} });
      env.sweep();
    }
    expect(leaseState(env, lease)).toMatchObject({ state: "released", release_reason: "no-progress" });
  });
});

/** Insert an open synthetic finding-review task on `subject` with `slots` slots. */
function reviewTask(env: TestEnv, id: string, subject: string, authors: number[], slots = 3): void {
  env.ctx.db.prepare(`INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, skill_track, min_tier, slots, points_basis, base_state, synthetic, subject, subject_round, subject_authors, subject_severity, available_at, imported_at)
    VALUES (?, 'finding-review', 't', 's', 1, 'general', 'T1', ?, 'by-outcome', 'open', 1, ?, 1, ?, 'low', '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')`).run(id, slots, subject, JSON.stringify(authors));
}

describe("the REQ-216 cooldown (issue 356, items 3 and 4)", () => {
  async function reviewer(id: number) {
    const env = makeEnv();
    env.clock.advance(16 * MIN);
    // Cap 2 (the pre-launch value) keeps the test short; the counted reasons are the repository's.
    env.ctx.policy = { ...env.ctx.policy, leases: { ...env.ctx.policy.leases, hoarding: { ...env.ctx.policy.leases.hoarding, cannot_assess_per_24h: 2 } } };
    expect(env.ctx.policy.leases.hoarding.cooldown_release_reasons).toEqual(["cannot-assess", "time-exhausted", "other"]);
    const t = await contributor(env, id, `r${id}`);
    setTier(env, id, "T2");
    for (let i = 0; i < 8; i++) reviewTask(env, `TASK-0098${String(i).padStart(2, "0")}`, `FND-00098${i}`, [9001]);
    const next = async () => {
      env.clock.advance(11_000);
      return (await (await env.req("POST", "/api/v1/leases/next", { token: t, body: { agent: AGENT } })).json()) as { lease: { id: string }; error?: string; reason?: string };
    };
    const release = async (lease: string, reason: string) => (await (await env.req("POST", `/api/v1/leases/${lease}/release`, { token: t, body: { reason } })).json()) as { cooldown_until?: string };
    return { env, t, next, release };
  }

  it("sweep releases and out-of-scope do not count; the holder's own cannot-assess releases do", async () => {
    const { env, next, release } = await reviewer(3564);
    // Three review leases the sweep released as no-progress, and three the holder released as out-of-scope.
    for (let i = 0; i < 3; i++) {
      const l = (await next()).lease.id;
      env.ctx.db.prepare("UPDATE leases SET state = 'released', release_reason = 'no-progress', ended_at = ? WHERE id = ?").run(env.ctx.now().toISOString(), l);
    }
    for (let i = 0; i < 3; i++) expect((await release((await next()).lease.id, "out-of-scope")).cooldown_until).toBeUndefined();
    // Then the third cannot-assess in 24 h is over the cap of 2.
    expect((await release((await next()).lease.id, "cannot-assess")).cooldown_until).toBeUndefined();
    expect((await release((await next()).lease.id, "cannot-assess")).cooldown_until).toBeUndefined();
    expect((await release((await next()).lease.id, "cannot-assess")).cooldown_until).toBeDefined();
    expect(await next()).toMatchObject({ error: "limit-reached", reason: "cannot-assess-cooldown" });
  });

  it("sweep releases do not count toward the slot penalty either", async () => {
    const { env, t, next } = await reviewer(3565);
    const h = env.ctx.policy.leases.hoarding;
    for (let i = 0; i <= h.non_submitted_releases_per_7d && i < 8; i++) {
      const l = (await next()).lease.id;
      env.ctx.db.prepare("UPDATE leases SET state = 'released', release_reason = 'no-progress', ended_at = ? WHERE id = ?").run(env.ctx.now().toISOString(), l);
    }
    env.ctx.policy = { ...env.ctx.policy, leases: { ...env.ctx.policy.leases, hoarding: { ...h, non_submitted_releases_per_7d: 2 } } };
    const me = (await (await env.req("GET", "/api/v1/me", { token: t })).json()) as { limits?: { lease_penalty?: boolean } };
    expect(me.limits?.lease_penalty).toBe(false);
  });

  it("the cooldown holds next-task only: claims go through (ADR 4005: a Next-task cooldown)", async () => {
    const { env, t, next } = await reviewer(3566);
    env.ctx.db.prepare("UPDATE people SET cooldown_until = ? WHERE id = ?").run(new Date(env.ctx.now().getTime() + 2 * HOUR).toISOString(), 3566);
    expect(await next()).toMatchObject({ error: "limit-reached", reason: "cannot-assess-cooldown" });
    expect((await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "TASK-000002" } })).status).toBe(200);
  });
});

describe("review debt counts the same slots for claim and next-task (issue 356, item 5)", () => {
  it("review tasks the caller cannot take do not hold back a claim", async () => {
    const env = makeEnv();
    env.clock.advance(16 * MIN);
    const t = await contributor(env, 3567, "finder");
    setTier(env, 3567, "T2");
    for (let i = 0; i < 4; i++) {
      if (i > 0 && i % 2 === 0) env.clock.advance(61 * MIN);
      const u = (await (await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "unsolicited-finding" } })).json()) as { lease: { id: string }; reserved_ids: string[] };
      await env.req("POST", `/api/v1/leases/${u.lease.id}/submissions`, { token: t, body: { pr: 300 + i, claim: "c", finding_id: u.reserved_ids[0] } });
    }
    // Every open review task is a review of this person's own work: none is open to them.
    env.ctx.db.prepare("UPDATE tasks SET subject_authors = ? WHERE synthetic = 1").run(JSON.stringify([3567]));
    reviewTask(env, "TASK-009901", "FND-009901", [3567], 5);
    expect((await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "TASK-000001" } })).status).toBe(200);
    // A review this person can take brings the debt rule back, for claim as for next-task.
    reviewTask(env, "TASK-009902", "FND-009902", [9001], 5);
    env.clock.advance(61 * MIN);
    expect(await (await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent: AGENT, task: "unsolicited-finding" } })).json()).toMatchObject({ error: "not-eligible", reason: "review-debt" });
  });
});

describe("next-task prefers reviews closer to quorum on a tie (issue 356, item 7)", () => {
  it("of two otherwise equal review tasks, the one with more fulfilled slots comes first", async () => {
    const env = makeEnv();
    env.clock.advance(16 * MIN);
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'retired' WHERE synthetic = 1").run();
    reviewTask(env, "TASK-009801", "FND-009801", [9001]);
    reviewTask(env, "TASK-009802", "FND-009802", [9001]);
    // One slot of TASK-009802 is already fulfilled by someone else.
    env.ctx.db.prepare(`INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, last_checkpoint_at)
      VALUES ('LSE-990001', 'TASK-009802', 1, 9002, 'finding-review', '{}', ?, ?, ?, ?, 'fulfilled', ?)`).run(...Array(5).fill(env.ctx.now().toISOString()));
    const t = await contributor(env, 3568, "closer");
    setTier(env, 3568, "T2");
    const p = (await (await env.req("POST", "/api/v1/leases/next", { token: t, body: { agent: AGENT } })).json()) as { task: { id: string } };
    expect(p.task.id).toBe("TASK-009802");
  });
});
