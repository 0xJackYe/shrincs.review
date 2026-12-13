// Escalation close (01 §5.11 steps 3-4, ADR 1002 item 4): the API tells the outcome rule when a finding's escalation
// slots have closed, so a split vote leaves `escalated-review` once the escalation reviews are submitted and merged.
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { deriveFinding, escalationClosedFromSnapshot, loadRepo, type RecordFile, type RepoContent, type ReviewFrontMatter } from "@shrincs/checker";
import { bundle, findingData, reviewRec } from "../../checker/test/fixtures.ts";
import type { Ctx } from "../src/context.ts";
import { all, get, run } from "../src/db.ts";
import { buildSnapshot } from "../src/snapshot.ts";
import { ROUND_SUPERSEDED, closedEscalations, deriveCtx, escalationClosedLookup, importRepo, liveState, taskRow, type TaskRow } from "../src/tasks.ts";
import { allAudit } from "../src/audit.ts";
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

describe("superseded review rounds and snapshot metadata (issues #1563, #6058)", () => {
  it("retires an older-round open finding-review task (even with fulfilled slots) when a newer round is active (issue #1563)", () => {
    const env = makeEnv({ root: CONTENT });
    const fHigh = findingData("FND-000910", { authors: [FINDER], claimed_severity: "high", baseline: base.baselineCurrent });
    // Round 1: finding opens in-review, synthesizes a T2 finding-review task (4 slots), 3 fulfilled.
    const r1Repo: RepoContent = { ...base, findings: [...base.findings, bundle(fHigh, [])] };
    importRepo(env.ctx, "imp-r1", "system:import", r1Repo);
    const t1 = get<TaskRow>(env.ctx.db, "SELECT * FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject = ? AND subject_round = 1", "FND-000910")!;
    expect(t1).toMatchObject({ base_state: "open", min_tier: "T2", slots: 4 });
    // Snapshot exports full metadata (title, kind, skill_track, min_tier) for generated tasks (issue #6058).
    const snapTask = buildSnapshot(env.ctx).tasks.find((t) => t.id === t1.id);
    expect(snapTask).toMatchObject({
      id: t1.id,
      title: "Review FND-000910 (round 1)",
      kind: "finding-review",
      skill_track: "general",
      min_tier: "T2",
      targets: ["FND-000910"],
      synthetic: true,
    });
    // Fulfill 3 of 4 slots on round 1 so 1 spare slot remains open.
    for (let s = 1; s <= 3; s++) lease(env.ctx, t1.id, s, 8300 + s, "fulfilled");
    expect(liveState(env.ctx, taskRow(env.ctx, t1.id)!)).toBe("open");

    // Finding is amended to review_round 2 and a round-2 review merges on main.
    const fHighR2 = findingData("FND-000910", { authors: [FINDER], claimed_severity: "high", baseline: base.baselineCurrent, review_round: 2 });
    const r2Review = reviewRec("FND-000910", 8401, "valid", "high", { review_round: 2 });
    const r2Repo: RepoContent = { ...base, findings: [...base.findings, bundle(fHighR2, [r2Review])] };
    importRepo(env.ctx, "imp-r2", "system:import", r2Repo);

    // Round 1 task is now retired (no longer open/dispatchable); round 2 task is open.
    const t1After = taskRow(env.ctx, t1.id)!;
    expect(t1After.base_state).toBe("retired");
    expect(liveState(env.ctx, t1After)).toBe("retired");
    const t2 = get<TaskRow>(env.ctx.db, "SELECT * FROM tasks WHERE synthetic = 1 AND kind = 'finding-review' AND subject = ? AND subject_round = 2", "FND-000910")!;
    expect(t2.base_state).toBe("open");
    const audit = allAudit(env.ctx.db).filter((a) => a.op === "task.state" && a.object === t1.id);
    expect(audit).toEqual([expect.objectContaining({ prior_state: "open", new_state: "retired", reason: ROUND_SUPERSEDED })]);
  });
});
