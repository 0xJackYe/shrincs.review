// Throughput profiles (ADR 0020): named per-person capacity limits (policy/throughput.yaml) assigned by
// governance/throughput.yaml. Pure functions shared by the checker (validation) and the Task API (enforcement).
// A profile only ever raises throughput; it never touches quorum, independence, points, eligibility or probation.
import { checkControlChars, date, int, object, opt, req, str, type VCtx } from "./fields.ts";
import { err, type Issue } from "./issues.ts";
import type { GovernanceRoster } from "./model.ts";
import type { Policy } from "./policy.ts";

/** Every limit a profile may set. Counts are "at most N"; *_interval_seconds are "at least N seconds apart". */
export const THROUGHPUT_KEYS = [
  "leases",
  "open_prs",
  "submissions_per_day",
  "contributor_mutations_per_minute",
  "next_task_min_interval_seconds",
  "heartbeat_min_interval_seconds",
  "questions_per_day",
  "pushes_per_hour",
  "job_quota_per_day",
  "follow_ups_per_window",
] as const;
export type ThroughputKey = (typeof THROUGHPUT_KEYS)[number];

/** Keys where a smaller value is more throughput. */
export const INTERVAL_KEYS: ReadonlySet<ThroughputKey> = new Set(["next_task_min_interval_seconds", "heartbeat_min_interval_seconds"]);

/** Tiers a profile can apply to. T0 is excluded (a profile has no effect there); M has its own limits. */
export const PROFILE_TIERS = ["T1", "T2", "T3", "E"] as const;

/** Longest term of one assignment, granted_at to expires. */
export const MAX_TERM_DAYS = 366;

/** Resolved limits. `null` means unlimited (M's submissions_per_day). */
export type ThroughputLimits = Record<ThroughputKey, number | null>;

export interface ThroughputPolicy {
  version: string;
  profiles: Record<string, Partial<Record<ThroughputKey, number>>>;
}

export interface ThroughputGrant {
  id: number;
  login?: string;
  profile: string;
  reason: string;
  granted_by: string;
  granted_at: string;
  expires: string;
}

const PROFILE_NAME = /^[a-z][a-z0-9-]{0,31}$/;
const RATE_DEFAULTS: Record<Exclude<ThroughputKey, "leases" | "open_prs" | "submissions_per_day">, number> = {
  contributor_mutations_per_minute: 30,
  next_task_min_interval_seconds: 10,
  heartbeat_min_interval_seconds: 300,
  questions_per_day: 10,
  pushes_per_hour: 20,
  job_quota_per_day: 5,
  follow_ups_per_window: 10,
};

export function throughputPolicy(policy: Policy): ThroughputPolicy {
  const t = policy.throughput as ThroughputPolicy | undefined;
  return { version: t?.version ?? "throughput-0", profiles: t?.profiles ?? {} };
}

/** The defaults for one limits key (T0-T5, E, M): tier values from tiers.yaml, rate values from tiers.yaml `tier_rates` or rates.yaml. */
export function tierDefaults(policy: Policy, limitsKey: string): ThroughputLimits {
  const tier = policy.tiers?.tiers?.[limitsKey] ?? { leases: 0, open_prs: 0, submissions_per_day: 0 };
  const tierRates = ((policy.tiers as { tier_rates?: Record<string, Record<string, unknown>> } | undefined)?.tier_rates?.[limitsKey] ?? {}) as Record<string, unknown>;
  const rates = (policy.rates ?? {}) as Record<string, unknown>;
  const rate = (k: keyof typeof RATE_DEFAULTS): number => {
    if (typeof tierRates[k] === "number") return tierRates[k] as number;
    return typeof rates[k] === "number" ? (rates[k] as number) : RATE_DEFAULTS[k];
  };
  const followUps = rates.follow_ups as { per_person_window?: unknown } | undefined;
  const followUpsPerWindow =
    typeof tierRates.follow_ups_per_window === "number"
      ? (tierRates.follow_ups_per_window as number)
      : typeof followUps?.per_person_window === "number"
        ? followUps.per_person_window
        : RATE_DEFAULTS.follow_ups_per_window;
  return {
    leases: tier.leases,
    open_prs: tier.open_prs,
    submissions_per_day: tier.submissions_per_day,
    contributor_mutations_per_minute: rate("contributor_mutations_per_minute"),
    next_task_min_interval_seconds: rate("next_task_min_interval_seconds"),
    heartbeat_min_interval_seconds: rate("heartbeat_min_interval_seconds"),
    questions_per_day: rate("questions_per_day"),
    pushes_per_hour: rate("pushes_per_hour"),
    job_quota_per_day: rate("job_quota_per_day"),
    follow_ups_per_window: followUpsPerWindow,
  };
}

/** The most generous default among the tiers a profile can apply to: the floor every profile value must meet. */
export function profileFloor(policy: Policy): ThroughputLimits {
  const out = tierDefaults(policy, PROFILE_TIERS[0]);
  for (const t of PROFILE_TIERS.slice(1)) {
    const d = tierDefaults(policy, t);
    for (const k of THROUGHPUT_KEYS) {
      const a = out[k];
      const b = d[k];
      if (a === null || b === null) out[k] = null;
      else out[k] = INTERVAL_KEYS.has(k) ? Math.min(a, b) : Math.max(a, b);
    }
  }
  return out;
}

/** UTC day (YYYY-MM-DD) of a date or date-time string or a Date; "" when unparseable. */
function day(v: string | Date): string {
  const d = typeof v === "string" ? new Date(Date.parse(/^\d{4}-\d{2}-\d{2}$/.test(v) ? `${v}T00:00:00Z` : v)) : v;
  return Number.isNaN(d.getTime()) ? "" : d.toISOString().slice(0, 10);
}

/**
 * The assignment for `id` and whether it is in force at `now`: active from granted_at up to, not including, the
 * expires day (UTC). Returns null when there is none or it has not started yet.
 */
export function throughputGrant(g: GovernanceRoster, id: number, now: Date): { grant: ThroughputGrant; active: boolean } | null {
  const grant = (g.throughput ?? []).find((e) => e.id === id);
  if (!grant) return null;
  const today = day(now);
  const from = day(String(grant.granted_at));
  if (!from || today < from) return null; // not started (or unreadable: the file is validated in CI)
  const to = day(String(grant.expires));
  return { grant, active: !!to && today < to };
}

/**
 * Limits for a person with `limitsKey` under `profile` (or none). A profile value replaces the default only when it
 * is more generous, so a profile can never lower a limit even if the file were wrong. No effect at T0.
 */
export function resolveThroughput(policy: Policy, limitsKey: string, profile: string | null): ThroughputLimits {
  const out = tierDefaults(policy, limitsKey);
  const values = profile && limitsKey !== "T0" ? throughputPolicy(policy).profiles[profile] : undefined;
  if (!values) return out;
  for (const k of THROUGHPUT_KEYS) {
    const v = values[k];
    const d = out[k];
    if (typeof v !== "number" || d === null) continue;
    out[k] = INTERVAL_KEYS.has(k) ? Math.min(d, v) : Math.max(d, v);
  }
  return out;
}

const GRANT = object(
  { id: req(int(1)), login: opt(str), profile: req(str), reason: req(str), granted_by: req(str), granted_at: req(date), expires: req(date) },
  { closed: true },
);

/** Rules throughput.*: profile shape and floors, and the assignments in governance/throughput.yaml. */
export function validateThroughput(policy: Policy, g: GovernanceRoster): Issue[] {
  const out: Issue[] = [];
  const pPath = "policy/throughput.yaml";
  const raw = policy.throughput as unknown as Record<string, unknown> | undefined;
  const profiles = (raw?.profiles ?? {}) as Record<string, unknown>;
  if (raw && (typeof raw.version !== "string" || !raw.version)) out.push(err(pPath, "throughput.policy-shape", "version: must be a non-empty string"));
  if (raw && (raw.profiles === null || typeof raw.profiles !== "object" || Array.isArray(raw.profiles))) {
    out.push(err(pPath, "throughput.policy-shape", "profiles: must be a mapping of profile name to limits"));
  } else {
    const floor = profileFloor(policy);
    for (const [name, values] of Object.entries(profiles)) {
      if (!PROFILE_NAME.test(name)) out.push(err(pPath, "throughput.policy-shape", `profiles.${name}: name must be a lowercase slug`));
      if (values === null || typeof values !== "object" || Array.isArray(values)) {
        out.push(err(pPath, "throughput.policy-shape", `profiles.${name}: must be a mapping of limit to value`));
        continue;
      }
      for (const [k, v] of Object.entries(values as Record<string, unknown>)) {
        const f = `profiles.${name}.${k}`;
        if (!(THROUGHPUT_KEYS as readonly string[]).includes(k)) {
          out.push(err(pPath, "throughput.unknown-limit", `${f}: not a throughput limit (allowed: ${THROUGHPUT_KEYS.join(", ")})`));
          continue;
        }
        if (typeof v !== "number" || !Number.isInteger(v) || v < 1) {
          out.push(err(pPath, "throughput.policy-shape", `${f}: must be a positive integer`));
          continue;
        }
        const min = floor[k as ThroughputKey];
        if (min === null) continue;
        if (INTERVAL_KEYS.has(k as ThroughputKey) ? v > min : v < min) {
          out.push(err(pPath, "throughput.below-default", `${f}: ${v} is ${INTERVAL_KEYS.has(k as ThroughputKey) ? "slower than" : "below"} the default ${min} (a profile never lowers a limit for T1-T3 or E)`));
        }
      }
    }
  }
  const gPath = "governance/throughput.yaml";
  const list = g.throughput as unknown;
  if (list === undefined) return out;
  const c: VCtx = { path: gPath, out };
  checkControlChars(list, c, "throughput");
  if (!Array.isArray(list)) {
    out.push(err(gPath, "schema.type", "throughput: must be a list"));
    return out;
  }
  const seen = new Set<number>();
  list.forEach((e: unknown, i) => {
    const before = out.length;
    GRANT(e, c, `throughput[${i}]`);
    if (out.length > before || !e || typeof e !== "object") return;
    const x = e as ThroughputGrant;
    if (seen.has(x.id)) out.push(err(gPath, "throughput.duplicate-id", `throughput[${i}]: id ${x.id} already has an entry (one per id)`));
    seen.add(x.id);
    if (!Object.hasOwn(profiles, x.profile)) out.push(err(gPath, "throughput.unknown-profile", `throughput[${i}]: profile "${x.profile}" is not defined in ${pPath}`));
    const from = Date.parse(`${day(x.granted_at)}T00:00:00Z`);
    const to = Date.parse(`${day(x.expires)}T00:00:00Z`);
    if (to <= from) out.push(err(gPath, "throughput.expiry", `throughput[${i}]: expires must be after granted_at`));
    else if ((to - from) / 86_400_000 > MAX_TERM_DAYS) out.push(err(gPath, "throughput.expiry", `throughput[${i}]: term over ${MAX_TERM_DAYS} days; renew with a new PR instead`));
  });
  return out;
}
