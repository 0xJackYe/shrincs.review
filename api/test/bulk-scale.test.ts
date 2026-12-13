// Bulk-query scaling test: dispatch, snapshot, tasks list and queue summary stay fast with 10,000+ tasks.
import { describe, expect, it } from "vitest";
import { queueSnapshot } from "../src/internal.ts";
import { buildSnapshot } from "../src/snapshot.ts";
import { allTasksPublic } from "../src/tasks.ts";
import type { Policy } from "@shrincs/checker";
import { AGENT, POLICY, makeEnv } from "./helpers.ts";

// The active task window (ADR 0041) is off here: this test is about the bulk queries when every open task is on
// offer, which is still the path for a deployment with the window switched off. api/test/active-window.test.ts covers
// the same scale with the window on, where next-task reads the active tasks only.
const WINDOW_OFF: Policy = (() => {
  const p = structuredClone(POLICY) as Policy;
  (p.dispatch as Record<string, unknown>).active_window = { ...((p.dispatch as Record<string, unknown>).active_window as object), enabled: false };
  return p;
})();

describe("bulk-query scaling (10,000 open tasks)", () => {
  it("keeps next-task, snapshot, queue and task listing fast at 10,000+ open tasks", async () => {
    const env = makeEnv({ policy: WINDOW_OFF });
    const stmt = env.ctx.db.prepare(
      `INSERT INTO tasks (id, kind, title, scope, scope_by_maintainer, targets, baseline, pins, skill_track, min_tier, tools, slots, badge_slots, priority, points_basis, deliverable, base_state, synthetic, available_at, flagged, imported_at)
       VALUES (?, 'lead-research', 'Question', 'Scope', 0, '["SPC-abstract"]', 'R1', '[]', 'general', 'T1', '["none"]', 1, 0, ?, 'by-outcome', 'd', 'open', 0, '2026-12-01T00:00:00Z', 0, '2026-12-01T00:00:00Z')`,
    );
    env.ctx.db.exec("BEGIN");
    for (let i = 1; i <= 10_000; i++) {
      stmt.run(`TASK-${String(10_000 + i).padStart(6, "0")}`, 55 + (i % 10));
    }
    env.ctx.db.exec("COMMIT");

    const token = await env.signIn(9_900_001, "scale-tester");

    const t0 = performance.now();
    const nextRes = await env.req("POST", "/api/v1/leases/next", { token, body: { agent: AGENT } });
    const nextMs = performance.now() - t0;
    expect(nextRes.status).toBe(200);
    expect(nextMs).toBeLessThan(1500);

    const t1 = performance.now();
    const q = queueSnapshot(env.ctx);
    const queueMs = performance.now() - t1;
    expect(q.open_tasks).toBeGreaterThanOrEqual(10_000);
    expect(queueMs).toBeLessThan(1000);

    const t2 = performance.now();
    const tasks = allTasksPublic(env.ctx);
    const tasksMs = performance.now() - t2;
    expect(tasks.length).toBeGreaterThanOrEqual(10_000);
    expect(tasksMs).toBeLessThan(1500);

    const t3 = performance.now();
    const snap = buildSnapshot(env.ctx);
    const snapMs = performance.now() - t3;
    expect(snap.tasks.length).toBeGreaterThanOrEqual(10_000);
    expect(snapMs).toBeLessThan(1500);
  });
});
