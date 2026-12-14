// Pull request state, checked against GitHub (issues 4539, 16785, 17658, 20850). The `prs` table is fed by webhook
// events only. When a `pr.merged` or `pr.closed` event never arrives (the API was restarting, a delivery was dropped),
// the row stays `open` for good: a pull request that failed a check once stays on its author's attention list and
// blocks new leases after `attention_block_hours`, and a task whose work merged stays `awaiting-outcome`. Nothing the
// author can do clears it. This worker asks GitHub for the state of a few recorded-open pull requests on a timer and
// applies the `pr.merged` or `pr.closed` event that was missed. Reads only: `GET /repos/<repo>/pulls/<n>`.
import type { Ctx } from "./context.ts";
import { all } from "./db.ts";
import { GITHUB_TIMEOUT_MS, type ReadCredential } from "./github.ts";
import { handleEvent } from "./ops.ts";
import { MIN, iso } from "./util.ts";

export interface PullState {
  state: "open" | "closed";
  merged: boolean;
  merged_at: string | null;
}

/** Read-only access to pull request state. Injectable for tests. `null`: GitHub has no such pull request. */
export interface PullReader {
  pull(pr: number, signal?: AbortSignal): Promise<PullState | null>;
  /**
   * Optional bulk listing of all currently open PR numbers on GitHub. When available, recorded-open rows still in this
   * set are marked checked without spending one REST call per open PR, reserving per-PR lookups for rows that closed.
   */
  openPullNumbers?(signal?: AbortSignal): Promise<ReadonlySet<number> | null>;
}

/** Thrown by a reader when GitHub refuses for now (rate limit, outage): the pass stops and the next one retries. */
export class PullReadUnavailable extends Error {
  override name = "PullReadUnavailable";
}

export const PR_RECONCILE = {
  /** Pull requests looked up individually per pass when no bulk open-PR set rules them out. */
  batch: 200,
  /** A row is left alone this long after its last event, so a webhook on its way is not raced. */
  settleMs: 3 * MIN,
  /** A pull request GitHub reported as still open is not asked about again for this long. */
  recheckMs: 20 * MIN,
  /** Seconds between passes. */
  intervalSeconds: 180,
} as const;

/** Maximum 100-row REST pages walked by `GitHubPullReader.openPullNumbers` (4,000 open PRs). */
export const MAX_OPEN_PULL_PAGES = 40;

/** When each pull request was last seen open on GitHub, by this process. Lost on restart: the order starts over. */
export type CheckedAt = Map<number, number>;

/**
 * Recorded-open pull requests to ask GitHub about, most urgent first: those on an attention list (`failing_since`),
 * then closing submissions of fulfilled leases (the task waits on them), then the rest; within a class the least
 * recently touched row first. Rows touched in the last `settleMs` and rows seen open in the last `recheckMs` wait.
 */
export function reconcileCandidates(ctx: Ctx, checked: CheckedAt, limit: number = PR_RECONCILE.batch): number[] {
  const now = ctx.now().getTime();
  const rows = all<{ pr: number }>(ctx.db,
    `SELECT p.pr FROM prs p WHERE p.state = 'open' AND p.updated_at < ?
     ORDER BY CASE
       WHEN p.failing_since IS NOT NULL THEN 0
       WHEN EXISTS (SELECT 1 FROM submissions s JOIN leases l ON l.id = s.lease WHERE s.pr = p.pr AND s.closing = 1 AND l.state = 'fulfilled') THEN 1
       ELSE 2 END, p.updated_at, p.pr`, iso(new Date(now - PR_RECONCILE.settleMs)));
  const out: number[] = [];
  for (const { pr } of rows) {
    const at = checked.get(pr);
    if (at !== undefined && now - at < PR_RECONCILE.recheckMs && now >= at) continue;
    out.push(pr);
    if (out.length >= limit) break;
  }
  return out;
}

export interface ReconcileResult {
  asked: number;
  merged: number[];
  closed: number[];
  /** Lookups that failed; the pass stops at the first one. */
  failed: number;
}

/**
 * One pass. Each lookup awaits GitHub; each state change is the same synchronous `pr.merged` / `pr.closed` event the
 * webhook would have posted, applied only if the row is still `open` when the answer arrives. Never throws.
 */
export async function reconcilePrs(ctx: Ctx, reader: PullReader, checked: CheckedAt, signal?: AbortSignal, log: (line: string) => void = console.log): Promise<ReconcileResult> {
  const res: ReconcileResult = { asked: 0, merged: [], closed: [], failed: 0 };
  const allCandidates = reconcileCandidates(ctx, checked, Number.MAX_SAFE_INTEGER);
  if (!allCandidates.length || signal?.aborted) return res;
  let toAsk = allCandidates.slice(0, PR_RECONCILE.batch);
  if (reader.openPullNumbers && allCandidates.length > 25) {
    const openSet = await reader.openPullNumbers(signal).catch(() => null);
    if (signal?.aborted) return res;
    if (openSet) {
      const checkedAt = ctx.now().getTime();
      const missing: number[] = [];
      for (const pr of allCandidates) {
        if (openSet.has(pr)) checked.set(pr, checkedAt);
        else missing.push(pr);
      }
      toAsk = missing.slice(0, PR_RECONCILE.batch);
    }
  }
  for (const pr of toAsk) {
    if (signal?.aborted) break;
    let live: PullState | null;
    try {
      res.asked++;
      live = await reader.pull(pr, signal);
    } catch {
      res.failed++;
      break;
    }
    if (signal?.aborted) break;
    const requestId = `pr-reconcile-${pr}-${ctx.now().getTime()}`;
    try {
      if (!live || live.state === "open") {
        checked.set(pr, ctx.now().getTime());
        continue;
      }
      checked.delete(pr);
      // A webhook may have arrived while GitHub answered.
      const row = all<{ state: string }>(ctx.db, "SELECT state FROM prs WHERE pr = ?", pr)[0];
      if (row?.state !== "open") continue;
      if (live.merged) {
        const mergedAt = live.merged_at && Number.isFinite(Date.parse(live.merged_at)) ? iso(new Date(live.merged_at)) : null;
        handleEvent(ctx, { type: "pr.merged", pr, ...(mergedAt ? { merged_at: mergedAt } : {}) }, requestId);
        res.merged.push(pr);
      } else {
        handleEvent(ctx, { type: "pr.closed", pr }, requestId);
        res.closed.push(pr);
      }
    } catch {
      res.failed++;
    }
  }
  if (res.merged.length || res.closed.length || res.failed) {
    log(JSON.stringify({ msg: "pr-reconcile.pass", asked: res.asked, merged: res.merged, closed: res.closed, failed: res.failed }));
  }
  return res;
}

/** GitHub REST with the API's read credential. */
export class GitHubPullReader implements PullReader {
  constructor(private readonly repo: string, private readonly credential: ReadCredential, private readonly fetchFn: typeof fetch = fetch, private readonly timeoutMs = GITHUB_TIMEOUT_MS) {}

  async openPullNumbers(signal?: AbortSignal): Promise<ReadonlySet<number> | null> {
    const open = new Set<number>();
    for (let page = 1; page <= MAX_OPEN_PULL_PAGES; page++) {
      if (signal?.aborted) return null;
      const timeout = AbortSignal.timeout(this.timeoutMs);
      const bounded = signal ? AbortSignal.any([signal, timeout]) : timeout;
      const token = typeof this.credential === "function" ? await this.credential(bounded) : this.credential;
      const res = await this.fetchFn(`https://api.github.com/repos/${this.repo}/pulls?state=open&sort=created&direction=asc&per_page=100&page=${page}`, {
        headers: { Accept: "application/vnd.github+json", "User-Agent": "shrincs-review-api", Authorization: `Bearer ${token}` },
        signal: bounded,
      });
      if (!res.ok) {
        await res.body?.cancel();
        return null;
      }
      const rows = (await res.json()) as unknown;
      if (!Array.isArray(rows)) return null;
      for (const row of rows) {
        const num = (row as { number?: unknown })?.number;
        if (typeof num === "number" && Number.isInteger(num) && num > 0) open.add(num);
      }
      if (rows.length < 100) return open;
    }
    // More than MAX_OPEN_PULL_PAGES * 100 open PRs: fall back to per-PR lookups rather than assume missing = closed.
    return null;
  }

  async pull(pr: number, signal?: AbortSignal): Promise<PullState | null> {
    const timeout = AbortSignal.timeout(this.timeoutMs);
    const bounded = signal ? AbortSignal.any([signal, timeout]) : timeout;
    const token = typeof this.credential === "function" ? await this.credential(bounded) : this.credential;
    const res = await this.fetchFn(`https://api.github.com/repos/${this.repo}/pulls/${pr}`, {
      headers: { Accept: "application/vnd.github+json", "User-Agent": "shrincs-review-api", Authorization: `Bearer ${token}` },
      signal: bounded,
    });
    if (res.status === 404) {
      await res.body?.cancel();
      return null;
    }
    if (!res.ok) {
      await res.body?.cancel();
      throw new PullReadUnavailable(`HTTP ${res.status}`);
    }
    const body = (await res.json()) as { state?: unknown; merged?: unknown; merged_at?: unknown };
    if (body.state !== "open" && body.state !== "closed") throw new PullReadUnavailable("unexpected pull request state");
    return { state: body.state, merged: body.merged === true, merged_at: typeof body.merged_at === "string" ? body.merged_at : null };
  }
}
