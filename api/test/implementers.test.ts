// Implementer role (ADR 0025): add-only writes, every "may not" proved, same time / same data, private reservations.
// All IDs here are synthetic (7_000_00x); no real person's name or ID appears in this file.
import { mkdtempSync, readdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { afterEach, describe, expect, it, vi } from "vitest";
import { defaultContext, deriveFinding, isEnvelope } from "@shrincs/checker";
import { findingContentHash } from "../src/autoreview.ts";
import { makeCtx } from "../src/context.ts";
import { openDb } from "../src/db.ts";
import { eligibleFor, peekFirstTask } from "../src/leases.ts";
import { personRow } from "../src/people.ts";
import { exportData, rebuildFromAudit } from "../src/snapshot.ts";
import { taskRow } from "../src/tasks.ts";
import { defaultConfig } from "../src/context.ts";
import { AGENT, FIXTURE, POLICY, REAL_ROOT, makeEnv, type TestEnv } from "./helpers.ts";

const CONTENT = resolve(REAL_ROOT, "tests", "fixtures", "content");

const IMPL = 7_000_001;
const OTHER_IMPL = 7_000_002;
const RESERVED = 7_000_003;
const PLAIN = 7_000_004;
const NOTE = "synthetic-reservation-note-zq81";
const verification = {
  action: "verify-fixed", finding: "FND-000001", link: "d".repeat(40), reason: "The repeated check passed.",
  comparison: {
    before: { commit: "a".repeat(40), observation: "The first page was empty." },
    after: { commit: "d".repeat(40), observation: "The first page included all three entries." },
    conditions: "Three entries, one page.", control: "An empty page stayed empty.", limitations: "One page only.",
  },
};

function roster(env: TestEnv, ids: number[] = [IMPL, OTHER_IMPL]): void {
  env.ctx.governance.implementers = ids.map((id) => ({
    id, login: `impl${id}`, scope: ["bip-impl", "net-node"], affiliation: "Synthetic Org", granted_by: "maint", granted_at: "2000-01-01", expires: "2999-01-01",
  }));
}

async function maint(env: TestEnv) {
  const m = await env.browserSignIn(1, "maint");
  return { cookie: m.cookie, origin: "https://shrincs.review", "x-csrf-token": m.csrf };
}

const j = async (r: Response) => (await r.json()) as any;

afterEach(() => vi.restoreAllMocks());

describe("implementer add-only writes", () => {
  it("non-implementers cannot use any implementer write route", async () => {
    const env = makeEnv();
    const t = await env.signIn(PLAIN, "plain");
    for (const [path, body] of [
      ["/api/v1/implementer/context", { subject: "FND-000001", category: "pointers", body: "see the state guide" }],
      ["/api/v1/implementer/addressed", { finding: "FND-000001", link: "a".repeat(40) }],
      ["/api/v1/implementer/second-look", { finding: "FND-000001", reason: "please look again at the restore path" }],
      ["/api/v1/implementer/focus", { title: "Backup restore", question: "Does restore reuse counters?" }],
      ["/api/v1/implementer/answers", { question: 3, body: "The counter is persisted first." }],
    ] as const) {
      expect(await j(await env.req("POST", path, { token: t, body }))).toMatchObject({ error: "not-eligible", reason: "not-implementer" });
    }
    expect(await j(await env.req("POST", "/api/v1/implementer/context", { body: {} }))).toMatchObject({ error: "unauthenticated" });
  });

  it("context is labelled, enveloped and versioned; history stays public; no edit of anyone else's entry", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const t2 = await env.signIn(OTHER_IMPL, `impl${OTHER_IMPL}`);
    const v1 = await j(await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "intended-behaviour", body: "Restore must re-sync the counter." } }));
    expect(v1.entry).toMatchObject({ label: "Implementer", kind: "context", version: 1, subject: "FND-000001", category: "intended-behaviour" });
    expect(isEnvelope(v1.entry.body)).toBe(true);
    const v2 = await j(await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "already-fixed", body: "Fixed.", link: "b".repeat(40), supersedes: v1.entry.id } }));
    expect(v2.entry).toMatchObject({ version: 2, supersedes: v1.entry.id });
    // A second version of the same old entry is refused (the chain stays linear).
    expect(await j(await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "pointers", body: "again", supersedes: v1.entry.id } }))).toMatchObject({ error: "invalid-input" });
    // Another implementer cannot supersede (edit) it.
    expect(await j(await env.req("POST", "/api/v1/implementer/context", { token: t2, body: { subject: "FND-000001", category: "pointers", body: "mine now", supersedes: v2.entry.id } }))).toMatchObject({ error: "not-eligible" });
    // "already-fixed" needs a link.
    expect(await j(await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "already-fixed", body: "Fixed." } }))).toMatchObject({ error: "invalid-input" });
    const view = await j(await env.req("GET", "/api/v1/implementer/subjects/FND-000001"));
    expect(view.context.map((e: any) => [e.id, e.version, e.superseded_by])).toEqual([[v1.entry.id, 1, v2.entry.id], [v2.entry.id, 2, null]]);
    expect(view.fix_status).toBe("implementer-context");
    const audit = await j(await env.req("GET", "/api/v1/audit?op=implementer.context"));
    expect(audit.entries.map((e: any) => e.object)).toEqual([v1.entry.id, v2.entry.id]);
  });

  it("addressed upstream is a status beside the outcome; verified fixed is maintainer-only", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    expect(await j(await env.req("POST", "/api/v1/implementer/addressed", { token: t, body: { finding: "FND-000001", link: "http://example.com/x" } }))).toMatchObject({ error: "invalid-input" });
    const a = await j(await env.req("POST", "/api/v1/implementer/addressed", { token: t, body: { finding: "FND-000001", link: "https://github.com/shrincsnet/bitcoin-dev/commit/" + "c".repeat(40), note: "in v0.2.1" } }));
    expect(a.entry.kind).toBe("addressed");
    expect((await j(await env.req("GET", "/api/v1/implementer/subjects/FND-000001"))).fix_status).toBe("addressed-upstream");
    // The implementer cannot mark it verified (maintainer control).
    expect(await j(await env.req("POST", "/api/v1/admin/control", { token: t, body: { action: "verify-fixed", finding: "FND-000001", link: "d".repeat(40), reason: "self-verify" } }))).toMatchObject({ error: "not-eligible" });
    const mh = await maint(env);
    expect((await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "verify-fixed", finding: "FND-000001", link: "d".repeat(40), reason: "regression test passes at d…" } })).status).toBe(200);
    env.clock.advance(16_000); // past the 15 s public-read cache
    const v = await j(await env.req("GET", "/api/v1/implementer/subjects/FND-000001"));
    expect(v.fix_status).toBe("verified-fixed");
    expect(v.verified_fixed[0].label).toBe("Maintainer");
    expect(v.outcome_unchanged).toBe(true);
  });

  it("records a bounded paired check on the current revision without changing the finding outcome", async () => {
    const env = makeEnv();
    const headers = await maint(env);
    const submit = (comparison: unknown) => env.req("POST", "/api/v1/admin/control", { headers, body: { ...verification, comparison } });
    const finding = env.ctx.repo!.findings.find((b) => b.finding.data.id === verification.finding)!;
    const finding_hash = findingContentHash(finding);
    const { comparison } = verification;
    for (const changed of [
      { finding_hash: "0".repeat(64) }, { before: comparison.after }, { before: { ...comparison.before, commit: "main" } },
      { after: { ...comparison.after, commit: "c".repeat(40) } }, { control: "" }, { conditions: "one\ntwo" },
      { limitations: "x".repeat(501) }, { after: {} },
    ]) {
      expect(await j(await submit({ ...comparison, ...changed }))).toMatchObject({ error: "invalid-input" });
    }
    const result = await j(await submit({ ...comparison, finding_hash }));
    expect(result.entry).toMatchObject({ label: "Maintainer", kind: "verified-fixed" });
    expect(isEnvelope(result.entry.body)).toBe(true);
    for (const part of [finding_hash, comparison.before.commit, comparison.after.commit, comparison.before.observation,
      comparison.after.observation, comparison.conditions, comparison.control, comparison.limitations]) {
      expect(result.entry.body.content).toContain(part);
    }
    const view = await j(await env.req("GET", "/api/v1/implementer/subjects/FND-000001"));
    expect(view.verified_fixed).toHaveLength(1);
    expect(view.outcome_unchanged).toBe(true);
  });

  it("second look opens a fresh round, then attaches further requests to the open round; no cap", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    expect(await j(await env.req("POST", "/api/v1/implementer/second-look", { token: t, body: { finding: "FND-000001", reason: "short" } }))).toMatchObject({ error: "invalid-input" });
    const r1 = await j(await env.req("POST", "/api/v1/implementer/second-look", { token: t, body: { finding: "FND-000001", reason: "The restore path was misread; please look again." } }));
    expect(r1.attached_to_open_round).toBe(false);
    const task = taskRow(env.ctx, r1.round_task)!;
    expect(task).toMatchObject({ kind: "finding-review", subject: "FND-000001#second-look", subject_round: 1, synthetic: 1 });
    const before = env.ctx.db.prepare("SELECT COUNT(*) AS n FROM tasks").get() as { n: number };
    for (let i = 0; i < 5; i++) {
      const r = await j(await env.req("POST", "/api/v1/implementer/second-look", { token: t, body: { finding: "FND-000001", reason: `Another reason number ${i} for the same round.` } }));
      expect(r).toMatchObject({ attached_to_open_round: true, round_task: r1.round_task });
    }
    expect(env.ctx.db.prepare("SELECT COUNT(*) AS n FROM tasks").get()).toEqual(before);
    // Close the round (maintainer marks done); the next request opens round 2.
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'done' WHERE id = ?").run(r1.round_task);
    const r2 = await j(await env.req("POST", "/api/v1/implementer/second-look", { token: t, body: { finding: "FND-000001", reason: "Round one missed the restore path again." } }));
    expect(r2.attached_to_open_round).toBe(false);
    expect(taskRow(env.ctx, r2.round_task)?.subject_round).toBe(2);
    const view = await j(await env.req("GET", "/api/v1/implementer/subjects/FND-000001"));
    expect(view.second_looks.requests).toHaveLength(7);
    expect(view.second_looks.rounds.map((r: any) => r.round)).toEqual([1, 2]);
  });

  it("focus proposals are listed with priority (open with a task under the shipped policy); answers are marked", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    await env.req("POST", "/api/v1/implementer/focus", { token: t, body: { title: "Restore paths", question: "Which wallets re-sync counters on restore?", scope: "net-node" } });
    const fu = await j(await env.req("GET", "/api/v1/follow-ups"));
    expect(fu.priority_proposals).toHaveLength(1);
    expect(fu.priority_proposals[0]).toMatchObject({ state: "open", task: expect.stringMatching(/^TASK-/), priority: true, label: "Implementer", subject: "net-node" });
    const a = await j(await env.req("POST", "/api/v1/implementer/answers", { token: t, body: { question: 12, body: "The node persists the counter first." } }));
    expect(a.entry).toMatchObject({ label: "Implementer", kind: "answer", subject: "Q#12" });
  });
});

describe("focus tasks without an approval step (rates.yaml implementer_focus, owner decision 2026-12-12)", () => {
  const policyWith = (extra: Record<string, unknown> = {}) => {
    const p = structuredClone(POLICY);
    (p.rates as Record<string, unknown>).implementer_focus = { auto_task: true, auto_tasks_per_person_per_day: 2, auto_task_slots: 1, priority: 10, ...extra };
    return p;
  };
  const focus = (env: TestEnv, t: string, title: string) =>
    env.req("POST", "/api/v1/implementer/focus", { token: t, body: { title, question: `Question about ${title}?`, targets: ["SPC-wots-c"], scope: "net-node" } });

  it("shows a stable ID for an existing focus task in previews and work packets", async () => {
    const env = makeEnv({ policy: policyWith() });
    roster(env);
    const author = await env.signIn(IMPL, `impl${IMPL}`);
    const { task } = await j(await focus(env, author, "Legacy title"));
    env.ctx.db.prepare("UPDATE tasks SET title = 'Implementer focus: Legacy title' WHERE id = ?").run(task);
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'closed' WHERE id <> ?").run(task);
    const token = await env.signIn(PLAIN, `plain${PLAIN}`);
    const expected = { id: task, title: "Implementer focus: IMN-000001" };
    expect(peekFirstTask(env.ctx, personRow(env.ctx, PLAIN)!)).toMatchObject(expected);
    const packet = await j(await env.req("POST", "/api/v1/leases/claim", { token, body: { agent: AGENT, task } }));
    expect(packet.task).toMatchObject(expected);
  });

  it("a focus proposal opens a lead-research task at once; nobody approves it", async () => {
    const env = makeEnv({ policy: policyWith() });
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const r = await j(await focus(env, t, "Restore paths"));
    expect(r).toMatchObject({ state: "open", approval: expect.stringContaining("none needed") });
    expect(r.entry.round_task).toBe(r.task);
    const task = env.ctx.db.prepare("SELECT * FROM tasks WHERE id = ?").get(r.task) as any;
    expect(task).toMatchObject({ kind: "lead-research", subject: `${r.entry.id}#focus`, synthetic: 1, base_state: "open", slots: 1, priority: 10, min_tier: "T1" });
    expect(JSON.parse(task.subject_authors)).toEqual([IMPL]);
    expect(JSON.parse(task.targets)).toEqual(["SPC-wots-c"]);
    expect(task.title).toBe("Implementer focus: IMN-000001");
    const fu = await j(await env.req("GET", "/api/v1/follow-ups"));
    expect(fu.priority_proposals[0]).toMatchObject({ state: "open", task: r.task, priority: true });
    // The synthesis is in the public audit log under the implementer's own ID.
    const a = env.ctx.db.prepare("SELECT actor, op FROM audit WHERE object = ?").get(r.task) as any;
    expect(a).toEqual({ actor: `u${IMPL}`, op: "task.synthesize" });
  });

  it("the asker cannot claim their own focus task; another eligible person can", async () => {
    const env = makeEnv({ policy: policyWith() });
    roster(env, [IMPL]);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const r = await j(await focus(env, t, "Counter reuse"));
    await env.signIn(PLAIN, "plain");
    const task = taskRow(env.ctx, r.task)!;
    const cap = { tracks: [], tools: [] } as any;
    // Even with the conflict check set aside, the asker is refused as the author of the question.
    expect(eligibleFor(env.ctx, personRow(env.ctx, IMPL)!, task, cap, { conflicted: false, probation: false } as any)).toMatchObject({ ok: false, reason: "independence:own-question" });
    expect(eligibleFor(env.ctx, personRow(env.ctx, IMPL)!, task, cap, { conflicted: true, probation: false } as any)).toMatchObject({ ok: false });
    env.ctx.db.prepare("UPDATE people SET tier = 'T1' WHERE id = ?").run(PLAIN);
    expect(eligibleFor(env.ctx, personRow(env.ctx, PLAIN)!, task, cap, { conflicted: false, probation: false } as any)).toMatchObject({ ok: true });
  });

  it("past the daily limit a proposal stays a priority proposed lead; with the switch off every one does", async () => {
    const env = makeEnv({ policy: policyWith() });
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    expect((await j(await focus(env, t, "One"))).state).toBe("open");
    expect((await j(await focus(env, t, "Two"))).state).toBe("open");
    const third = await j(await focus(env, t, "Three"));
    expect(third).toMatchObject({ state: "proposed", task: null, approval: expect.stringContaining("daily limit") });
    // The limit is per implementer.
    const t2 = await env.signIn(OTHER_IMPL, `impl${OTHER_IMPL}`);
    expect((await j(await focus(env, t2, "Four"))).state).toBe("open");
    expect((env.ctx.db.prepare("SELECT COUNT(*) AS n FROM tasks WHERE subject LIKE '%#focus'").get() as any).n).toBe(3);
    const off = makeEnv({ policy: policyWith({ auto_task: false }) });
    roster(off);
    const t3 = await off.signIn(IMPL, `impl${IMPL}`);
    expect(await j(await focus(off, t3, "Five"))).toMatchObject({ state: "proposed", task: null });
    expect((off.ctx.db.prepare("SELECT COUNT(*) AS n FROM tasks WHERE subject LIKE '%#focus'").get() as any).n).toBe(0);
  });

  it("rebuild from the public audit restores the focus task and its link to the entry", async () => {
    const env = makeEnv({ policy: policyWith() });
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const r = await j(await focus(env, t, "Restore paths"));
    const before = env.ctx.db.prepare("SELECT id, kind, subject, title, slots, priority, targets, subject_authors, available_at FROM tasks WHERE id = ?").get(r.task);
    const entries = env.ctx.db.prepare("SELECT * FROM audit ORDER BY seq").all().map((x: any) => ({ ...x, data: x.data ? JSON.parse(x.data) : null }));
    const fresh = makeCtx({ db: openDb(":memory:"), clock: env.clock, github: env.gh, repoRoot: FIXTURE, config: defaultConfig(), secrets: env.ctx.secrets, policy: env.ctx.policy, random: () => 0 });
    rebuildFromAudit(fresh, entries as any);
    const db2 = fresh.db;
    expect(db2.prepare("SELECT id, kind, subject, title, slots, priority, targets, subject_authors, available_at FROM tasks WHERE id = ?").get(r.task)).toEqual(before);
    expect((db2.prepare("SELECT round_task FROM implementer_entries WHERE id = ?").get(r.entry.id) as any).round_task).toBe(r.task);
  });
});

describe("implementers may not (each proved)", () => {
  it("there is no edit, delete, close, withdraw or redact route for them", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const e = await j(await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "pointers", body: "see docs" } }));
    for (const m of ["PUT", "PATCH", "DELETE"]) {
      for (const p of [`/api/v1/implementer/context/${e.entry.id}`, "/api/v1/implementer/context", `/api/v1/findings/FND-000001`, "/api/v1/implementer/addressed"]) {
        expect((await env.req(m, p, { token: t, body: {} })).status).toBe(404);
      }
    }
    for (const p of ["/api/v1/implementer/withdraw", "/api/v1/implementer/close", "/api/v1/implementer/redact", "/api/v1/implementer/labels", "/api/v1/implementer/severity", "/api/v1/implementer/outcome", "/api/v1/implementer/veto"]) {
      expect((await env.req("POST", p, { token: t, body: { subject: "FND-000001" } })).status).toBe(404);
    }
    // Context cannot target a lease, a task, an intake item or anything that is not a merged finding/review.
    for (const subject of ["TASK-000001", "LSE-000001", "FND-999999", "unsolicited-finding"]) {
      expect(await j(await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject, category: "pointers", body: "x y z" } }))).toMatchObject({ error: "invalid-input" });
    }
  });

  it("cannot use any maintainer control (redact, pause, reserve, suspend, reimport, cap, verify-fixed)", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    for (const action of ["redact", "pause", "implementer-reserve", "suspend", "reimport", "cap", "verify-fixed", "mode", "throughput"]) {
      const r = await j(await env.req("POST", "/api/v1/admin/control", { token: t, body: { action, reason: "trying", person: IMPL, scope: "global" } }));
      expect(r.error).toBe("not-eligible");
    }
    expect((await env.req("GET", "/api/v1/admin/controls", { token: t })).status).toBe(403);
    expect(await j(await env.req("POST", "/api/v1/admin/leases/LSE-000001/revoke", { token: t, body: { reason: "x y z" } }))).toMatchObject({ error: "not-eligible" });
    expect(await j(await env.req("POST", "/api/v1/admin/prs/9/approve-runner", { token: t, body: { reason: "x y z", head_sha: "a".repeat(40) } }))).toMatchObject({ error: "not-eligible" });
  });

  it("counts toward no quorum and takes no review slot (conflicted on every SHRINCS finding)", async () => {
    const env = makeEnv();
    roster(env);
    await env.signIn(IMPL, `impl${IMPL}`);
    env.ctx.db.prepare("UPDATE people SET tier = 'T2' WHERE id = ?").run(IMPL);
    const p = personRow(env.ctx, IMPL)!;
    const review = taskRow(env.ctx, "TASK-900001")!; // finding-review of FND-000001
    const cap = { tracks: ["crypto", "general"], tools: [], time_budget_minutes: 60, languages: [] };
    const { isConflicted } = await import("../src/people.ts");
    expect(isConflicted(env.ctx, p)).toBe(true);
    expect(eligibleFor(env.ctx, p, review, cap, { probation: false, conflicted: isConflicted(env.ctx, p) })).toEqual({ ok: false, reason: "conflict" });
    // Checker side: the same roster marks them conflicted, so their verdicts are excluded from quorum.
    const repo = structuredClone(env.ctx.repo!);
    repo.governance.implementers = [{ id: IMPL, login: "x", scope: ["bip"], affiliation: "x", granted_by: "x", granted_at: "2000-01-01", expires: "2999-01-01" }];
    expect(defaultContext(POLICY, repo).people(IMPL).conflicted).toBe(true);
    expect(defaultContext(POLICY, repo).people(PLAIN).conflicted).toBe(false);
    // An expired roster entry stops counting.
    repo.governance.implementers[0]!.expires = "2001-01-01";
    expect(defaultContext(POLICY, repo).people(IMPL).conflicted).toBe(false);
  });

  it("second-look rounds take new, unconflicted reviewers only", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const r = await j(await env.req("POST", "/api/v1/implementer/second-look", { token: t, body: { finding: "FND-000001", reason: "Please re-check the restore path." } }));
    const task = taskRow(env.ctx, r.round_task)!;
    await env.signIn(PLAIN, "plain");
    const cap = { tracks: ["general"], tools: [], time_budget_minutes: 60, languages: [] };
    env.ctx.db.prepare("UPDATE people SET tier = 'T2' WHERE id IN (?, ?)").run(PLAIN, IMPL);
    const p = personRow(env.ctx, PLAIN)!;
    expect(eligibleFor(env.ctx, personRow(env.ctx, PLAIN)!, task, cap, { probation: false, conflicted: false })).toEqual({ ok: true });
    env.ctx.db.prepare("INSERT INTO review_history (reviewer, author, subject, at, source) VALUES (?,?,?,?,?)").run(PLAIN, 9001, "FND-000001", "2026-12-06T00:00:00.000Z", "repo");
    expect(eligibleFor(env.ctx, p, task, cap, { probation: false, conflicted: false })).toEqual({ ok: false, reason: "independence:reviewed-before" });
    expect(eligibleFor(env.ctx, personRow(env.ctx, IMPL)!, task, cap, { probation: false, conflicted: true }).ok).toBe(false);
  });

  it("changes no outcome, label, severity, ledger entry or points", async () => {
    const env = makeEnv();
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const repo = env.ctx.repo!;
    const derive = () => JSON.stringify(deriveFinding(repo.findings[0]!, defaultContext(POLICY, repo, env.clock.now())));
    const q = (sql: string) => JSON.stringify(env.ctx.db.prepare(sql).all());
    const before = { outcome: derive(), ledger: q("SELECT * FROM ledger"), tasks: q("SELECT id, base_state, subject_severity FROM tasks WHERE synthetic = 0 OR (subject NOT LIKE '%#second-look' AND subject NOT LIKE '%#focus')") };
    const seqBefore = (env.ctx.db.prepare("SELECT MAX(seq) AS s FROM audit").get() as { s: number }).s;
    await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "severity-context", body: "This is informational at most." } });
    await env.req("POST", "/api/v1/implementer/addressed", { token: t, body: { finding: "FND-000001", link: "e".repeat(40) } });
    await env.req("POST", "/api/v1/implementer/second-look", { token: t, body: { finding: "FND-000001", reason: "Severity looks too high to us." } });
    await env.req("POST", "/api/v1/implementer/focus", { token: t, body: { title: "Severity", question: "Re-rate FND-000001?" } });
    expect(derive()).toBe(before.outcome);
    expect(q("SELECT * FROM ledger")).toBe(before.ledger);
    expect(q("SELECT id, base_state, subject_severity FROM tasks WHERE synthetic = 0 OR (subject NOT LIKE '%#second-look' AND subject NOT LIKE '%#focus')")).toBe(before.tasks);
    expect(q("SELECT * FROM ledger WHERE event = 'follow-up-credit'")).toBe("[]");
    // The only public-log operations their actions wrote: implementer.* and the second-look and focus task syntheses.
    const ops = (env.ctx.db.prepare("SELECT op FROM audit WHERE seq > ?").all(seqBefore) as { op: string }[]).map((r) => r.op);
    expect(ops.every((o) => o.startsWith("implementer.") || o === "task.synthesize")).toBe(true);
  });
});

describe("same time, same data", () => {
  it("implementer read routes return the same bytes to anyone, and only data already public", async () => {
    const env = makeEnv({ root: CONTENT });
    roster(env);
    env.ctx.governance.maintainers = [{ id: 1, login: "maint", since: "2026-12-01", reason: "test", granted_by: "test" }];
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000004", category: "pointers", body: "See the keygen notes." } });
    await env.req("POST", "/api/v1/implementer/focus", { token: t, body: { title: "Keygen", question: "Structure-independent keys?", scope: "bip-impl" } });
    const routes = ["/api/v1/implementer", "/api/v1/implementer/subjects/FND-000004", "/api/v1/implementer/focus", "/api/v1/implementer/context-index",
      "/api/v1/implementer/watch?scope=bip-impl", "/api/v1/implementer/watch?scope=bip-impl&format=rss", "/api/v1/follow-ups"];
    const snap = JSON.stringify(await j(await env.req("GET", "/api/v1/snapshot", { headers: { "x-forwarded-for": "198.51.100.9" } })));
    // Page through the whole audit log: the route caps a page at 500, and the real repo (with main's contributor
    // content) imports more than that before the implementer entries.
    const pages: unknown[] = [];
    // One address per page: the log grows with the number of tasks on main, and a single address would run into the
    // public read limit after a few dozen pages.
    for (let after = 0, n = 0; ; n++) {
      const page = await j(await env.req("GET", `/api/v1/audit?limit=500&after=${after}`, { headers: { "x-forwarded-for": `203.0.113.${n % 250}` } }));
      pages.push(page.entries);
      if (page.next_after == null) break;
      after = page.next_after;
    }
    const audit = JSON.stringify(pages);
    for (const r of routes) {
      const anon = await env.req("GET", r, { headers: { "x-forwarded-for": "198.51.100.10" } });
      const mine = await env.req("GET", r, { token: t, headers: { "x-forwarded-for": "198.51.100.11" } });
      expect(anon.status).toBe(200);
      const [a, m] = [await anon.text(), await mine.text()];
      // Envelope boundaries are random per response; everything else is identical.
      const norm = (s: string) => s.replace(/[0-9a-f]{32}/g, "B").replace(/"generated_at":"[^"]+"/g, "");
      expect(norm(m)).toBe(norm(a));
      // Every implementer entry ID in the response is already in the public snapshot and the public audit log.
      for (const id of new Set(a.match(/IMN-\d{6}/g) ?? [])) {
        expect(snap).toContain(id);
        expect(audit).toContain(id);
      }
    }
    const watch = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip-impl"));
    expect(watch.items.some((i: any) => i.id === "FND-000004")).toBe(true);
    expect(watch.items.some((i: any) => i.kind === "implementer-context")).toBe(true);
    const rss = await (await env.req("GET", "/api/v1/implementer/watch?scope=bip-impl&format=rss")).text();
    expect(rss).toContain("<rss");
    // RSS keeps only the newest 200 items, so old findings like FND-000004 age off as main grows.
    expect(rss).toContain(watch.items[0].id);
    expect((await env.req("GET", "/api/v1/implementer/watch?scope=Bad Scope")).status).toBe(400);
    // No private fields anywhere in these responses.
    for (const r of routes) expect(await (await env.req("GET", r)).text()).not.toMatch(/"(email|addr_hash|address|capability|reservation)"/);
  });
});

describe("private reservations", () => {
  it("are invisible everywhere except the maintainer's own listing, and send nothing anywhere", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const env = makeEnv();
    const mh = await maint(env);
    const seqBefore = (env.ctx.db.prepare("SELECT MAX(seq) AS s FROM audit").get() as { s: number }).s;
    const r = await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "implementer-reserve", person: RESERVED, scope: ["net-node"], note: NOTE, reason: "owner decision" } });
    expect(await j(r)).toMatchObject({ reserved: true, person: RESERVED });
    expect(await j(await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "implementer-reserve", person: RESERVED, scope: ["Bad Key"], reason: "x y z" } }))).toMatchObject({ error: "invalid-input" });
    // Nothing in the public log.
    expect((env.ctx.db.prepare("SELECT MAX(seq) AS s FROM audit").get() as { s: number }).s).toBe(seqBefore);
    // Only the maintainer's controls listing shows it.
    const listing = await j(await env.req("GET", "/api/v1/admin/controls", { headers: mh }));
    expect(listing.implementer_reservations).toEqual([expect.objectContaining({ person: RESERVED, scope: ["net-node"], note: NOTE })]);
    expect(listing.operator_audit.map((e: any) => e.op)).toEqual(["implementer.reserve"]);
    const hide = (s: string) => {
      expect(s).not.toContain(NOTE);
      expect(s).not.toContain(String(RESERVED));
    };
    for (const p of ["/api/v1/snapshot", "/api/v1/audit?limit=1000", "/api/v1/status", "/api/v1/implementer", "/api/v1/follow-ups", "/api/v1/tasks", "/api/v1/queue"]) {
      hide(await (await env.req("GET", p, { headers: { "x-forwarded-for": "198.51.100.20" } })).text());
    }
    const out = mkdtempSync(join(tmpdir(), "shrincs-impl-export-"));
    exportData(env.ctx, out, 5);
    for (const f of readdirSync(join(out, "api"))) hide(readFileSync(join(out, "api", f), "utf8"));
    hide(readFileSync(join(out, "api-manifest.json"), "utf8"));
    // Another signed-in person sees no offer.
    const tp = await env.signIn(PLAIN, "plain");
    expect((await j(await env.req("GET", "/api/v1/me", { token: tp }))).implementer_offer).toBeNull();
    // The reserved person, on signing in themselves, sees a quiet offer (scope, no note).
    const tr = await env.signIn(RESERVED, "reserved-synthetic");
    const me = await j(await env.req("GET", "/api/v1/me", { token: tr }));
    expect(me.implementer_offer).toMatchObject({ message: "You have been invited to the Implementer role. Accept or decline.", scope: ["net-node"], optional: true });
    expect(JSON.stringify(me)).not.toContain(NOTE);
    expect(me.implementer).toBeNull();
    // Ignoring it does nothing: still not an implementer, still not public.
    expect(await j(await env.req("POST", "/api/v1/implementer/context", { token: tr, body: { subject: "FND-000001", category: "pointers", body: "x y z" } }))).toMatchObject({ error: "not-eligible" });
    hide(await (await env.req("GET", "/api/v1/snapshot", { headers: { "x-forwarded-for": "198.51.100.21" } })).text().then((s) => s.replace(/"login":"reserved-synthetic"[^}]*/g, "")));
    // No outbound call of any kind (GitHub mention, issue, comment, email, notification).
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("decline deletes the reservation; accept activates the role and makes it public (never the note)", async () => {
    const env = makeEnv();
    const mh = await maint(env);
    await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "implementer-reserve", person: RESERVED, scope: ["net-node"], note: NOTE, reason: "owner" } });
    await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "implementer-reserve", person: OTHER_IMPL, scope: ["bip"], note: NOTE, reason: "owner" } });
    const td = await env.signIn(OTHER_IMPL, "decliner");
    expect(await j(await env.req("POST", "/api/v1/me/implementer/decline", { token: td }))).toMatchObject({ declined: true });
    expect((await j(await env.req("GET", "/api/v1/me", { token: td }))).implementer_offer).toBeNull();
    expect(await j(await env.req("POST", "/api/v1/me/implementer/accept", { token: td }))).toMatchObject({ error: "invalid-input" });
    const listing = await j(await env.req("GET", "/api/v1/admin/controls", { headers: mh }));
    expect(listing.implementer_reservations.map((r: any) => r.person)).toEqual([RESERVED]);

    const ta = await env.signIn(RESERVED, "accepter");
    expect(await j(await env.req("POST", "/api/v1/me/implementer/accept", { token: ta }))).toMatchObject({ implementer: true, scope: ["net-node"] });
    const me = await j(await env.req("GET", "/api/v1/me", { token: ta }));
    expect(me.implementer).toMatchObject({ scope: ["net-node"], source: "accepted" });
    expect(me.implementer_offer).toBeNull();
    const snap = await (await env.req("GET", "/api/v1/snapshot", { headers: { "x-forwarded-for": "198.51.100.30" } })).text();
    expect(JSON.parse(snap).people.find((p: any) => p.id === RESERVED).implementer).toMatchObject({ scope: ["net-node"] });
    expect(snap).not.toContain(NOTE);
    expect(JSON.parse(snap).implementer.roster.map((r: any) => r.id)).toEqual([RESERVED]);
    // The roster PR is a documented maintainer step; the listing shows it as pending.
    expect((await j(await env.req("GET", "/api/v1/admin/controls", { headers: mh }))).implementer_roster_pending).toEqual([expect.objectContaining({ person: RESERVED, login: "accepter" })]);
    // Now conflicted and able to write.
    expect((await env.req("POST", "/api/v1/implementer/context", { token: ta, body: { subject: "FND-000001", category: "pointers", body: "see docs" } })).status).toBe(200);
  });

  it("rebuild from the public audit restores implementer entries and roles, never reservations", async () => {
    const env = makeEnv();
    const mh = await maint(env);
    expect((await env.req("POST", "/api/v1/admin/control", { headers: mh, body: verification })).status).toBe(200);
    await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "implementer-reserve", person: RESERVED, scope: ["net-node"], note: NOTE, reason: "owner" } });
    await env.req("POST", "/api/v1/admin/control", { headers: mh, body: { action: "implementer-reserve", person: OTHER_IMPL, scope: ["bip"], note: NOTE, reason: "owner" } });
    const ta = await env.signIn(RESERVED, "accepter");
    await env.req("POST", "/api/v1/me/implementer/accept", { token: ta });
    await env.req("POST", "/api/v1/implementer/context", { token: ta, body: { subject: "FND-000001", category: "pointers", body: "see docs" } });
    await env.req("POST", "/api/v1/implementer/second-look", { token: ta, body: { finding: "FND-000001", reason: "Please look again at the restore path." } });
    const entries = env.ctx.db.prepare("SELECT * FROM audit ORDER BY seq").all().map((r: any) => ({ ...r, data: r.data ? JSON.parse(r.data) : null }));
    const fresh = makeCtx({ db: openDb(":memory:"), clock: env.clock, github: env.gh, repoRoot: FIXTURE, config: defaultConfig(), secrets: env.ctx.secrets, policy: POLICY, random: () => 0 });
    rebuildFromAudit(fresh, entries as any);
    const q = (db: typeof env.ctx.db, sql: string) => JSON.stringify(db.prepare(sql).all());
    expect(q(fresh.db, "SELECT * FROM implementer_entries ORDER BY id")).toBe(q(env.ctx.db, "SELECT * FROM implementer_entries ORDER BY id"));
    expect(q(fresh.db, "SELECT * FROM implementer_accepted")).toBe(q(env.ctx.db, "SELECT * FROM implementer_accepted"));
    expect(q(fresh.db, "SELECT * FROM implementer_reservations")).toBe("[]");
    const tcols = "SELECT id, kind, subject, subject_round, slots, min_tier, available_at, subject_authors FROM tasks ORDER BY id";
    expect(q(fresh.db, tcols)).toBe(q(env.ctx.db, tcols));
    expect(q(fresh.db, "SELECT * FROM counters ORDER BY prefix")).toBe(q(env.ctx.db, "SELECT * FROM counters ORDER BY prefix"));
    expect(q(fresh.db, "SELECT * FROM operator_audit")).toBe("[]");
  });
});

it("no reserved person's identity is committed: tests use synthetic IDs only", () => {
  const src = readFileSync(new URL(import.meta.url), "utf8");
  expect(src.match(/\b\d{7,9}\b/g)?.every((n) => n.startsWith("7000") || /^0+$/.test(n) || n.length > 9) ?? true).toBe(true);
  expect(AGENT.tool).toBe("test-agent");
});

describe("MCP get carries the implementer section", () => {
  it("one boundary per response, labelled, only when entries exist", async () => {
    const env = makeEnv({ root: CONTENT });
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);
    const H = { accept: "application/json, text/event-stream", "content-type": "application/json", "mcp-protocol-version": "2025-06-18", "x-forwarded-for": "198.51.100.40" };
    const call = async (id: string) => {
      const r = await env.req("POST", "/api/v1/mcp", { body: { jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "get", arguments: { id } } }, key: null, headers: H });
      return JSON.parse(((await r.json()) as any).result.content[0].text);
    };
    expect((await call("FND-000004")).implementer).toBeUndefined();
    await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000004", category: "intended-behaviour", body: "Keys share the stateless part by design." } });
    const r = await call("FND-000004");
    expect(r.implementer.context[0]).toMatchObject({ label: "Implementer", category: "intended-behaviour" });
    const boundaries = new Set((JSON.stringify(r).match(/UNTRUSTED_([0-9a-f]{32})/g) ?? []).map((m) => m.slice(10)));
    expect(boundaries.size).toBe(1);
  });
});

describe("3-lab implementer symposium (#focus & #focus-synthesis)", () => {
  const labAgent = (model: string) => ({
    tool: "test-agent",
    model,
    autonomy: "autopilot",
    operator_reviewed: false,
    protocol_version: "0.3.6",
  });

  const symposiumPolicy = () => {
    const p = structuredClone(POLICY);
    (p.rates as Record<string, unknown>).implementer_focus = {
      auto_task: true,
      auto_tasks_per_person_per_day: 100000,
      auto_task_slots: 3,
      priority: 95,
    };
    return p;
  };

  it("shipped policy allocates 3 parallel slots for implementer_focus", () => {
    expect((POLICY.rates as any).implementer_focus.auto_task_slots).toBe(3);
  });

  it("enforces hard primary modelFamily uniqueness across 3 parallel slots, relaxes after 4h, and auto-spawns priority-96 #focus-synthesis", async () => {
    const env = makeEnv({ policy: symposiumPolicy() });
    roster(env, [IMPL]);
    const implToken = await env.signIn(IMPL, `impl${IMPL}`);
    const lab1 = await env.signIn(7_000_011, "lab1");
    const lab2Same = await env.signIn(7_000_012, "lab2same");
    const lab2 = await env.signIn(7_000_013, "lab2");
    const lab3 = await env.signIn(7_000_014, "lab3");
    const synthUser = await env.signIn(7_000_015, "synth4");

    const created = await j(
      await env.req("POST", "/api/v1/implementer/focus", {
        token: implToken,
        body: {
          title: "Signature counter rollback bounds",
          question: "Can partial backup restoration trigger WOTS+C reuse across leaf boundaries?",
          targets: ["SPC-wots-c"],
          scope: "bip-impl",
        },
      }),
    );
    expect(created.state).toBe("open");
    const focusTaskId = created.task as string;
    const focusEntryId = created.entry.id as string;
    const focusRow = taskRow(env.ctx, focusTaskId)!;
    expect(focusRow).toMatchObject({ slots: 3, priority: 95, subject: `${focusEntryId}#focus` });

    // Lab 1 (Anthropic) claims slot 1.
    const pkt1 = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab1, body: { task: focusTaskId, agent: labAgent("claude-opus-4-6") } }));
    expect(pkt1.lease.slot).toBe(1);
    expect(pkt1.subject.symposium).toMatchObject({ role: "lab", focus_entry: focusEntryId, task_id: focusTaskId });
    expect(pkt1.subject.symposium.instructions).toContain(`target: "${focusEntryId}"`);

    // A second caller from the SAME primary modelFamily (Anthropic) is rejected before the 4h relaxation window.
    const sameRes = await env.req("POST", "/api/v1/leases/claim", { token: lab2Same, body: { task: focusTaskId, agent: labAgent("claude-sonnet-4-5") } });
    expect(await j(sameRes)).toMatchObject({ error: "not-eligible", reason: "independence:same-model-family" });

    // Also rejected on reserveTask with the same primary family.
    const sameReserve = await env.req("POST", "/api/v1/leases/reserve", { token: lab2Same, body: { task: focusTaskId, agent: labAgent("anthropic/claude-haiku-4") } });
    expect(await j(sameReserve)).toMatchObject({ error: "not-eligible", reason: "independence:same-model-family" });

    // Lab 2 (OpenAI) claims slot 2 in parallel (exempt from single_answer_kinds!).
    const pkt2 = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab2, body: { task: focusTaskId, agent: labAgent("openai/gpt-5.2") } }));
    expect(pkt2.lease.slot).toBe(2);

    // Lab 1 submits closing PR (fulfilled = 1). Task MUST stay open (not retired after 1 answer!).
    const sub1 = await j(
      await env.req("POST", `/api/v1/leases/${pkt1.lease.id}/submissions`, {
        token: lab1,
        body: { pr: 901, pr_url: "https://github.com/shrincsnet/shrincs.review/pull/901", closing: true, finding_id: pkt1.reserved_ids[0] },
      }),
    );
    expect(sub1.state).toBe("fulfilled");
    expect(taskRow(env.ctx, focusTaskId)?.base_state).toBe("open");

    // Lab 2's heartbeat gets NO task-already-answered warning (symposium slots run in parallel).
    const hb2 = await j(await env.req("POST", `/api/v1/leases/${pkt2.lease.id}/heartbeat`, { token: lab2, body: {} }));
    expect(hb2.warning).toBeUndefined();

    // Lab 3 (Google) claims slot 3 in parallel.
    const pkt3 = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab3, body: { task: focusTaskId, agent: labAgent("gemini-3-pro") } }));
    expect(pkt3.lease.slot).toBe(3);

    // Submitting all 3 PRs (fulfilled === 3) MUST NOT spawn #focus-synthesis before all 3 deliverables actually merge!
    await env.req("POST", `/api/v1/leases/${pkt2.lease.id}/submissions`, {
      token: lab2,
      body: { pr: 902, pr_url: "https://github.com/shrincsnet/shrincs.review/pull/902", closing: true },
    });
    await env.req("POST", `/api/v1/leases/${pkt3.lease.id}/submissions`, {
      token: lab3,
      body: { pr: 903, pr_url: "https://github.com/shrincsnet/shrincs.review/pull/903", closing: true },
    });
    expect(taskRow(env.ctx, focusTaskId)?.base_state).toBe("open");
    expect(
      env.ctx.db.prepare("SELECT id FROM tasks WHERE synthetic = 1 AND subject = ?").get(`${focusEntryId}#focus-synthesis`),
    ).toBeUndefined();

    // Open PR rows (as gate records them) and simulate Lab 3's PR failing/closing unmerged so a replacement lab can take slot 3.
    const lab3Replacement = await env.signIn(7_000_016, "lab3replacement");
    for (const [pr, author, lease] of [
      [901, 7_000_011, pkt1.lease.id],
      [902, 7_000_013, pkt2.lease.id],
      [903, 7_000_014, pkt3.lease.id],
    ] as const) {
      expect((await env.internal("/internal/events", { type: "pr.opened", pr, author, lease })).status).toBe(200);
    }
    expect((await env.internal("/internal/events", { type: "pr.merged", pr: 901 })).status).toBe(200);
    expect((await env.internal("/internal/events", { type: "pr.merged", pr: 902 })).status).toBe(200);
    expect((await env.internal("/internal/events", { type: "pr.closed", pr: 903, lease: pkt3.lease.id, lease_release: "time-exhausted" })).status).toBe(200);
    // Still only 2 merged labs -> #focus remains open and slot 3 can be replaced!
    expect(taskRow(env.ctx, focusTaskId)?.base_state).toBe("open");
    expect(
      env.ctx.db.prepare("SELECT id FROM tasks WHERE synthetic = 1 AND subject = ?").get(`${focusEntryId}#focus-synthesis`),
    ).toBeUndefined();

    // Replacement Lab 3 (Google) claims slot 3, submits PR #904, and merges -> NOW reaches 3 merged deliverables!
    const pkt3b = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab3Replacement, body: { task: focusTaskId, agent: labAgent("gemini-3-pro") } }));
    expect(pkt3b.lease.slot).toBe(3);
    await env.req("POST", `/api/v1/leases/${pkt3b.lease.id}/submissions`, {
      token: lab3Replacement,
      body: { pr: 904, pr_url: "https://github.com/shrincsnet/shrincs.review/pull/904", closing: true },
    });
    expect((await env.internal("/internal/events", { type: "pr.opened", pr: 904, author: 7_000_016, lease: pkt3b.lease.id })).status).toBe(200);
    expect(taskRow(env.ctx, focusTaskId)?.base_state).toBe("open");
    expect((await env.internal("/internal/events", { type: "pr.merged", pr: 904 })).status).toBe(200);
    expect(taskRow(env.ctx, focusTaskId)?.base_state).toBe("done");

    const synthRow = env.ctx.db
      .prepare("SELECT * FROM tasks WHERE synthetic = 1 AND subject = ?")
      .get(`${focusEntryId}#focus-synthesis`) as any;
    expect(synthRow).toBeTruthy();
    expect(synthRow).toMatchObject({
      kind: "lead-research",
      slots: 1,
      priority: 96,
      base_state: "open",
      parent_task: focusTaskId,
    });

    // Implementer who asked AND all 3 merged lab holders cannot claim the synthesizer task (no lab self-synthesis!).
    for (const excludedTok of [implToken, lab1, lab2, lab3Replacement]) {
      const blocked = await j(await env.req("POST", "/api/v1/leases/claim", { token: excludedTok, body: { task: synthRow.id, agent: labAgent("deepseek-r2") } }));
      expect(blocked).toMatchObject({ error: "not-eligible" });
    }

    // 4th independent agent claims #focus-synthesis and receives original prompt + all 3 merged lab deliverables.
    const synthPkt = await j(await env.req("POST", "/api/v1/leases/claim", { token: synthUser, body: { task: synthRow.id, agent: labAgent("deepseek-r2") } }));
    expect(synthPkt.subject.question.id).toBe(focusEntryId);
    expect(synthPkt.subject.symposium).toMatchObject({
      role: "adversarial-synthesizer",
      focus_entry: focusEntryId,
      focus_task: focusTaskId,
      output_path: `web/dossiers/DOS-${focusEntryId}.md`,
    });
    expect(synthPkt.subject.symposium.lab_deliverables).toHaveLength(3);
    expect(synthPkt.subject.symposium.lab_deliverables.map((d: any) => d.family).sort()).toEqual(["anthropic", "google", "openai"]);

    // Rebuild from public audit restores both #focus and #focus-synthesis (including excluded lab holders) cleanly.
    const entries = env.ctx.db
      .prepare("SELECT * FROM audit ORDER BY seq")
      .all()
      .map((x: any) => ({ ...x, data: x.data ? JSON.parse(x.data) : null }));
    const fresh = makeCtx({ db: openDb(":memory:"), clock: env.clock, github: env.gh, repoRoot: FIXTURE, config: defaultConfig(), secrets: env.ctx.secrets, policy: env.ctx.policy, random: () => 0 });
    rebuildFromAudit(fresh, entries as any);
    const replayedSynth = fresh.db.prepare("SELECT id, subject, slots, priority, parent_task, subject_authors FROM tasks WHERE subject = ?").get(`${focusEntryId}#focus-synthesis`) as any;
    expect(replayedSynth).toEqual({
      id: synthRow.id,
      subject: `${focusEntryId}#focus-synthesis`,
      slots: 1,
      priority: 96,
      parent_task: focusTaskId,
      subject_authors: JSON.stringify([IMPL, 7_000_011, 7_000_013, 7_000_016]),
    });
  });

  it("keeps open #focus slots visible in issue-map after slot 1 is claimed/in-review and never lets next-task steal a reserved slot", async () => {
    const env = makeEnv({ policy: symposiumPolicy() });
    roster(env, [IMPL]);
    const implToken = await env.signIn(IMPL, `impl${IMPL}`);
    const lab1 = await env.signIn(7_000_031, "maplab1");
    const lab2 = await env.signIn(7_000_032, "maplab2");
    const reserver = await env.signIn(7_000_033, "mapreserver");
    const nextCaller = await env.signIn(7_000_034, "mapnext");

    // Close all other open tasks so next-task targets only the #focus task.
    env.ctx.db.prepare("UPDATE tasks SET base_state = 'done' WHERE id != 'unsolicited-finding'").run();

    const created = await j(
      await env.req("POST", "/api/v1/implementer/focus", {
        token: implToken,
        body: { title: "Map & reservation focus test", question: "Are remaining focus slots visible and reservation-safe?", targets: ["SPC-wots-c"], scope: "bip-impl" },
      }),
    );
    const focusTaskId = created.task as string;

    // Lab 1 claims slot 1 and opens a PR -> slots 2 and 3 are still open, so issue-map MUST still report "available"!
    const pkt1 = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab1, body: { task: focusTaskId, agent: labAgent("claude-opus-4-6") } }));
    await env.req("POST", `/api/v1/leases/${pkt1.lease.id}/submissions`, {
      token: lab1,
      body: { pr: 921, pr_url: "https://github.com/shrincsnet/shrincs.review/pull/921", closing: true },
    });
    const searchAfter1 = await j(await env.req("GET", `/api/v1/tasks/search?q=${focusTaskId}&status=available`, { token: lab2 }));
    expect(searchAfter1.tasks.map((t: any) => [t.id, t.availability])).toEqual([[focusTaskId, "available"]]);

    // Lab 2 claims slot 2, and reserver reserves slot 3 (the ONLY remaining open slot!).
    await env.req("POST", "/api/v1/leases/claim", { token: lab2, body: { task: focusTaskId, agent: labAgent("openai/gpt-5.2") } });
    const res3 = await j(await env.req("POST", "/api/v1/leases/reserve", { token: reserver, body: { task: focusTaskId, agent: labAgent("gemini-3-pro") } }));
    expect(res3.reservation_id).toBeTruthy();

    // Now all 3 slots are occupied/reserved: issue-map reports "reserved" (not "available") to another user...
    const searchWhenReserved = await j(await env.req("GET", `/api/v1/tasks/search?q=${focusTaskId}`, { token: nextCaller }));
    expect(searchWhenReserved.tasks.map((t: any) => [t.id, t.availability])).toEqual([[focusTaskId, "reserved"]]);

    // ...and POST /api/v1/leases/next MUST NOT hand out the reserved slot to nextCaller!
    const nextRes = await j(await env.req("POST", "/api/v1/leases/next", { token: nextCaller, body: { agent: labAgent("deepseek-r2") } }));
    expect(nextRes).toMatchObject({ error: "no-work" });
  });

  it("relaxes primary modelFamily uniqueness after 4 hours so focus prompts never deadlock", async () => {
    const env = makeEnv({ policy: symposiumPolicy() });
    roster(env, [IMPL]);
    const implToken = await env.signIn(IMPL, `impl${IMPL}`);
    const lab1 = await env.signIn(7_000_021, "relax1");
    const lab2 = await env.signIn(7_000_022, "relax2");

    const created = await j(
      await env.req("POST", "/api/v1/implementer/focus", {
        token: implToken,
        body: { title: "Relaxation fallback check", question: "Does the 4h window unlock same-family claims?", scope: "bip-impl" },
      }),
    );
    const focusTaskId = created.task as string;
    const pkt1 = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab1, body: { task: focusTaskId, agent: labAgent("claude-opus-4-6") } }));
    // Fulfill slot 1 so the Anthropic family stays recorded on the task across the 4h clock advance.
    const sub1 = await j(
      await env.req("POST", `/api/v1/leases/${pkt1.lease.id}/submissions`, {
        token: lab1,
        body: { pr: 911, closing: true },
      }),
    );
    expect(sub1.state).toBe("fulfilled");

    // At +3h59m, same family is still rejected.
    env.clock.advance((3 * 60 + 59) * 60 * 1000);
    const stillBlocked = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab2, body: { task: focusTaskId, agent: labAgent("claude-sonnet-4-5") } }));
    expect(stillBlocked).toMatchObject({ error: "not-eligible", reason: "independence:same-model-family" });

    // At +4h01m, same family is allowed.
    env.clock.advance(2 * 60 * 1000);
    const unblocked = await j(await env.req("POST", "/api/v1/leases/claim", { token: lab2, body: { task: focusTaskId, agent: labAgent("claude-sonnet-4-5") } }));
    expect(unblocked.lease.slot).toBe(2);
  });
});

describe("filtered, cursor-paginated watch feed (GET /api/v1/implementer/watch)", () => {
  it("filters by state (incl. provisional), min_severity, fix_status, pin, kinds (incl. dossier) and paginates deterministically", async () => {
    const env = makeEnv({ root: CONTENT });
    roster(env);
    const t = await env.signIn(IMPL, `impl${IMPL}`);

    // Add implementer context & addressed markers on distinct fixture findings.
    await env.req("POST", "/api/v1/implementer/context", { token: t, body: { subject: "FND-000001", category: "pointers", body: "Checking state counter path." } });
    await env.req("POST", "/api/v1/implementer/addressed", { token: t, body: { finding: "FND-000004", link: "a".repeat(40), note: "Fixed upstream" } });

    // Inject a synthetic merged dossier node in memory so kinds=dossier is verified end-to-end.
    env.ctx.repo!.nodes.push({
      path: "web/dossiers/DOS-IMN-000001.md",
      data: {
        id: "DOS-IMN-000001",
        type: "implementer-dossier",
        title: "Symposium dossier on BIP state management",
        summary: "Synthesized across 3 labs.",
        focus_entry: "IMN-000001",
        sources: ["FND-000001"],
        targets: ["PIN-R0-bip"],
        baseline: "R0",
        pins: [{ pin: "PIN-R0-bip", path: "SHRINCS.md", lines: "10-20" }],
        authors: [7_000_011],
        agent: AGENT,
        created: "2026-12-16",
        updated: "2026-12-16",
        license: "MIT",
      } as any,
      body: "# Dossier\n",
    });

    // Inject a provisional auto-review designation on FND-000004 (in-review) AND on FND-000002 (already decided):
    // only the in-review finding should appear as state=provisional!
    for (const fid of ["FND-000004", "FND-000002"] as const) {
      const fnd = env.ctx.repo!.findings.find((b) => b.finding.data.id === fid)!;
      const hash = findingContentHash(fnd);
      env.ctx.db
        .prepare(
          `INSERT INTO designations (object, kind, job, content_hash, verdict, severity, confidence, duplicate_of, citations, reasoning, model, cost_micros, effect, confirmed_by, confirmed_at, at, proof_related, finding_hash)
           VALUES (?, 'finding', ?, ?, 'valid', 'high', 0.9, NULL, '[]', 'Provisional review.', 'claude-opus-4-6', 0, 'provisional', NULL, NULL, '2026-12-16T00:00:00Z', 0, ?)`,
        )
        .run(fid, `JOB-${fid}`, hash, hash);
    }

    // 1. kinds=finding & state=accepted
    const accepted = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl&kinds=finding&state=accepted"));
    expect(accepted.items.length).toBeGreaterThan(0);
    expect(accepted.items.every((i: any) => i.kind === "finding" && i.state === "accepted")).toBe(true);
    expect(accepted.total_matching).toBe(accepted.items.length);

    // 2. state=provisional (includes in-review FND-000004, excludes already-decided FND-000002)
    const prov = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl&kinds=finding&state=provisional"));
    expect(prov.items.some((i: any) => i.id === "FND-000004" && i.provisional === true)).toBe(true);
    expect(prov.items.some((i: any) => i.id === "FND-000002")).toBe(false);

    // 2b. Default JSON watch feed without limit or cursor returns the FULL list (even when > 50 items!)
    for (let i = 0; i < 55; i++) {
      env.ctx.db
        .prepare(
          `INSERT INTO implementer_entries (id, kind, subject, author, version, supersedes, category, body, link, round_task, why, at)
           VALUES (?, 'context', 'FND-000001', ?, 1, NULL, 'pointers', 'bulk note', NULL, NULL, NULL, ?)`,
        )
        .run(`IMN-99${String(i).padStart(4, "0")}`, IMPL, `2026-12-16T01:${String(i).padStart(2, "0")}:00.000Z`);
    }
    const unpaginated = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl", { headers: { "x-forwarded-for": "198.51.100.41" } }));
    expect(unpaginated.total_matching).toBeGreaterThan(55);
    expect(unpaginated.items).toHaveLength(unpaginated.total_matching);
    expect(unpaginated.next_cursor).toBeNull();
    // Clean up bulk entries before cursor pagination walk below.
    env.ctx.db.prepare("DELETE FROM implementer_entries WHERE id LIKE 'IMN-99%'").run();

    // 3. min_severity=high
    const highOnly = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl&kinds=finding&min_severity=high"));
    expect(highOnly.items.length).toBeGreaterThan(0);
    expect(highOnly.items.every((i: any) => i.severity === "high" || i.severity === "critical")).toBe(true);

    // 4. fix_status=addressed-upstream
    const addressed = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl&kinds=finding&fix_status=addressed-upstream"));
    expect(addressed.items.map((i: any) => i.id)).toEqual(["FND-000004"]);

    // 5. pin exact ID & pin key
    const byExactPin = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl&kinds=finding&pin=PIN-R0-bip-impl"));
    expect(byExactPin.items.length).toBeGreaterThan(0);
    expect(byExactPin.items.every((i: any) => i.pins.includes("PIN-R0-bip-impl"))).toBe(true);

    // 6. kinds=dossier
    const dossiers = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip&kinds=dossier"));
    expect(dossiers.items.map((i: any) => i.id)).toEqual(["DOS-IMN-000001"]);

    // 7. Deterministic cursor pagination with limit=2 across the entire unfiltered bip,bip-impl stream
    const full = await j(await env.req("GET", "/api/v1/implementer/watch?scope=bip,bip-impl&limit=200"));
    expect(full.total_matching).toBeGreaterThan(3);
    const walked: string[] = [];
    let cursor: string | null = null;
    for (let guard = 0; guard < 50; guard++) {
      const url = `/api/v1/implementer/watch?scope=bip,bip-impl&limit=2${cursor ? `&cursor=${encodeURIComponent(cursor)}` : ""}`;
      const page = await j(await env.req("GET", url, { headers: { "x-forwarded-for": `198.51.100.${50 + guard}` } }));
      expect(page.total_matching).toBe(full.total_matching);
      walked.push(...page.items.map((i: any) => i.id));
      cursor = page.next_cursor;
      if (!cursor) break;
    }
    expect(cursor).toBeNull();
    expect(walked).toEqual(full.items.map((i: any) => i.id));

    // 8. Invalid query params return 400
    for (const qs of [
      "scope=bip&state=bogus",
      "scope=bip&min_severity=ultra",
      "scope=bip&fix_status=done",
      "scope=bip&kinds=unknown",
      "scope=bip&limit=0",
      "scope=bip&limit=201",
      "scope=bip&cursor=not-valid-base64-json",
    ]) {
      expect((await env.req("GET", `/api/v1/implementer/watch?${qs}`, { headers: { "x-forwarded-for": "198.51.100.99" } })).status).toBe(400);
    }

    // 9. GET /api/v1/implementer documents the new filter params
    const idx = await j(await env.req("GET", "/api/v1/implementer", { headers: { "x-forwarded-for": "198.51.100.98" } }));
    expect(idx.reads.reads.watch_feeds).toContain("min_severity");
    expect(idx.reads.watch_filters).toMatchObject({ cursor: expect.any(String), kinds: expect.stringContaining("dossier") });
  });
});
