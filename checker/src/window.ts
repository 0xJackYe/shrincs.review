// The active task window (ADR 0041; owner direction 2026-12-13): policy and the promotion order. Only a bounded number
// of question tasks is on offer at a time; the rest wait in a backlog that the dispatcher never reads. This file holds
// the parts with no database in them, so the API and the tests share one definition.
import type { Policy } from "./policy.ts";

/** `dispatch.active_window` (policy/dispatch.yaml). */
export interface WindowPolicy {
  enabled: boolean;
  /** Promotion fills the tasks on offer up to this number. */
  size: number;
  /** Promotion starts when fewer than this many windowed tasks are on offer. */
  refill_below: number;
  /** Task kinds the window applies to. Review kinds are never windowed, listed or not. */
  kinds: string[];
  /** The window is checked at most this often (the sweep runs on every next-task call). */
  check_interval_seconds: number;
}

/** The values used when the policy block or a key is absent. Without the block the window is off. */
export const DEFAULT_WINDOW_POLICY: WindowPolicy = { enabled: false, size: 500, refill_below: 300, kinds: ["lead-research"], check_interval_seconds: 15 };

const wholeAtLeast = (v: unknown, min: number, fallback: number): number => (typeof v === "number" && Number.isInteger(v) && v >= min ? v : fallback);

/**
 * The window policy, with unusable values replaced by the defaults. `enabled` is true only when the policy says
 * `enabled: true` and at least one non-review kind is listed. `refill_below` is never above `size`.
 */
export function windowPolicy(policy: Policy): WindowPolicy {
  const raw = (policy.dispatch as Record<string, unknown>).active_window as Partial<Record<keyof WindowPolicy, unknown>> | undefined;
  const review = new Set<string>(policy.leases?.review_kinds ?? []);
  const listed = Array.isArray(raw?.kinds) ? raw.kinds.filter((k): k is string => typeof k === "string") : DEFAULT_WINDOW_POLICY.kinds;
  const kinds = [...new Set(listed)].filter((k) => !review.has(k)).sort();
  const size = wholeAtLeast(raw?.size, 1, DEFAULT_WINDOW_POLICY.size);
  return {
    enabled: raw?.enabled === true && kinds.length > 0,
    size,
    refill_below: Math.min(size, wholeAtLeast(raw?.refill_below, 0, Math.min(size, DEFAULT_WINDOW_POLICY.refill_below))),
    kinds,
    check_interval_seconds: wholeAtLeast(raw?.check_interval_seconds, 0, DEFAULT_WINDOW_POLICY.check_interval_seconds),
  };
}

/** A backlog task that could be promoted. */
export interface WindowCandidate {
  id: string;
  priority: number;
  /** When the task was created in the API (`tasks.available_at`): the earlier, the older. */
  since: string;
  /** The part of the subject the task is about: its first target, or "" when it names none. */
  area: string;
}

/** The area of a task: the first entry of its `targets`. */
export function windowArea(targets: unknown): string {
  return Array.isArray(targets) && typeof targets[0] === "string" ? targets[0] : "";
}

/** Promotion order before the spread: highest priority, then oldest, then lowest ID. */
export function compareWindowCandidates(a: WindowCandidate, b: WindowCandidate): number {
  return b.priority - a.priority || (a.since < b.since ? -1 : a.since > b.since ? 1 : 0) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
}

/**
 * Which backlog tasks to promote, in order: at most `need` of `candidates`.
 *
 * Priority decides first: no task is taken while a candidate of a higher priority is left. Among the candidates of
 * one priority the choice is spread over areas: each pick goes to the area that has the fewest tasks on offer so far
 * (`load`: the tasks already on offer per area, to which every pick is added), and within that area to the oldest
 * task. Areas that are level are taken in the order of their oldest candidate. The result depends on nothing but the
 * arguments, so a promotion can be recomputed.
 */
export function pickPromotions(candidates: readonly WindowCandidate[], need: number, load: ReadonlyMap<string, number> = new Map()): string[] {
  const picked: string[] = [];
  if (!(need > 0)) return picked;
  const onOffer = new Map(load);
  const sorted = [...candidates].sort(compareWindowCandidates);
  let i = 0;
  while (i < sorted.length && picked.length < need) {
    const priority = (sorted[i] as WindowCandidate).priority;
    // One priority at a time: a queue per area, each oldest first, areas in the order of their oldest candidate.
    const queues = new Map<string, WindowCandidate[]>();
    for (; i < sorted.length && (sorted[i] as WindowCandidate).priority === priority; i++) {
      const c = sorted[i] as WindowCandidate;
      const q = queues.get(c.area);
      if (q) q.push(c);
      else queues.set(c.area, [c]);
    }
    const heads = new Map<string, number>([...queues.keys()].map((a) => [a, 0]));
    while (picked.length < need && heads.size > 0) {
      let best: string | null = null;
      let bestLoad = Infinity;
      for (const area of heads.keys()) {
        const n = onOffer.get(area) ?? 0;
        if (n < bestLoad) { best = area; bestLoad = n; }
      }
      const area = best as string;
      const q = queues.get(area) as WindowCandidate[];
      const at = heads.get(area) as number;
      picked.push((q[at] as WindowCandidate).id);
      onOffer.set(area, bestLoad + 1);
      if (at + 1 < q.length) heads.set(area, at + 1);
      else heads.delete(area);
    }
  }
  return picked;
}
