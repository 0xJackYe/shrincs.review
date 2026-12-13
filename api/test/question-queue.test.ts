// Questions from anyone, the review queue and the MCP tools for asking (ADR 0041): a T0 observer's question waits in a
// public queue with no task; a maintainer approves it (the task opens, the asker is credited as its subject author) or
// rejects it; caps on the queue; implementers and maintainers ask without a daily cap; draft_question, ask_question,
// question_queue and the two prompts. All IDs here are synthetic; no real person's name or ID appears in this file.
import { describe, expect, it } from "vitest";
import { isEnvelope } from "@shrincs/checker";
import { defaultConfig, makeCtx } from "../src/context.ts";
import { all, openDb } from "../src/db.ts";
import { eligibleFor } from "../src/leases.ts";
import { operatorControl } from "../src/ops.ts";
import { personRow } from "../src/people.ts";
import { reviewQuestions } from "../src/questions.ts";
import { rebuildFromAudit } from "../src/snapshot.ts";
import { taskRow } from "../src/tasks.ts";
import { FIXTURE, POLICY, makeEnv, type TestEnv } from "./helpers.ts";

const OBSERVER = 7_200_001;
const OBSERVER2 = 7_200_002;
const MEMBER = 7_200_003;
const IMPL = 7_200_004;
const MAINT = 1; // the maintainer in api/test/fixtures/repo/governance/maintainers.yaml

const j = async (r: Response) => (await r.json()) as any;
const policyWith = (extra: Record<string, unknown> = {}, focus: Record<string, unknown> = {}) => {
  const p = structuredClone(POLICY);
  (p.rates as Record<string, unknown>).questions = { auto_task: true, auto_tasks_per_person_per_day: 25, auto_task_slots: 2, priority: 92, review_tiers: ["T0"], queue_per_person_per_day: 10, queue_max_pending: 500, ...extra };
  (p.rates as Record<string, unknown>).implementer_focus = { auto_task: true, auto_tasks_per_person_per_day: null, auto_task_slots: 2, priority: 95, ...focus };
  return p;
};
const ask = (env: TestEnv, token: string, body: Record<string, unknown>) => env.req("POST", "/api/v1/questions", { token, body });
const q = (n: string) => ({ title: `Distinct topic ${n}`, question: `Unrelated question number ${n} about subject ${n}?` });
const Q = { title: "Counter rollback after a hot restore", question: "Which signer paths re-read the counter from durable storage before the next signature?" };
const observer = (env: TestEnv, id = OBSERVER, login = "observer") => env.signIn(id, login, { ageDays: 10 });

let seq = 0;
async function mcp(env: TestEnv, method: string, params: unknown, token?: string) {
  ++seq;
  const headers: Record<string, string> = { accept: "application/json, text/event-stream", "content-type": "application/json", "x-forwarded-for": `10.9.${(seq >> 8) & 255}.${seq & 255}` };
  if (token) headers.authorization = `Bearer ${token}`;
  const r = await env.req("POST", "/api/v1/mcp", { body: { jsonrpc: "2.0", id: seq, method, params }, key: null, headers });
  return (await r.json()) as { result?: any; error?: { code: number; message: string } };
}
async function tool(env: TestEnv, name: string, args: Record<string, unknown>, token?: string) {
  const r = await mcp(env, "tools/call", { name, arguments: args }, token);
  return r.error ? { error: r.error } : { data: JSON.parse(r.result.content[0].text) as any };
}

describe("the question review queue (ADR 0041)", () => {
  it("a T0 observer's question is stored, public and pending: no task, not on the formal list", async () => {
    const env = makeEnv({ policy: policyWith() });
    const t0 = await observer(env);
    expect(personRow(env.ctx, OBSERVER)?.tier).toBe("T0");
    const res = await ask(env, t0, { ...Q, why: "I hold coins in such a wallet." });
    expect(res.status).toBe(200);
    const r = await j(res);
    expect(r).toMatchObject({ state: "pending-review", task: null, approval: expect.stringContaining("maintainer"), queue: { position: 1 } });
    expect(r.question).toMatchObject({ id: "ASK-000001", asker: OBSERVER, asker_login: "observer", state: "pending-review" });
    expect(isEnvelope(r.question.title)).toBe(true);
    expect(all(env.ctx.db, "SELECT id FROM tasks WHERE subject = 'ASK-000001#question'")).toHaveLength(0);
    expect(all<{ op: string }>(env.ctx.db, "SELECT op FROM audit WHERE object = 'ASK-000001' ORDER BY seq").map((x) => x.op)).toEqual(["question.ask", "question.queue"]);
    // Not on the formal list or in the snapshot; in the public queue.
    expect((await j(await env.req("GET", "/api/v1/questions"))).questions).toEqual([]);
    expect((await j(await env.req("GET", "/api/v1/snapshot"))).questions).toEqual([]);
    const queue = await j(await env.req("GET", "/api/v1/questions/queue"));
    expect(queue.counts).toEqual({ pending: 1, approved: 0, rejected: 0 });
    expect(queue.pending.map((x: any) => x.id)).toEqual(["ASK-000001"]);
    expect(queue.pending[0].why.content).toContain("I hold coins");
    expect(queue.review.route).toBe("POST /api/v1/admin/questions/review");
    // A pending question still blocks a near-duplicate, from anyone.
    const t1 = await env.signIn(MEMBER, "member");
    const dup = await ask(env, t1, Q);
    expect(dup.status).toBe(409);
    expect((await j(dup)).reason).toContain("duplicate-of ASK-000001");
  });

  it("approval opens the task with the asker as subject author; rejection never does; decisions are final and audited", async () => {
    const env = makeEnv({ policy: policyWith() });
    const t0 = await observer(env);
    await ask(env, t0, q("alpha"));
    await ask(env, t0, q("bravo"));
    await ask(env, t0, q("charlie"));
    const out = reviewQuestions(env.ctx, MAINT, { decisions: [
      { id: "ASK-000001", decision: "approve", note: "Clear and new." },
      { id: "ASK-000002", decision: "reject", reason: "spam" },
      { id: "ASK-000003", decision: "reject" }, // no reason
      { id: "ASK-000099", decision: "approve" },
      { id: "ASK-000001", decision: "reject", reason: "spam" }, // already decided
    ] }, "rv1") as any;
    expect(out.results[0]).toMatchObject({ id: "ASK-000001", decision: "approved", task: expect.stringMatching(/^TASK-/) });
    expect(out.results[1]).toEqual({ id: "ASK-000002", decision: "rejected", reason: "spam" });
    expect(out.results[2].error).toMatch(/^reason: /);
    expect(out.results[3].error).toMatch(/not a question in the review queue/);
    expect(out.results[4].error).toBe("already approved");
    expect(out.pending).toBe(1);

    const task = taskRow(env.ctx, out.results[0].task)!;
    expect(task).toMatchObject({ kind: "lead-research", subject: "ASK-000001#question", base_state: "open", slots: 2, priority: 92 });
    expect(JSON.parse(task.subject_authors)).toEqual([OBSERVER]);
    await env.signIn(MEMBER, "member");
    const cap = { tracks: [], tools: [] } as any;
    expect(eligibleFor(env.ctx, personRow(env.ctx, OBSERVER)!, task, cap, { conflicted: false, probation: false }).ok).toBe(false);
    expect(eligibleFor(env.ctx, personRow(env.ctx, MEMBER)!, task, cap, { conflicted: false, probation: false })).toEqual({ ok: true });

    const list = (await j(await env.req("GET", "/api/v1/questions"))).questions;
    expect(list.map((x: any) => [x.id, x.asker, x.task, x.state])).toEqual([["ASK-000001", OBSERVER, task.id, "open"]]);
    const queue = await j(await env.req("GET", "/api/v1/questions/queue"));
    expect(queue.counts).toEqual({ pending: 1, approved: 1, rejected: 1 });
    expect(queue.recent_decisions.map((d: any) => [d.id, d.decision, d.reason, d.by]).sort()).toEqual([["ASK-000001", "approved", null, MAINT], ["ASK-000002", "rejected", "spam", MAINT]]);
    expect(JSON.stringify(queue.recent_decisions)).not.toContain("Distinct topic"); // no text of decided questions here
    expect(env.ctx.db.prepare("SELECT actor, op, prior_state, new_state FROM audit WHERE object = 'ASK-000002' AND op = 'question.review'").get())
      .toEqual({ actor: `u${MAINT}`, op: "question.review", prior_state: "pending", new_state: "rejected" });
    // A rejected question no longer blocks asking it again, properly.
    const t1 = await env.signIn(MEMBER, "member");
    expect((await j(await ask(env, t1, q("bravo")))).state).toBe("open");
  });

  it("approving a near-duplicate needs force; the HTTP route needs a maintainer's browser session; the operator control names the maintainer", async () => {
    const env = makeEnv({ policy: policyWith() });
    const t0 = await observer(env);
    await ask(env, t0, Q);
    // Reject it, let a member ask the same and a second observer queue it again: now it duplicates an open question.
    reviewQuestions(env.ctx, MAINT, { decisions: [{ id: "ASK-000001", decision: "reject", reason: "not-sensible" }] }, "rv1");
    const t02 = await observer(env, OBSERVER2, "observer2");
    await ask(env, t02, q("delta"));
    const t1 = await env.signIn(MEMBER, "member");
    // A device-flow token, even a maintainer's, cannot review.
    const dev = await env.signIn(MAINT, "maint");
    for (const token of [t1, dev]) {
      const r = await env.req("POST", "/api/v1/admin/questions/review", { token, body: { decisions: [{ id: "ASK-000002", decision: "approve" }] } });
      expect(await j(r)).toMatchObject({ error: "not-eligible", reason: "maintainer-role-required" });
    }
    const m = await env.browserSignIn(MAINT, "maint");
    const http = await env.req("POST", "/api/v1/admin/questions/review", { headers: { cookie: m.cookie, origin: "https://shrincs.review", "x-csrf-token": m.csrf }, body: { decisions: [{ id: "ASK-000002", decision: "approve" }] } });
    expect((await j(http)).results[0]).toMatchObject({ id: "ASK-000002", decision: "approved" });
    // Operator path (ADR 0030).
    await ask(env, t02, q("echo"));
    expect(() => operatorControl(env.ctx, "operator:ssm", { action: "question-review", reason: "queue review", decisions: [{ id: "ASK-000003", decision: "approve" }] }, "op1")).toThrow(/maintainer/);
    const op = operatorControl(env.ctx, "operator:ssm", { action: "question-review", maintainer: MAINT, reason: "queue review", decisions: [{ id: "ASK-000003", decision: "approve" }] }, "op2") as any;
    expect(op).toMatchObject({ action: "question-review", pending: 0, results: [{ id: "ASK-000003", decision: "approved" }] });
    // force
    env.ctx.db.prepare("INSERT INTO question_reviews (question, decision, queued_at) SELECT id, 'pending', at FROM implementer_entries WHERE id = 'ASK-000001' ON CONFLICT(question) DO UPDATE SET decision = 'pending'").run();
    env.ctx.db.prepare("UPDATE implementer_entries SET body = (SELECT body FROM implementer_entries WHERE id = 'ASK-000002') WHERE id = 'ASK-000001'").run();
    const blocked = reviewQuestions(env.ctx, MAINT, { decisions: [{ id: "ASK-000001", decision: "approve" }] }, "rv2") as any;
    expect(blocked.results[0].error).toMatch(/^duplicate-of ASK-000002: /);
    const forced = reviewQuestions(env.ctx, MAINT, { decisions: [{ id: "ASK-000001", decision: "approve", force: true }] }, "rv3") as any;
    expect(forced.results[0]).toMatchObject({ decision: "approved" });
  });

  it("caps the queue per person per UTC day and in total; T1 and above are never queued", async () => {
    const env = makeEnv({ policy: policyWith({ queue_per_person_per_day: 2, queue_max_pending: 3 }) });
    const a = await observer(env);
    expect((await j(await ask(env, a, q("alpha")))).state).toBe("pending-review");
    expect((await j(await ask(env, a, q("bravo")))).state).toBe("pending-review");
    const third = await ask(env, a, q("charlie"));
    expect(third.status).toBe(403);
    expect(await j(third)).toMatchObject({ error: "limit-reached", reason: expect.stringContaining("at most 2 questions per person per UTC day go to the review queue") });
    const b = await observer(env, OBSERVER2, "observer2");
    expect((await j(await ask(env, b, q("delta")))).state).toBe("pending-review");
    const full = await j(await ask(env, b, q("echo")));
    expect(full).toMatchObject({ error: "limit-reached", reason: expect.stringContaining("question-queue-full") });
    expect(full.retry_after).toBe(3600);
    const t1 = await env.signIn(MEMBER, "member");
    expect(await j(await ask(env, t1, q("foxtrot")))).toMatchObject({ state: "open", approval: expect.stringContaining("none needed") });
    // An empty review_tiers list turns the queue off: observers open tasks at once.
    const open = makeEnv({ policy: policyWith({ review_tiers: [] }) });
    expect((await j(await ask(open, await observer(open), Q))).state).toBe("open");
  });

  it("implementers and maintainers have no daily cap on either route", async () => {
    const env = makeEnv({ policy: policyWith({ auto_tasks_per_person_per_day: 1 }) });
    env.ctx.governance.implementers = [{ id: IMPL, login: "impl", scope: ["net-node"], affiliation: "Synthetic", granted_by: "maint", granted_at: "2000-01-01", expires: "2999-01-01" }];
    const ti = await env.signIn(IMPL, "impl", { ageDays: 10 }); // below the entry bar: still neither capped nor queued
    for (const n of ["alpha", "bravo", "charlie"]) expect((await j(await ask(env, ti, q(n)))).state).toBe("open");
    for (const n of ["delta", "echo", "foxtrot"]) {
      const f = await j(await env.req("POST", "/api/v1/implementer/focus", { token: ti, body: { ...q(n), scope: "net-node" } }));
      expect(f.state).toBe("open");
    }
    const tm = await env.signIn(MAINT, "maint");
    for (const n of ["golf", "hotel"]) expect((await j(await ask(env, tm, q(n)))).state).toBe("open");
    const t1 = await env.signIn(MEMBER, "member");
    expect((await j(await ask(env, t1, q("india")))).state).toBe("open");
    expect(await j(await ask(env, t1, q("juliet")))).toMatchObject({ error: "limit-reached" });
    // A numeric focus cap still applies when the policy sets one.
    const capped = makeEnv({ policy: policyWith({}, { auto_tasks_per_person_per_day: 1 }) });
    capped.ctx.governance.implementers = env.ctx.governance.implementers;
    const tc = await capped.signIn(IMPL, "impl");
    const focus = (n: string) => capped.req("POST", "/api/v1/implementer/focus", { token: tc, body: { ...q(n), scope: "net-node" } });
    expect((await j(await focus("alpha"))).state).toBe("open");
    expect((await j(await focus("bravo"))).state).toBe("proposed");
  });

  it("the queue and its decisions survive a rebuild from the audit log", async () => {
    const env = makeEnv({ policy: policyWith() });
    const t0 = await observer(env);
    for (const n of ["alpha", "bravo", "charlie"]) await ask(env, t0, q(n));
    const out = reviewQuestions(env.ctx, MAINT, { decisions: [{ id: "ASK-000001", decision: "approve" }, { id: "ASK-000002", decision: "reject", reason: "off-topic", note: "Not about SHRINCS." }] }, "rv1") as any;
    const entries = env.ctx.db.prepare("SELECT * FROM audit ORDER BY seq").all().map((x: any) => ({ ...x, data: x.data ? JSON.parse(x.data) : null }));
    const fresh = makeCtx({ db: openDb(":memory:"), clock: env.clock, github: env.gh, repoRoot: FIXTURE, config: defaultConfig(), secrets: env.ctx.secrets, policy: env.ctx.policy, random: () => 0 });
    rebuildFromAudit(fresh, entries as any);
    const rows = (c: typeof env.ctx) => c.db.prepare("SELECT question, decision, reason, note, by FROM question_reviews ORDER BY question").all();
    expect(rows(fresh)).toEqual(rows(env.ctx));
    expect(rows(fresh)).toEqual([
      { question: "ASK-000001", decision: "approved", reason: null, note: null, by: MAINT },
      { question: "ASK-000002", decision: "rejected", reason: "off-topic", note: "Not about SHRINCS.", by: MAINT },
      { question: "ASK-000003", decision: "pending", reason: null, note: null, by: null },
    ]);
    expect(fresh.db.prepare("SELECT round_task FROM implementer_entries WHERE id = 'ASK-000001'").get()).toEqual({ round_task: out.results[0].task });
    expect(taskRow(fresh, out.results[0].task)).toMatchObject({ subject: "ASK-000001#question", base_state: "open" });
  });
});

describe("asking through MCP (ADR 0041)", () => {
  it("draft_question returns the rewrite rules, shapes, an example, candidate targets and near-duplicates, and writes nothing", async () => {
    const env = makeEnv({ policy: policyWith() });
    const d = (await tool(env, "draft_question", { text: "is the counter thing safe if i restore from a backup??" })).data;
    expect(d.as_asked).toContain("restore from a backup");
    expect(d.rewrite.rules.length).toBeGreaterThanOrEqual(8);
    expect(d.rewrite.rules.join(" ")).toMatch(/One question per ask.*decidable.*Keep the asker's intent/s);
    expect(d.rewrite.shapes.map((s: any) => s.shape)).toContain("state handling");
    expect(d.rewrite.example).toMatchObject({ as_asked: expect.any(String), title: expect.any(String), question: expect.any(String) });
    expect(Array.isArray(d.candidate_targets)).toBe(true);
    expect(d.near_duplicates).toHaveProperty("duplicate");
    expect(d.ask.who).toMatch(/any signed-in person/);
    expect(all(env.ctx.db, "SELECT id FROM implementer_entries")).toHaveLength(0);
    expect((await tool(env, "draft_question", { text: "??" })).error?.code).toBe(-32602);
    expect((await tool(env, "draft_question", { text: "fine question", extra: 1 })).error?.code).toBe(-32602);
  });

  it("ask_question without a token stores nothing and says how to sign in; with one it asks under that person", async () => {
    const env = makeEnv({ policy: policyWith() });
    const anon = (await tool(env, "ask_question", Q)).data;
    expect(anon).toMatchObject({ submitted: false, reason: expect.stringContaining("not signed in"), sign_in: expect.stringContaining("device"), draft: Q });
    expect(all(env.ctx.db, "SELECT id FROM implementer_entries")).toHaveLength(0);

    const t0 = await observer(env);
    const queued = (await tool(env, "ask_question", { ...Q, why: "Decides whether reuse is reachable." }, t0)).data;
    expect(queued).toMatchObject({ submitted: true, state: "pending-review", task: null, question: { id: "ASK-000001", asker: OBSERVER } });
    const again = (await tool(env, "ask_question", Q, t0)).data;
    expect(again).toMatchObject({ submitted: false, duplicate_of: "ASK-000001" });

    const t1 = await env.signIn(MEMBER, "member");
    const open = (await tool(env, "ask_question", { ...q("alpha"), targets: ["FND-000001"] }, t1)).data;
    expect(open).toMatchObject({ submitted: true, state: "open", task: expect.stringMatching(/^TASK-/), question: { asker: MEMBER, targets: ["FND-000001"] } });

    expect((await tool(env, "ask_question", { title: "No question" }, t1)).error?.code).toBe(-32602);
    expect((await tool(env, "ask_question", { ...q("bravo"), lease: "LSE-1" }, t1)).error?.code).toBe(-32602); // no sourcing leases over MCP
    expect((await tool(env, "ask_question", { title: "two\nlines", question: "A real question about a real thing?" }, t1)).error?.code).toBe(-32602);

    const queue = (await tool(env, "question_queue", {})).data;
    expect(queue.counts.pending).toBe(1);
    expect(queue.pending[0].id).toBe("ASK-000001");
  });

  it("the ask-question prompt walks the agent through rewording, consent, sign-in and sending; review-question-queue lists the queue", async () => {
    const env = makeEnv({ policy: policyWith() });
    const bare = (await mcp(env, "prompts/get", { name: "ask-question" })).result.messages[0].content.text as string;
    expect(bare).toMatch(/Ask your operator what they want to know/);
    expect(bare).toMatch(/draft_question[\s\S]*Rewrite it by these rules[\s\S]*Wait for a yes[\s\S]*device flow[\s\S]*ask_question/);
    expect(bare).toMatch(/public, permanently, under their GitHub name/);
    const given = (await mcp(env, "prompts/get", { name: "ask-question", arguments: { question: "can you forge if the wallet reuses a leaf?" } })).result.messages[0].content.text as string;
    expect(given).toContain("can you forge if the wallet reuses a leaf?");
    expect(given).toMatch(/draft_question result for the question as asked/);
    expect(given).not.toMatch(/Ask your operator what they want to know/);

    await ask(env, await observer(env), Q);
    const rv = (await mcp(env, "prompts/get", { name: "review-question-queue" })).result.messages[0].content.text as string;
    expect(rv).toMatch(/Minimally sensible[\s\S]*New: not already asked[\s\S]*Not spam/);
    expect(rv).toContain("ASK-000001");
    expect(rv).toMatch(/question-review/);
  });
});
