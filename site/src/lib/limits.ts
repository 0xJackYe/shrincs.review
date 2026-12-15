// The "limits" object of the task API's status report, turned into tables for /status/ (UX audit item 6: the page
// used to print it as raw JSON). The API sends { tiers: { T0: { leases, ... }, ... }, rates: {...}, leases: {...} };
// older snapshots send flat keys such as "T1_leases". Both become one tier table (tiers as rows, limits as columns);
// everything else becomes groups of "key, value" rows. Nothing is ever printed as JSON.

export interface TierTable {
  /** The limit keys, in first-seen order. */
  columns: { key: string; label: string }[];
  rows: { tier: string; label: string; cells: string[] }[];
}

export interface LimitGroup {
  key: string;
  title: string;
  /** The policy key (a dotted path below the group) and its value as text. */
  rows: { key: string; value: string }[];
}

export interface LimitsView {
  tiers: TierTable | null;
  groups: LimitGroup[];
}

const TIER_KEY = /^(T\d+|E|M)$/;
const FLAT_TIER_KEY = /^(T\d+|E|M)_(.+)$/;
const TIER_ORDER = ["T0", "T1", "T2", "T3", "T4", "T5", "E", "M"];

const TIER_LABELS: Record<string, string> = { E: "Expert badge", M: "Maintainer" };
const COLUMN_LABELS: Record<string, string> = {
  leases: "Concurrent leases",
  open_prs: "Open pull requests",
  submissions_per_day: "Submissions per UTC day",
};
const GROUP_TITLES: Record<string, string> = { rates: "Rate limits", leases: "Lease rules" };

const isRecord = (v: unknown): v is Record<string, unknown> => typeof v === "object" && v !== null && !Array.isArray(v);

/** "submissions_per_day" -> "Submissions per day". */
export function humanize(key: string): string {
  const words = key.replace(/[_-]+/g, " ").trim();
  return words.charAt(0).toUpperCase() + words.slice(1);
}

export const tierLabel = (tier: string): string => TIER_LABELS[tier] ?? tier;

/** A scalar as text. `empty` is what a null says: "no cap" in the tier table, "none" elsewhere. */
function text(v: unknown, empty: string): string {
  if (v === null || v === undefined) return empty;
  if (typeof v === "boolean") return v ? "yes" : "no";
  if (typeof v === "number") return Number.isFinite(v) ? String(v) : empty;
  if (Array.isArray(v)) return v.length === 0 ? empty : v.map((x) => text(x, empty)).join(", ");
  if (isRecord(v)) return Object.entries(v).map(([k, x]) => `${k}: ${text(x, empty)}`).join("; ");
  return String(v);
}

/** Nested objects become dotted keys: { backoff: { cap_seconds: 900 } } -> "backoff.cap_seconds", "900". */
function flatten(obj: Record<string, unknown>, prefix = ""): { key: string; value: string }[] {
  return Object.entries(obj).flatMap(([k, v]) => (isRecord(v) ? flatten(v, `${prefix}${k}.`) : [{ key: `${prefix}${k}`, value: text(v, "none") }]));
}

const tierRank = (t: string) => { const i = TIER_ORDER.indexOf(t); return i === -1 ? TIER_ORDER.length : i; };

export function limitsView(limits: Record<string, unknown> | null | undefined): LimitsView {
  const src = isRecord(limits) ? limits : {};
  const perTier = new Map<string, Record<string, unknown>>();
  const put = (tier: string, key: string, value: unknown) => perTier.set(tier, { ...perTier.get(tier), [key]: value });
  const rest: Record<string, unknown> = {};

  for (const [k, v] of Object.entries(src)) {
    const flat = FLAT_TIER_KEY.exec(k);
    if (k === "tiers" && isRecord(v)) {
      for (const [tier, vals] of Object.entries(v)) {
        if (isRecord(vals)) for (const [key, value] of Object.entries(vals)) put(tier, key, value);
        else put(tier, "value", vals);
      }
    } else if (TIER_KEY.test(k) && isRecord(v)) {
      for (const [key, value] of Object.entries(v)) put(k, key, value);
    } else if (flat && !isRecord(v)) {
      put(flat[1]!, flat[2]!, v);
    } else {
      rest[k] = v;
    }
  }

  let tiers: TierTable | null = null;
  if (perTier.size > 0) {
    const names = [...perTier.keys()].sort((a, b) => tierRank(a) - tierRank(b) || a.localeCompare(b));
    const keys = [...new Set(names.flatMap((t) => Object.keys(perTier.get(t)!)))];
    tiers = {
      columns: keys.map((key) => ({ key, label: COLUMN_LABELS[key] ?? humanize(key) })),
      // A key the tier does not have is "not set"; a key that is null is "no cap" (the maintainers' daily cap).
      rows: names.map((tier) => ({ tier, label: tierLabel(tier), cells: keys.map((key) => (key in perTier.get(tier)! ? text(perTier.get(tier)![key], "no cap") : "not set")) })),
    };
  }

  const groups: LimitGroup[] = [];
  const loose = Object.entries(rest).filter(([, v]) => !isRecord(v));
  if (loose.length > 0) groups.push({ key: "general", title: "Other limits", rows: loose.map(([key, v]) => ({ key, value: text(v, "none") })) });
  for (const [k, v] of Object.entries(rest)) {
    if (!isRecord(v)) continue;
    const rows = flatten(v);
    if (rows.length > 0) groups.push({ key: k, title: GROUP_TITLES[k] ?? humanize(k), rows });
  }
  return { tiers, groups };
}
