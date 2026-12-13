// Maintainer controls: pauses (global/kind/task), mode (REQ-1312), caps, tier overrides, clusters.
import type { Ctx } from "./context.ts";
import { all, get, run } from "./db.ts";
import { parseJson } from "./util.ts";

export interface ControlRow<T> {
  scope: string;
  value: T;
  reason: string;
  by: string;
  at: string;
}

export function getControl<T>(ctx: Ctx, scope: string): ControlRow<T> | null {
  const r = get<{ scope: string; value: string; reason: string; by: string; at: string }>(ctx.db, "SELECT * FROM controls WHERE scope = ?", scope);
  return r ? { ...r, value: parseJson<T>(r.value, {} as T) } : null;
}

export function setControl(ctx: Ctx, scope: string, value: unknown, reason: string, by: string): void {
  run(
    ctx.db,
    "INSERT INTO controls (scope, value, reason, by, at) VALUES (?,?,?,?,?) ON CONFLICT(scope) DO UPDATE SET value = excluded.value, reason = excluded.reason, by = excluded.by, at = excluded.at",
    scope, JSON.stringify(value), reason, by, ctx.now().toISOString(),
  );
}

export function deleteControl(ctx: Ctx, scope: string): void {
  run(ctx.db, "DELETE FROM controls WHERE scope = ?", scope);
}

export type Mode = "normal" | "paused" | "degraded-no-leases";

export function mode(ctx: Ctx): Mode {
  if (getControl(ctx, "pause:global")) return "paused";
  const m = getControl<{ mode: Mode }>(ctx, "mode");
  return m?.value.mode ?? "normal";
}

export function pauses(ctx: Ctx): { scope: string; reason: string; since: string }[] {
  return all<{ scope: string; reason: string; at: string }>(ctx.db, "SELECT scope, reason, at FROM controls WHERE scope LIKE 'pause:%' ORDER BY scope")
    .map((r) => ({ scope: r.scope.slice("pause:".length), reason: r.reason, since: r.at }));
}

export function isPaused(ctx: Ctx, kind: string, taskId: string): boolean {
  return !!(getControl(ctx, "pause:global") || getControl(ctx, `pause:kind:${kind}`) || getControl(ctx, `pause:task:${taskId}`));
}

/** Bulk pause snapshot for hot loops (`dispatchableTasks`), equivalent to calling `isPaused` per task. */
export function pausedScopes(ctx: Ctx): { global: boolean; kinds: Set<string>; tasks: Set<string> } {
  const rows = all<{ scope: string }>(ctx.db, "SELECT scope FROM controls WHERE scope LIKE 'pause:%'");
  let global = false;
  const kinds = new Set<string>();
  const tasks = new Set<string>();
  for (const r of rows) {
    if (r.scope === "pause:global") global = true;
    else if (r.scope.startsWith("pause:kind:")) kinds.add(r.scope.slice("pause:kind:".length));
    else if (r.scope.startsWith("pause:task:")) tasks.add(r.scope.slice("pause:task:".length));
  }
  return { global, kinds, tasks };
}

export function clusters(ctx: Ctx): number[][] {
  return all<{ value: string }>(ctx.db, "SELECT value FROM controls WHERE scope LIKE 'cluster:%'").map((r) => parseJson<{ members: number[] }>(r.value, { members: [] }).members);
}
