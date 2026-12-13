// Escalation close (01 §5.11 steps 3-4, ADR 1002 item 4): the API tells the outcome rule when a finding's escalation
// slots have closed, so a split vote leaves `escalated-review` once the escalation reviews are submitted and merged.
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { deriveFinding, escalationClosedFromSnapshot, loadRepo, type RecordFile, type RepoContent, type ReviewFrontMatter } from "@shrincs/checker";
import { bundle, findingData, reviewRec } from "../../checker/test/fixtures.ts";
import { allAudit } from "../src/audit.ts";
import { makeCtx, type Ctx } from "../src/context.ts";
import { all, get, openDb, run } from "../src/db.ts";
import { buildSnapshot, rebuildFromAudit } from "../src/snapshot.ts";
import { ROUND_SUPERSEDED, closedEscalations, deriveCtx, ensureSynthetic, escalationClosedLookup, importRepo, liveState, taskRow, type TaskRow } from "../src/tasks.ts";
import { REAL_ROOT, makeEnv } from "./helpers.ts";

const CONTENT = resolve(REAL_ROOT, "tests", "fixtures", "content");
const base = loadRepo(CONTENT);
const F = "FND-000900";
const FINDER = 8001;
const INITIAL = [8101, 8102]; // one supports, one refutes: a split vote at quorum 2 (low)
const ESC = [8201, 8202];
const finding = findingData(F, { authors: [FINDER], claimed_severity: "low", baseline: base.baselineCurrent });
const split = [reviewRec(F, INITIAL[0]!, "valid", "low"), reviewRec(F, INITIAL[1]!, "invalid", "low")];
const repoWith = (reviews: RecordFile<ReviewFrontMatter>[]): RepoContent => ({ ...base, findings: [...base.findings, bundle(finding, reviews)] });

const state = (ctx: Ctx, repo: RepoContent) => deriveFinding(repo.findings.find((b) => b.finding.data.id === F)!, deriveCtx(ctx)).state;
const escTask = (ctx: Ctx) => get<{ id: string; slots: number; base_state: string; min_tier: string }>(ctx.db, "SELECT id, slots, base_state, min_tier FROM tasks WHERE synthetic = 1 AND subject = ?", `${F}#escalation`);
let leaseSeq = 900;
/** A lease on the escalation task in the given state (the claim path is covered in leases.test.ts). */
function lease(ctx: Ctx, task: string, slot: number, holder: number, st: string): string {
  const id = `LSE-${String(++leaseSeq).padStart(6, "0")}`;
  const at = ctx.now().toISOString();
  run(ctx.db, `INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
    VALUES (?,?,?,?, 'finding-review', '{}', ?, ?, ?, ?, ?, ?, ?)`, id, task, slot, holder, at, at, at, at, st, st === "active" ? null : at, at);
  return id;
}
const escReview = (reviewer: number, leaseId: string, verdict: "valid" | "invalid", extra: Partial<ReviewFrontMatter> = {}) => reviewRec(F, reviewer, verdict, "low", { lease: leaseId, ...extra });

/** An environment where the finding has a split vote and its escalation task exists. */
function escalated() {
  const env = makeEnv({ root: CONTENT });
  const repo = repoWith(split);
  importRepo(env.ctx, "r1", "system:import", repo);
  const task = escTask(env.ctx)!;
  return { env, ctx: env.ctx, repo, task };
}

describe("escalation slots close when every slot's review is submitted and on main", () => {
  it("a split vote opens the escalation task and stays escalated-review while its slots are free", () => {
    const { ctx, repo, task } = escalated();
    expect(task).toMatchObject({ slots: ctx.policy.quorum.escalation.extra_slots, base_state: "open", min_tier: ctx.policy.quorum.escalation.slot_min_tier });
    expect(state(ctx, repo)).toBe("escalated-review");
    expect(escalationClosedLookup(ctx)(F, 1)).toBe(false);
    expect(closedEscalations(ctx)).toEqual([]);
    expect(buildSnapshot(ctx).escalations_closed).toEqual([]);
    // No task for the round: not closed (and never for a finding without an escalation).
    expect(escalationClosedLookup(ctx)(F, 2)).toBe(false);
    expect(escalationClosedLookup(ctx)("FND-000001", 1)).toBe(false);
  });

  it("stays open while a slot is unclaimed, active, expired or released", () => {
    const { ctx, repo, task } = escalated();
    const a = lease(ctx, task.id, 1, ESC[0]!, "fulfilled");
    const withA = repoWith([...split, escReview(ESC[0]!, a, "valid")]);
    importRepo(ctx, "r2", "system:import", withA);
    expect(state(ctx, withA)).toBe("escalated-review"); // one slot unclaimed
    for (const st of ["active", "expired", "released", "revoked"]) {
      const b = lease(ctx, task.id, 2, ESC[1]!, st);
      const both = repoWith([...split, escReview(ESC[0]!, a, "valid"), escReview(ESC[1]!, b, "valid")]);
      importRepo(ctx, `r-${st}`, "system:import", both);
      expect(escalationClosedLookup(ctx)(F, 1), st).toBe(false);
      expect(state(ctx, both), st).toBe("escalated-review");
      run(ctx.db, "DELETE FROM leases WHERE id = ?", b);
    }
    expect(repo.findings.length).toBeGreaterThan(0);
  });

  it("stays open while a submitted escalation review is not yet on main (lease fulfilled, pull request unmerged)", () => {
    const { ctx, repo, task } = escalated();
    const a = lease(ctx, task.id, 1, ESC[0]!, "fulfilled");
    const b = lease(ctx, task.id, 2, ESC[1]!, "fulfilled");
    importRepo(ctx, "r2", "system:import", repo);
    expect(state(ctx, repo)).toBe("escalated-review"); // both submitted, neither merged
    const one = repoWith([...split, escReview(ESC[0]!, a, "valid")]);
    importRepo(ctx, "r3", "system:import", one);
    // With only the first escalation review, step 4 would already see 2 of 3 in support; it must wait for the second.
    expect(state(ctx, one)).toBe("escalated-review");
    expect(escTask(ctx)?.base_state).toBe("open");
    expect(all(ctx.db, "SELECT 1 AS x FROM ledger WHERE subject = ?", F)).toEqual([]);
    // A review that cites some other lease, or belongs to another round, does not close the slot.
    const wrongLease = repoWith([...split, escReview(ESC[0]!, a, "valid"), escReview(ESC[1]!, "LSE-000002", "valid")]);
    importRepo(ctx, "r4", "system:import", wrongLease);
    expect(state(ctx, wrongLease)).toBe("escalated-review");
    const wrongRound = repoWith([...split, escReview(ESC[0]!, a, "valid"), escReview(ESC[1]!, b, "valid", { review_round: 2 })]);
    importRepo(ctx, "r5", "system:import", wrongRound);
    expect(escalationClosedLookup(ctx)(F, 1)).toBe(false);
  });

  it.each([
    { name: "two more in support: 3 of 4, accepted by supermajority", verdicts: ["valid", "valid"] as const, want: "accepted" },
    { name: "two more against: 3 of 4, refuted by supermajority", verdicts: ["invalid", "invalid"] as const, want: "refuted" },
    { name: "one each: no supermajority, a maintainer decides", verdicts: ["valid", "invalid"] as const, want: "maintainer-decision" },
  ])("closes and runs step 4 once both escalation reviews are on main ($name)", ({ verdicts, want }) => {
    const { ctx, task } = escalated();
    const a = lease(ctx, task.id, 1, ESC[0]!, "fulfilled");
    const b = lease(ctx, task.id, 2, ESC[1]!, "fulfilled");
    const done = repoWith([...split, escReview(ESC[0]!, a, verdicts[0]), escReview(ESC[1]!, b, verdicts[1])]);
    const res = importRepo(ctx, "r2", "system:import", done);
    expect(escalationClosedLookup(ctx)(F, 1)).toBe(true);
    const out = deriveFinding(done.findings.find((x) => x.finding.data.id === F)!, deriveCtx(ctx));
    expect(out.state).toBe(want);
    expect(out.explanation).toMatch(/^step 4/);
    // The decided (or handed-over) finding closes its review tasks, the escalation task included.
    expect(escTask(ctx)?.base_state).toBe("done");
    // The snapshot carries the fact, and a snapshot consumer derives the same state from it.
    const snap = buildSnapshot(ctx);
    expect(snap.escalations_closed).toEqual([{ finding: F, round: 1 }]);
    const siteCtx = { ...deriveCtx(ctx), escalationClosed: escalationClosedFromSnapshot(snap) };
    expect(deriveFinding(done.findings.find((x) => x.finding.data.id === F)!, siteCtx).state).toBe(want);
    // Points settle only for a decided outcome.
    const posted = all<{ event: string }>(ctx.db, "SELECT event FROM ledger WHERE subject = ?", F).map((r) => r.event);
    if (want === "maintainer-decision") expect(posted).toEqual([]);
    else expect(posted).toContain(want === "accepted" ? "finding-accepted" : "finding-refuted");
    expect(res.ledger_posted > 0).toBe(want !== "maintainer-decision");
    // Stable on the next import.
    expect(importRepo(ctx, "r3", "system:import", done).ledger_posted).toBe(0);
    expect(state(ctx, done)).toBe(want);
  });
});

describe("escalationClosedFromSnapshot", () => {
  it("is false for everything when the snapshot has no such field (older snapshots) or a malformed one", () => {
    expect(escalationClosedFromSnapshot({})(F, 1)).toBe(false);
    expect(escalationClosedFromSnapshot({ escalations_closed: "x" })(F, 1)).toBe(false);
    expect(escalationClosedFromSnapshot({ escalations_closed: [null, { finding: 3, round: 1 }, { finding: F }, { finding: F, round: "1" }] })(F, 1)).toBe(false);
  });
  it("matches the finding and the round", () => {
    const closed = escalationClosedFromSnapshot({ escalations_closed: [{ finding: F, round: 2 }] });
    expect(closed(F, 2)).toBe(true);
    expect(closed(F, 1)).toBe(false);
    expect(closed("FND-000901", 2)).toBe(false);
  });
});

describe("superseded review rounds (issue 1563)", () => {
  const G = "FND-000910";
  const reviewTask = (ctx: Ctx, subject: string, round: number) =>
    get<TaskRow>(ctx.db, "SELECT * FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject = ? AND subject_round = ?", subject, round);
  /** Round 1 of a high finding with three of its four slots fulfilled, then the finding amended to round 2. */
  function advanced(prepare?: (ctx: Ctx) => void) {
    const env = makeEnv({ root: CONTENT });
    prepare?.(env.ctx);
    const high = findingData(G, { authors: [FINDER], claimed_severity: "high", baseline: base.baselineCurrent });
    importRepo(env.ctx, "imp-r1", "system:import", { ...base, findings: [...base.findings, bundle(high, [])] });
    const t1 = reviewTask(env.ctx, G, 1)!;
    expect(t1).toMatchObject({ base_state: "open", min_tier: "T2", slots: 4 });
    for (let slot = 1; slot <= 3; slot++) lease(env.ctx, t1.id, slot, 8300 + slot, "fulfilled");
    expect(liveState(env.ctx, taskRow(env.ctx, t1.id)!)).toBe("open"); // one slot is still offered
    // A second-look round and an escalation task of round 1: their own subjects.
    ensureSynthetic(env.ctx, {
      kind: "finding-review", subject: `${G}#second-look`, round: 1, title: "Second look", slots: 2, badgeSlots: 0, minTier: "T2", track: "general",
      authors: [FINDER], severity: "high", targets: [G], baseline: base.baselineCurrent,
    }, "sl", "system:test");
    ensureSynthetic(env.ctx, {
      kind: "finding-review", subject: `${G}#escalation`, round: 1, title: "Escalation", slots: 2, badgeSlots: 0, minTier: "T2", track: "general",
      authors: [FINDER], severity: "high", targets: [G], baseline: base.baselineCurrent,
    }, "esc", "system:test");
    const round2 = findingData(G, { authors: [FINDER], claimed_severity: "high", baseline: base.baselineCurrent, review_round: 2 });
    const repo2: RepoContent = { ...base, findings: [...base.findings, bundle(round2, [reviewRec(G, 8401, "valid", "high", { review_round: 2 })])] };
    importRepo(env.ctx, "imp-r2", "system:import", repo2);
    return { env, ctx: env.ctx, t1, repo2 };
  }

  it("retires the open review and escalation tasks of an earlier round, fulfilled slots or not, when the finding is in a later round", () => {
    const { ctx, t1, repo2 } = advanced();
    const after = taskRow(ctx, t1.id)!;
    expect(after.base_state).toBe("retired");
    expect(liveState(ctx, after)).toBe("retired");
    expect(reviewTask(ctx, G, 2)!.base_state).toBe("open");
    expect(reviewTask(ctx, `${G}#escalation`, 1)!.base_state).toBe("retired");
    expect(reviewTask(ctx, `${G}#second-look`, 1)!.base_state).toBe("open"); // second-look rounds are numbered separately
    const entries = allAudit(ctx.db).filter((a) => a.op === "task.state" && a.object === t1.id);
    expect(entries).toEqual([expect.objectContaining({ prior_state: "open", new_state: "retired", reason: ROUND_SUPERSEDED, data: { subject: G, task_subject: G, prior_round: 1, current_round: 2 } })]);
    // The next import finds nothing more to retire, and no other finding's task was touched.
    const count = () => allAudit(ctx.db).filter((a) => a.reason === ROUND_SUPERSEDED).length;
    expect(count()).toBe(2);
    importRepo(ctx, "imp-r3", "system:import", repo2);
    expect(count()).toBe(2);
    expect(all<{ id: string }>(ctx.db, "SELECT id FROM tasks WHERE base_state = 'retired' AND synthetic = 1 AND subject NOT LIKE ?", `${G}%`)).toEqual([]);
  });

  it("a rebuild replays the entry only onto the task it names: a generated ID that now belongs to another task is left alone", () => {
    // Generated IDs are not stable across a rebuild. Here the round-1 task takes the ID of a node's review task, which
    // the first import then makes again under the next ID; the rebuild's import gives the ID back to the node's task.
    let reused = { id: "", subject: "" };
    const { env, ctx, t1 } = advanced((c) => {
      reused = get<{ id: string; subject: string }>(c.db, "SELECT id, subject FROM tasks WHERE synthetic = 1 AND kind = 'object-review' ORDER BY id DESC LIMIT 1")!;
      run(c.db, "DELETE FROM tasks WHERE id = ?", reused.id);
      run(c.db, "UPDATE counters SET next = ? WHERE prefix = 'TASKGEN'", Number(reused.id.slice(5)));
    });
    expect(t1.id).toBe(reused.id);
    const fresh = makeCtx({ db: openDb(":memory:"), clock: env.clock, github: env.gh, repoRoot: CONTENT, config: ctx.config, secrets: ctx.secrets, policy: ctx.policy, random: () => 0 });
    expect(rebuildFromAudit(fresh, allAudit(ctx.db)).ok).toBe(true);
    expect(taskRow(fresh, t1.id)).toMatchObject({ subject: reused.subject, base_state: "open" });
    expect(all<{ id: string }>(fresh.db, "SELECT id FROM tasks WHERE synthetic = 1 AND base_state = 'retired'")).toEqual([]);
  });
});
