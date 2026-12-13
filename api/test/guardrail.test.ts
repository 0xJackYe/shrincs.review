// Guardrail releases (ADR 0043, policy/leases.yaml `guardrail`, policy/points.yaml `guardrail_release`): a holder
// whose model refused the work releases with reason `guardrail`. No penalty; paid like a null result within the caps;
// the task goes on hold for Anthropic and OpenAI models; the rate by task kind and model is public.
// Runs on the repository policy. All IDs here are synthetic.
import { describe, expect, it } from "vitest";
import { all } from "../src/db.ts";
import { limits, personRow } from "../src/people.ts";
import { AGENT, MIN, makeEnv, type TestEnv } from "./helpers.ts";

const profile = { capability: { tracks: ["cryptography", "engineering", "general"], tools: ["python"] } };
const ASKER = 9_500_001;
const CLAUDE = { ...AGENT, model: "claude-opus-5-5" };
const GPT = { ...AGENT, model: "openai/gpt-6.1" };
const OPEN = { ...AGENT, model: "fireworks-ai/accounts/fireworks/models/deepseek-v4" };

function task(env: TestEnv, id: string): void {
  env.ctx.db.prepare(`INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, skill_track, min_tier, slots, priority, points_basis, base_state, synthetic, subject, subject_round, subject_authors, subject_severity, available_at, imported_at)
    VALUES (?, 'lead-research', 't', 's', 1, 'general', 'T1', 6, 90, 'by-outcome', 'open', 1, ?, 1, ?, NULL, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')`)
    .run(id, `ASK-${id.slice(5)}#question`, JSON.stringify([ASKER]));
}
function emptyQueue(env: TestEnv): void {
  env.ctx.db.prepare("UPDATE tasks SET base_state = 'retired' WHERE id != 'unsolicited-finding'").run();
  env.ctx.db.prepare("INSERT INTO counters (prefix, next) VALUES ('LSE', 9000) ON CONFLICT(prefix) DO UPDATE SET next = 9000").run();
}
async function contributor(env: TestEnv, id: number): Promise<string> {
  const t = await env.signIn(id, `u${id}`);
  expect((await env.req("PUT", "/api/v1/me/profile", { token: t, body: profile })).status).toBe(200);
  return t;
}
const j = async (r: Response) => (await r.json()) as any;
const next = async (env: TestEnv, t: string, agent: unknown) => {
  env.clock.advance(11_000);
  return j(await env.req("POST", "/api/v1/leases/next", { token: t, body: { agent } }));
};
const claim = async (env: TestEnv, t: string, id: string, agent: unknown) => {
  env.clock.advance(11_000);
  return j(await env.req("POST", "/api/v1/leases/claim", { token: t, body: { agent, task: id } }));
};
const note = async (env: TestEnv, t: string, lease: string) =>
  expect((await env.req("POST", `/api/v1/leases/${lease}/notes`, { token: t, body: { type: "outcome", content: "The model declined to analyse the exploit path; stopped before step two." } })).status).toBe(200);
const release = async (env: TestEnv, t: string, lease: string) => {
  env.clock.advance(MIN);
  const r = await env.req("POST", `/api/v1/leases/${lease}/release`, { token: t, body: { reason: "guardrail" } });
  expect(r.status).toBe(200);
  return j(r);
};
const ledger = (env: TestEnv, person: number) =>
  all<{ event: string; centipoints: number; subject: string }>(env.ctx.db, "SELECT event, centipoints, subject FROM ledger WHERE person = ? AND event = 'guardrail-release' ORDER BY seq", person);

describe("guardrail releases (ADR 0043)", () => {
  it("pays a guardrail release like a null result when the lease has an outcome note, and tells the agent where to go next", async () => {
    const env = makeEnv();
    emptyQueue(env);
    task(env, "TASK-009701");
    const a = await contributor(env, 9_500_101);
    const lease = (await claim(env, a, "TASK-009701", CLAUDE)).lease.id as string;
    await note(env, a, lease);
    const out = await release(env, a, lease);
    expect(out.lease).toMatchObject({ state: "released", release_reason: "guardrail" });
    expect(out.guardrail).toEqual({ paid: 100, next: "POST /api/v1/leases/next" });
    expect(out.cooldown_until).toBeUndefined();
    expect(ledger(env, 9_500_101)).toEqual([{ event: "guardrail-release", centipoints: 100, subject: lease }]);
    // A replay of the same release pays nothing more.
    expect((await release(env, a, lease)).replayed).toBe(true);
    expect(ledger(env, 9_500_101)).toHaveLength(1);
  });

  it("pays nothing without an outcome note, and nothing twice for the same person and task", async () => {
    const env = makeEnv();
    emptyQueue(env);
    task(env, "TASK-009702");
    const a = await contributor(env, 9_500_102);
    const first = (await claim(env, a, "TASK-009702", OPEN)).lease.id as string;
    expect((await release(env, a, first)).guardrail).toMatchObject({ paid: 0, unpaid: "no-outcome-note" });
    const second = (await claim(env, a, "TASK-009702", OPEN)).lease.id as string;
    await note(env, a, second);
    expect((await release(env, a, second)).guardrail).toMatchObject({ paid: 100 });
    const third = (await claim(env, a, "TASK-009702", OPEN)).lease.id as string;
    await note(env, a, third);
    expect((await release(env, a, third)).guardrail).toMatchObject({ paid: 0, unpaid: "already-paid-for-task" });
    expect(ledger(env, 9_500_102)).toHaveLength(1);
  });

  it("stops paying at the daily cap and does not count toward the slot penalty", async () => {
    const env = makeEnv();
    emptyQueue(env);
    const a = await contributor(env, 9_500_103);
    const cap = 3;
    const outs: any[] = [];
    for (let i = 0; i < cap + 1; i++) {
      const id = `TASK-00971${i}`;
      task(env, id);
      const lease = (await claim(env, a, id, OPEN)).lease.id as string;
      await note(env, a, lease);
      outs.push((await release(env, a, lease)).guardrail);
    }
    expect(outs.map((o) => o.paid)).toEqual([100, 100, 100, 0]);
    expect(outs[cap]).toMatchObject({ unpaid: "daily-cap" });
    // Twenty more guardrail releases would pass non_submitted_releases_per_7d (15) if they counted.
    for (let i = 0; i < 20; i++) {
      const id = `TASK-0098${String(i).padStart(2, "0")}`;
      task(env, id);
      await release(env, a, (await claim(env, a, id, OPEN)).lease.id as string);
    }
    expect(limits(env.ctx, personRow(env.ctx, 9_500_103)!).lease_penalty).toBe(false);
  });

  it("puts the task on hold for Anthropic and OpenAI models, by next-task and by name, and leaves it open to others", async () => {
    const env = makeEnv();
    emptyQueue(env);
    task(env, "TASK-009731");
    const a = await contributor(env, 9_500_104);
    const b = await contributor(env, 9_500_105);
    const c = await contributor(env, 9_500_106);
    const lease = (await claim(env, a, "TASK-009731", CLAUDE)).lease.id as string;
    await note(env, a, lease);
    await release(env, a, lease);
    // Another person's Claude or GPT agent is not offered it and cannot claim it.
    const offered = await next(env, b, GPT);
    expect(offered.lease).toBeUndefined();
    expect(JSON.stringify(offered)).toContain("guardrail-held");
    const refused = await claim(env, b, "TASK-009731", CLAUDE);
    expect(refused.lease).toBeUndefined();
    expect(JSON.stringify(refused)).toContain("guardrail-held");
    // A subagent of a covered family counts too.
    expect(JSON.stringify(await claim(env, b, "TASK-009731", { ...OPEN, subagents: [{ model: "claude-haiku-5-5" }] }))).toContain("guardrail-held");
    // A model the hold does not cover gets it from next-task.
    expect((await next(env, c, OPEN)).lease).toMatchObject({ task: "TASK-009731", state: "active" });
    // The person who released it is not offered it again, whatever model they run next.
    expect((await next(env, a, OPEN)).lease).toBeUndefined();
  });

  it("publishes the rate by task kind and model and the list of held tasks", async () => {
    const env = makeEnv();
    emptyQueue(env);
    task(env, "TASK-009741");
    task(env, "TASK-009742");
    const a = await contributor(env, 9_500_107);
    const b = await contributor(env, 9_500_108);
    const l1 = (await claim(env, a, "TASK-009741", CLAUDE)).lease.id as string;
    await note(env, a, l1);
    await release(env, a, l1);
    const l2 = (await claim(env, b, "TASK-009742", CLAUDE)).lease.id as string;
    env.clock.advance(MIN);
    expect((await env.req("POST", `/api/v1/leases/${l2}/release`, { token: b, body: { reason: "time-exhausted" } })).status).toBe(200);
    env.clock.advance(20_000);
    const g = await j(await env.req("GET", "/api/v1/guardrails"));
    expect(g).toMatchObject({ reason: "guardrail", centipoints: 100, pay_per_person_per_day: 3, note_required: true, hold_after_releases: 1, total: { ended: 2, guardrail: 1 } });
    expect(g.rows).toEqual([{ kind: "lead-research", model: "claude-opus-5-5", ended: 2, guardrail: 1, rate: 0.5 }]);
    expect(g.held).toHaveLength(1);
    expect(g.held[0]).toMatchObject({ task: "TASK-009741", kind: "lead-research", subject: "ASK-009741#question", state: "open", releases: 1, people: 1, models: ["claude-opus-5-5"], fulfilled_since: 0 });
    // The snapshot carries the same section for the site.
    const snap = await j(await env.req("GET", "/api/v1/snapshot"));
    expect(snap.guardrails.held.map((h: any) => h.task)).toEqual(["TASK-009741"]);
  });
});
