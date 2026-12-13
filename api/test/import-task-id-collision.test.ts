// A repo task file can carry an ID the API already gave to a task it generated: proposals pick IDs ahead of the
// counter. On 2026-12-13 such files overwrote review tasks, and one import then failed on the tasks_subject index and
// stopped every later import. The repo file wins the ID and the generated task is made again under a fresh one.
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { GENERATED_TASK_ID_FLOOR, loadPolicy, loadRepo, validateContent, type CommonFrontMatter, type RecordFile, type RepoContent } from "@shrincs/checker";
import { allAudit } from "../src/audit.ts";
import { all, get, run } from "../src/db.ts";
import { importRepo, nextId } from "../src/tasks.ts";
import { AGENT, REAL_ROOT, makeEnv } from "./helpers.ts";

const CONTENT = resolve(REAL_ROOT, "tests", "fixtures", "content");
const base = loadRepo(CONTENT);
const node = (id: string): RecordFile<CommonFrontMatter> => ({
  path: `graph/spec/${id}.md`, body: "",
  data: { id, type: "spec-section", title: "t", summary: "s", authors: [7001], agent: AGENT, created: "2026-12-10", updated: "2026-12-11", license: "MIT", links: [], baseline: "R1", pins: [] } as unknown as CommonFrontMatter,
});
const repoTask = (id: string): RepoContent["tasks"][number] => {
  const t = base.tasks[0]!;
  return { ...t, path: `tasks/${id}.md`, data: { ...t.data, id, kind: "lead-research", title: `Question ${id}` } } as RepoContent["tasks"][number];
};
type Row = { id: string; kind: string; synthetic: number; subject: string | null; title: string; base_state: string };
const rows = (env: ReturnType<typeof makeEnv>, where: string, ...a: string[]) => all<Row>(env.ctx.db, `SELECT id, kind, synthetic, subject, title, base_state FROM tasks WHERE ${where} ORDER BY id`, ...a);

const AT = "2026-12-13T01:00:00.000Z";
function lease(env: ReturnType<typeof makeEnv>, id: string, task: string, slot: number, state: "active" | "fulfilled", kind = "object-review", at = AT): void {
  run(env.ctx.db, `INSERT INTO leases (id, task, slot, holder, kind, agent, issued_at, last_heartbeat_at, expires_at, hard_deadline, state, ended_at, last_checkpoint_at)
    VALUES (?,?,?,?,?, '{}', ?, ?, ?, ?, ?, ?, ?)`, id, task, slot, 7000 + slot, kind, at, at, at, at, state, state === "active" ? null : at, at);
}
const leasesOn = (env: ReturnType<typeof makeEnv>, task: string) => all<{ id: string }>(env.ctx.db, "SELECT id FROM leases WHERE task = ? ORDER BY id", task).map((l) => l.id);
const generated = (env: ReturnType<typeof makeEnv>, subject: string) => get<Row>(env.ctx.db, "SELECT id, kind, synthetic, subject, title, base_state FROM tasks WHERE synthetic = 1 AND kind = 'object-review' AND subject = ?", subject)!;
const withNodes: RepoContent = { ...base, nodes: [...base.nodes, node("SPC-c1"), node("SPC-c2")] };

describe("task ID ranges", () => {
  it("generated tasks take IDs above the floor and leave the reservation counter alone", async () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNodes);
    expect(Number(generated(env, "SPC-c1").id.slice(5))).toBeGreaterThan(GENERATED_TASK_ID_FLOOR);
    // A reservation made after synthesis is a repo-range ID, and a task file with it passes the validator.
    const token = await env.signIn(7100, "reserver", { ageDays: 4000, contributions: 500 });
    const res = (await (await env.req("POST", "/api/v1/ids/reserve", { token, body: { prefix: "TASK" } })).json()) as { ids: string[] };
    const top = Math.max(...base.tasks.map((t) => Number(String(t.data.id).slice(5))));
    expect(res.ids).toEqual([`TASK-${String(top + 1).padStart(6, "0")}`]);
    const issues = validateContent({ ...withNodes, tasks: [...withNodes.tasks, repoTask(res.ids[0]!)] }, loadPolicy(REAL_ROOT)).filter((i) => i.rule === "task.id-range");
    expect(issues).toEqual([]);
  });

  it("a database whose shared counter already passed the floor is put right at the next import", () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNodes);
    // As left by release 372b570: generated IDs issued from the TASK counter, which now sits above the floor.
    run(env.ctx.db, "DELETE FROM counters WHERE prefix = 'TASKGEN'");
    run(env.ctx.db, "UPDATE counters SET next = ? WHERE prefix = 'TASK'", GENERATED_TASK_ID_FLOOR + 154);
    run(env.ctx.db, "INSERT INTO lease_ids (id, lease, prefix, person, at) VALUES ('TASK-000777', NULL, 'TASK', 7100, ?)", AT);
    importRepo(env.ctx, "r2", "system:import", withNodes);
    expect(nextId(env.ctx, "TASK")).toBe("TASK-000778"); // past every repo-range ID in use, reserved ones included
    importRepo(env.ctx, "r3", "system:import", { ...withNodes, nodes: [...withNodes.nodes, node("SPC-c3")] });
    expect(generated(env, "SPC-c3").id).toBe(`TASK-${GENERATED_TASK_ID_FLOOR + 154}`); // continues after the IDs already issued
  });

  it("the validator rejects a repo task file in the generated range", () => {
    const policy = loadPolicy(REAL_ROOT);
    const at = (n: number) => validateContent({ ...base, tasks: [...base.tasks, repoTask(`TASK-${n}`)] }, policy).filter((i) => i.rule === "task.id-range");
    expect(at(GENERATED_TASK_ID_FLOOR)).toEqual([]);
    expect(at(GENERATED_TASK_ID_FLOOR + 1)).toHaveLength(1);
  });

  it("TASK reservations never return numbers above the floor, at the floor + 1 boundary and without a prior import (issue 3363)", async () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNodes);
    const token = await env.signIn(7101, "reserver2", { ageDays: 4000, contributions: 500 });
    const top = Math.max(...base.tasks.map((t) => Number(String(t.data.id).slice(5))));
    const counter = (prefix: string) => get<{ next: number }>(env.ctx.db, "SELECT next FROM counters WHERE prefix = ?", prefix)!.next;
    const generatedNext = counter("TASKGEN");

    // The boundary: a counter at floor + 1 would hand out floor + 1 itself. It is repaired at the reservation.
    run(env.ctx.db, "UPDATE counters SET next = ? WHERE prefix = 'TASK'", GENERATED_TASK_ID_FLOOR + 1);
    const r1 = (await (await env.req("POST", "/api/v1/ids/reserve", { token, body: { prefix: "TASK" } })).json()) as { ids: string[] };
    expect(r1.ids).toEqual([`TASK-${String(top + 1).padStart(6, "0")}`]);
    expect(counter("TASKGEN")).toBe(generatedNext); // nothing above the floor was used, so the generated counter stays

    // A counter well past the floor is repaired at the reservation too, with no import in between.
    run(env.ctx.db, "UPDATE counters SET next = ? WHERE prefix = 'TASK'", GENERATED_TASK_ID_FLOOR + 500);
    const r2 = (await (await env.req("POST", "/api/v1/ids/reserve", { token, body: { prefix: "TASK" } })).json()) as { ids: string[] };
    expect(r2.ids).toEqual([`TASK-${String(top + 2).padStart(6, "0")}`]);
    expect(counter("TASKGEN")).toBeGreaterThanOrEqual(GENERATED_TASK_ID_FLOOR + 500);

    // With the floor ID itself in use, a reservation is refused: it never moves into the generated range.
    run(env.ctx.db, "INSERT INTO lease_ids (id, lease, prefix, person, at) VALUES (?, NULL, 'TASK', 7101, ?)", `TASK-${GENERATED_TASK_ID_FLOOR}`, AT);
    run(env.ctx.db, "UPDATE counters SET next = ? WHERE prefix = 'TASK'", GENERATED_TASK_ID_FLOOR + 1);
    const r3 = await env.req("POST", "/api/v1/ids/reserve", { token, body: { prefix: "TASK" } });
    expect(r3.status).toBe(403);
    expect(await r3.json()).toMatchObject({ error: "limit-reached", reason: "task-id-range-exhausted" });
    expect(counter("TASK")).toBe(GENERATED_TASK_ID_FLOOR + 1);
  });
});

describe("repo task with the ID of a generated task", () => {
  /** A generated task holding a repo-range ID, as before the ranges were split. */
  function collide(env: ReturnType<typeof makeEnv>, subject: string, id: string): void {
    run(env.ctx.db, "UPDATE tasks SET id = ? WHERE id = ?", id, generated(env, subject).id);
  }

  it("gets the ID with no leases; the generated task keeps its active and fulfilled leases under a new ID", () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNodes);
    collide(env, "SPC-c1", "TASK-000801");
    lease(env, "LSE-000901", "TASK-000801", 1, "active");
    lease(env, "LSE-000902", "TASK-000801", 2, "fulfilled");
    run(env.ctx.db, "UPDATE tasks SET base_state = 'done' WHERE id = 'TASK-000801'");

    const res = importRepo(env.ctx, "r2", "system:import", { ...withNodes, tasks: [...withNodes.tasks, repoTask("TASK-000801")] });
    expect(res.imported).toBe(1);
    expect(get<Row>(env.ctx.db, "SELECT id, kind, synthetic, subject, title, base_state FROM tasks WHERE id = 'TASK-000801'"))
      .toMatchObject({ kind: "lead-research", synthetic: 0, subject: null, title: "Question TASK-000801", base_state: "open" });
    expect(leasesOn(env, "TASK-000801")).toEqual([]);
    const moved = generated(env, "SPC-c1");
    expect(Number(moved.id.slice(5))).toBeGreaterThan(GENERATED_TASK_ID_FLOOR);
    expect(moved.base_state).toBe("done"); // the generated task is the same task: state kept, not made again
    expect(leasesOn(env, moved.id)).toEqual(["LSE-000901", "LSE-000902"]);
    const audit = allAudit(env.ctx.db).filter((a) => a.op === "task.reid");
    expect(audit).toHaveLength(1);
    expect(audit[0]).toMatchObject({ object: "TASK-000801", reason: "task-id-collision", data: { to: moved.id, kind: "object-review", subject: "SPC-c1", leases: ["LSE-000901", "LSE-000902"] } });
    // Stable from here on.
    expect(importRepo(env.ctx, "r3", "system:import", { ...withNodes, tasks: [...withNodes.tasks, repoTask("TASK-000801")] })).toMatchObject({ imported: 0, synthesized: 0 });
  });

  it("two collisions on the same subject no longer stop the import", () => {
    const env = makeEnv({ root: CONTENT });
    importRepo(env.ctx, "r1", "system:import", withNodes);
    collide(env, "SPC-c1", "TASK-000801");
    collide(env, "SPC-c2", "TASK-000802");
    const r2: RepoContent = { ...withNodes, tasks: [...withNodes.tasks, repoTask("TASK-000801")] };
    importRepo(env.ctx, "r2", "system:import", r2);
    expect(() => importRepo(env.ctx, "r3", "system:import", { ...r2, tasks: [...r2.tasks, repoTask("TASK-000802")] })).not.toThrow();
    expect(all<Row>(env.ctx.db, "SELECT id, kind, synthetic, subject, title, base_state FROM tasks WHERE synthetic = 1 AND kind = 'object-review' AND subject IN ('SPC-c1','SPC-c2')")).toHaveLength(2);
  });

  it("repairs a collision that release 372b570 resolved in place: earlier leases go to the generated task", () => {
    const env = makeEnv({ root: CONTENT });
    const repo: RepoContent = { ...withNodes, tasks: [...withNodes.tasks, repoTask("TASK-003701")] };
    importRepo(env.ctx, "r1", "system:import", repo);
    // State left by the in-place takeover: the repo task holds the ID, the generated task was made again, and the
    // leases issued while the row was the generated task are still on the repo task's ID.
    const at = "2026-12-13T01:56:55.000Z";
    lease(env, "LSE-000911", "TASK-003701", 1, "fulfilled", "object-review", "2026-12-13T01:20:00.000Z");
    lease(env, "LSE-000912", "TASK-003701", 2, "active", "lead-research", "2026-12-13T01:30:00.000Z");
    lease(env, "LSE-000913", "TASK-003701", 3, "active", "lead-research", "2026-12-13T02:10:00.000Z"); // after: the repo task's own
    run(env.ctx.db, "INSERT INTO audit (at, actor, op, object, reason, request_id, data, prev_hash, hash) SELECT ?, 'system:import', 'task.import', 'TASK-003701', 'task-id-collision', 'x', ?, hash, 'h' FROM audit ORDER BY seq DESC LIMIT 1",
      at, JSON.stringify({ replaced: { kind: "object-review", subject: "SPC-c1", round: 1 } }));
    importRepo(env.ctx, "r2", "system:import", repo);
    expect(leasesOn(env, "TASK-003701")).toEqual(["LSE-000913"]);
    expect(leasesOn(env, generated(env, "SPC-c1").id)).toEqual(["LSE-000911", "LSE-000912"]);
    const before = allAudit(env.ctx.db).filter((a) => a.op === "lease.retask").length;
    importRepo(env.ctx, "r3", "system:import", repo);
    expect(allAudit(env.ctx.db).filter((a) => a.op === "lease.retask")).toHaveLength(before);
    expect(before).toBe(1);
  });
});
