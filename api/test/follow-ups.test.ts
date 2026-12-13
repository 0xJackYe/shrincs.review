// ADR 0033: follow-up questions become tasks for others on import; the asker cannot claim them; asker credit.
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { autoTaskFollowUps, DEFAULT_FOLLOW_UP_POLICY, loadRepo, type DerivedLead, type Policy, type RepoContent } from "@shrincs/checker";
import { all, get } from "../src/db.ts";
import { eligibleFor } from "../src/leases.ts";
import { importRepo, taskRow } from "../src/tasks.ts";
import { POLICY, REAL_ROOT, makeEnv } from "./helpers.ts";

const CONTENT = resolve(REAL_ROOT, "tests", "fixtures", "content");
const ASKER = 9000002; // sole author of FND-000004 in the fixture
function autoTaskOn(): Policy {
  const p = structuredClone(POLICY) as Policy;
  ((p.rates as Record<string, unknown>).follow_ups as Record<string, unknown>).auto_task = true;
  return p;
}

function withFollowUp(repo: RepoContent, question: string): RepoContent {
  const findings = repo.findings.map((b) => {
    if (b.finding.data.id !== "FND-000004") return b;
    const data = { ...b.finding.data, follow_ups: [{ title: "Counter rollback after restore", question, why: "Reuse leaks the key.", targets: [] }] };
    return { ...b, finding: { ...b.finding, data } };
  });
  return { ...repo, findings } as RepoContent;
}

describe("follow-up auto tasks (ADR 0033)", () => {
  it("creates one open lead-research task per follow-up when auto_task is on, idempotently, that the asker cannot claim", () => {
    const env = makeEnv({ root: CONTENT, policy: autoTaskOn() });
    const repo = withFollowUp(loadRepo(CONTENT), "Can a restored signer reuse a stateful counter?");
    importRepo(env.ctx, "r1", "system:import", repo);
    const rows = all<{ id: string; subject: string; subject_authors: string; base_state: string; min_tier: string }>(env.ctx.db,
      "SELECT id, subject, subject_authors, base_state, min_tier FROM tasks WHERE synthetic = 1 AND kind = 'lead-research' AND subject LIKE 'LEAD-auto-FND-000004-%'");
    expect(rows).toHaveLength(1);
    expect(rows[0]!.subject).toBe("LEAD-auto-FND-000004-1");
    expect(JSON.parse(rows[0]!.subject_authors)).toEqual([ASKER]);
    expect(rows[0]!.base_state).toBe("open");
    expect(rows[0]!.min_tier).toBe("T1");
    importRepo(env.ctx, "r2", "system:import", repo);
    expect(all(env.ctx.db, "SELECT id FROM tasks WHERE synthetic = 1 AND kind = 'lead-research' AND subject LIKE 'LEAD-auto-FND-000004-%'")).toHaveLength(1);

    const t = taskRow(env.ctx, rows[0]!.id)!;
    const cap = { tracks: [], tools: [] };
    const person = (id: number) => ({ id, login: `u${id}`, tier: "T1", tier_inputs: "{}", capability: "{}" }) as never;
    expect(eligibleFor(env.ctx, person(ASKER), t, cap, { probation: false, conflicted: false })).toEqual({ ok: false, reason: "independence:own-question" });
    expect(eligibleFor(env.ctx, person(9000099), t, cap, { probation: false, conflicted: false }).reason).not.toBe("independence:own-question");

    // Removing the follow-up closes its open task.
    importRepo(env.ctx, "r3", "system:import", loadRepo(CONTENT));
    expect(get<{ base_state: string }>(env.ctx.db, "SELECT base_state FROM tasks WHERE id = ?", rows[0]!.id)?.base_state).toBe("done");
  });

  it("repository policy (rates-10) pauses follow-up auto_task and closes existing synthetic follow-up tasks on import", () => {
    const env = makeEnv({ root: CONTENT, policy: autoTaskOn() });
    const repo = withFollowUp(loadRepo(CONTENT), "Can a restored signer reuse a stateful counter?");
    importRepo(env.ctx, "r1", "system:import", repo);
    const id = get<{ id: string }>(env.ctx.db, "SELECT id FROM tasks WHERE synthetic = 1 AND subject = 'LEAD-auto-FND-000004-1'")!.id;
    expect(taskRow(env.ctx, id)?.base_state).toBe("open");
    env.ctx.policy = POLICY;
    importRepo(env.ctx, "r2", "system:import", repo);
    expect(taskRow(env.ctx, id)?.base_state).toBe("done");
  });

  it("credits the asker when someone else's accepted finding came from the follow-up task; not an accepted output", () => {
    const env = makeEnv({ root: CONTENT, policy: autoTaskOn() });
    const base = withFollowUp(loadRepo(CONTENT), "Can a restored signer reuse a stateful counter?");
    importRepo(env.ctx, "r1", "system:import", base);
    const task = get<{ id: string }>(env.ctx.db, "SELECT id FROM tasks WHERE synthetic = 1 AND subject = 'LEAD-auto-FND-000004-1'")!.id;
    // FND-000001 (accepted in the fixture, authors 9000005 and 9000007) was written under the follow-up task.
    const repo = { ...base, findings: base.findings.map((b) => b.finding.data.id === "FND-000001" ? { ...b, finding: { ...b.finding, data: { ...b.finding.data, task } } } : b) } as RepoContent;
    importRepo(env.ctx, "r2", "system:import", repo);
    const credit = all<{ person: number; centipoints: number; subject: string }>(env.ctx.db, "SELECT person, centipoints, subject FROM ledger WHERE event = 'follow-up-credit'");
    expect(credit).toEqual([{ person: ASKER, centipoints: 50, subject: "FND-000001" }]);
    expect(importRepo(env.ctx, "r3", "system:import", repo).ledger_posted).toBe(0);
  });
});

describe("autoTaskFollowUps (ADR 0033)", () => {
  const lead = (id: string, question: string, created = "2026-12-11", who = 1, state: DerivedLead["state"] = "proposed") =>
    ({ id, question, title: id, created, credited: [who], state }) as DerivedLead;
  it("dedupes by normalised question, skips promoted ones, and rate-limits per asker per day", () => {
    const p = { ...DEFAULT_FOLLOW_UP_POLICY, auto_tasks_per_person_per_day: 2 };
    const out = autoTaskFollowUps([
      lead("a", "Does X hold?"), lead("b", "does  x hold"), lead("c", "Is Y bounded?", "2026-12-11", 1, "open"),
      lead("d", "Q1?"), lead("e", "Q2?"), lead("f", "Q3?", "2026-12-12"), lead("g", "Q4?", "2026-12-11", 2),
    ], p);
    expect(out.map((d) => d.id)).toEqual(["a", "d", "f", "g"]);
    expect(autoTaskFollowUps([lead("a", "x")], { ...p, auto_task: false })).toEqual([]);
  });
});
