// The active task window (ADR 0041; owner direction 2026-12-13): policy and the promotion order. Only a bounded number
// of question tasks is on offer at a time; the rest wait in a backlog that the dispatcher never reads. This file holds
// the parts with no database in them, so the API and the tests share one definition.
import { classifyTargetIdStratum, strataPolicy } from "./knowledge-web.ts";
import { STRATA, type Stratum } from "./model.ts";
import type { Policy, StrataPolicy } from "./policy.ts";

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
  /** Optional target stratum shares when spreading promoted backlog tasks across areas. */
  stratum_weights?: Partial<Record<Stratum, number>>;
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
  let stratumWeights: Partial<Record<Stratum, number>> | undefined;
  if (raw?.stratum_weights && typeof raw.stratum_weights === "object" && !Array.isArray(raw.stratum_weights)) {
    const clean: Partial<Record<Stratum, number>> = {};
    for (const s of STRATA) {
      const v = (raw.stratum_weights as Record<string, unknown>)[s];
      if (typeof v === "number" && Number.isFinite(v) && v > 0) clean[s] = v;
    }
    if (Object.keys(clean).length > 0) stratumWeights = clean;
  }
  return {
    enabled: raw?.enabled === true && kinds.length > 0,
    size,
    refill_below: Math.min(size, wholeAtLeast(raw?.refill_below, 0, Math.min(size, DEFAULT_WINDOW_POLICY.refill_below))),
    kinds,
    check_interval_seconds: wholeAtLeast(raw?.check_interval_seconds, 0, DEFAULT_WINDOW_POLICY.check_interval_seconds),
    ...(stratumWeights ? { stratum_weights: stratumWeights } : {}),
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

export interface PickPromotionsOptions {
  stratumWeights?: Partial<Record<Stratum, number>>;
  strataPolicy?: StrataPolicy;
}

/**
 * Which backlog tasks to promote, in order: at most `need` of `candidates`.
 *
 * Priority decides first: no task is taken while a candidate of a higher priority is left. Among the candidates of
 * one priority the choice is spread over areas (and, when `opts.stratumWeights` is configured, balanced across the
 * 4 strata proportionally to their target weights first so high-area-count auxiliary repos never crowd out Core tasks).
 * The result depends on nothing but the arguments, so a promotion can be recomputed.
 */
const isCoreLibraryAuxArea = (area: string): boolean =>
  area === "IMP-net-wallet"
  || area.startsWith("COD-net-wallet-")
  || area === "IMP-net-miniscript"
  || area.startsWith("COD-net-miniscript-")
  || /^PIN-R\d+-net-(?:wallet|miniscript)$/.test(area);

export function pickPromotions(
  candidates: readonly WindowCandidate[],
  need: number,
  load: ReadonlyMap<string, number> = new Map(),
  opts: PickPromotionsOptions = {},
): string[] {
  const picked: string[] = [];
  if (!(need > 0)) return picked;
  const onOffer = new Map(load);
  const sp = opts.strataPolicy ?? strataPolicy(undefined);
  const weights = opts.stratumWeights && Object.keys(opts.stratumWeights).length > 0 ? opts.stratumWeights : undefined;
  const areaStratum = new Map<string, Stratum>();
  const stratumOf = (area: string): Stratum => {
    let s = areaStratum.get(area);
    if (!s) {
      s = classifyTargetIdStratum(area, sp);
      areaStratum.set(area, s);
    }
    return s;
  };
  const stratumOnOffer = new Map<Stratum, number>();
  if (weights) {
    for (const [area, n] of onOffer) {
      const s = stratumOf(area);
      stratumOnOffer.set(s, (stratumOnOffer.get(s) ?? 0) + n);
    }
  }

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
      let targetStratum: Stratum | null = null;
      if (weights) {
        let bestRatio = Infinity;
        for (const area of heads.keys()) {
          const s = stratumOf(area);
          const w = weights[s] ?? 0;
          const ratio = w > 0 ? (stratumOnOffer.get(s) ?? 0) / w : Infinity;
          if (ratio < bestRatio - 1e-9) {
            bestRatio = ratio;
            targetStratum = s;
          }
        }
      }
      let hasCoreLibAux = false;
      for (const area of heads.keys()) {
        if (stratumOf(area) === "auxiliary-apps" && isCoreLibraryAuxArea(area)) {
          hasCoreLibAux = true;
          break;
        }
      }
      let best: string | null = null;
      let bestLoad = Infinity;
      for (const area of heads.keys()) {
        if (targetStratum !== null && stratumOf(area) !== targetStratum) continue;
        if (hasCoreLibAux && stratumOf(area) === "auxiliary-apps" && !isCoreLibraryAuxArea(area)) continue;
        const n = onOffer.get(area) ?? 0;
        if (n < bestLoad) { best = area; bestLoad = n; }
      }
      const area = best as string;
      const q = queues.get(area) as WindowCandidate[];
      const at = heads.get(area) as number;
      picked.push((q[at] as WindowCandidate).id);
      onOffer.set(area, bestLoad + 1);
      if (weights) {
        const s = stratumOf(area);
        stratumOnOffer.set(s, (stratumOnOffer.get(s) ?? 0) + 1);
      }
      if (at + 1 < q.length) heads.set(area, at + 1);
      else heads.delete(area);
    }
  }
  return picked;
}
