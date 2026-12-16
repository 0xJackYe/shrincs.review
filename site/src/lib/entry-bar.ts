// The entry-bar sentence shown beside the join line and on /join/ (ADR 0019), from policy/tiers.yaml `entry_bar`.
// Pure, so it can be tested without loading the repository.

export interface EntryBar { account_age_days?: number; min_contributions?: number; min_distinct_months?: number; window_days?: [number, number] }

/** A requirement that is absent, 0 or not a positive number is not in force (as in rust-api/src/people.rs). */
const inForce = (n: unknown): n is number => typeof n === "number" && Number.isFinite(n) && n > 0;
const count = (n: number, one: string, many: string): string => `${n} ${n === 1 ? one : many}`;

/** One plain-English sentence stating the requirements in force. A requirement that is not in force is left out. */
export interface NewAccountRule { under_days?: number; lease_total?: number }

/** One sentence on the new-account allowance (policy/tiers.yaml `new_account`), or "" when it is not in force. */
export function newAccountText(r: NewAccountRule | undefined): string {
  if (!r || !inForce(r.under_days) || !inForce(r.lease_total)) return "";
  return `An account under ${count(r.under_days, "day", "days")} old can take ${count(r.lease_total, "task", "tasks")} in all, until one of its outputs is accepted or a maintainer extends the limit.`;
}

export function entryBarText(b: EntryBar): string {
  const parts: string[] = [];
  if (inForce(b.account_age_days)) parts.push(`be at least ${count(b.account_age_days, "day", "days")} old`);
  const months = inForce(b.min_distinct_months) ? b.min_distinct_months : 0;
  // A months requirement alone still means one contribution in each of those months.
  const contributions = Math.max(inForce(b.min_contributions) ? b.min_contributions : 0, months);
  if (contributions > 0) {
    const window = inForce(b.window_days?.[1]) ? ` in the past ${count(b.window_days![1], "day", "days")}` : "";
    const spread = months > 1 ? `, spread over at least ${months} different calendar months` : "";
    parts.push(`have at least ${count(contributions, "public contribution", "public contributions")}${window}${spread}`);
  }
  if (!parts.length) return "Any GitHub account can claim tasks.";
  return `To claim tasks, your GitHub account must ${parts.join(" and ")}.`;
}
