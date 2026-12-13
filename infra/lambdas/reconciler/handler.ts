// reconciler (03 §2.3 D step 2a; 01 REQ-564, REQ-732; T-09; ADR 5035). Every 15 minutes:
//   1. redeliver webhook deliveries that never got a 2xx inside the lookback window, each guid at most once
//      (checkpointed), bounded per run;
//   2. when the Task API is reachable again, re-run `hygiene` on open PRs labelled `hygiene:lease-unverified` so
//      the lease is verified and the PR linked (REQ-564).
import type { NormalizedEvent } from "../webhook-ingest/core.ts";
// Failures (ADR 5061): a redelivery GitHub refuses for good (404/410/422: unknown or too old) is logged, counted and
// checkpointed; any other failure of one redelivery is logged + counted and retried next run, and a broken broker
// (invoke error) stops this run's redeliveries. The run always finishes (checkpoint, re-sync) and only then throws
// ReconcilerRunError if anything failed, so the `-errors` alarm still means "redelivery/re-sync is not working".
import { RedeliveryRefusedError, type HookDelivery, type ReconcilerCheckpoint, type ReconcilerDeps } from "./ports.ts";

export const UNVERIFIED_LABEL = "hygiene:lease-unverified";
/** Maximum GitHub issues pages walked in a resync pass (matches broker's page clamp). */
export const MAX_ISSUE_PAGES = 10;
/** Default cooldown before re-triggering hygiene for the same lease-unverified PR (prevents starving later PRs). */
export const DEFAULT_RESYNC_COOLDOWN_MS = 30 * 60_000;
/** GitHub statuses after which redelivering the same delivery again cannot succeed. */
export const PERMANENT_REFUSAL = new Set([404, 410, 422]);

export interface ReconcilerResult {
  redelivered: string[];
  resynced: number[];
  api_reachable: boolean;
  truncated: boolean;
  /** Redeliveries GitHub refused for good (checkpointed, not retried). */
  redeliver_refused: number;
  /** Redeliveries that failed and will be retried next run. */
  redeliver_failed: number;
  /** Short error summaries of this run (listing, broker, re-sync); non-empty makes the run fail at the end. */
  errors: string[];
}

export class ReconcilerRunError extends Error {
  override name = "ReconcilerRunError";
  constructor(readonly result: ReconcilerResult) {
    super(`reconciler: ${result.errors.length} error(s): ${result.errors.slice(0, 3).join("; ")}`.slice(0, 500));
  }
}

const msg = (e: unknown) => (e instanceof Error ? `${e.name}: ${e.message}` : String(e)).slice(0, 300);

export function parseCheckpoint(raw: string | undefined): ReconcilerCheckpoint {
  if (!raw) return { version: 1, redelivered: {}, resynced: {} };
  try {
    const v = JSON.parse(raw) as ReconcilerCheckpoint;
    if (v && v.version === 1 && v.redelivered && typeof v.redelivered === "object") {
      const resynced = v.resynced && typeof v.resynced === "object" ? v.resynced : {};
      return { ...v, resynced };
    }
  } catch {
    // fall through: a corrupt checkpoint is replaced (worst case: one extra redelivery per guid)
  }
  return { version: 1, redelivered: {}, resynced: {} };
}

/** Guids with no successful attempt, oldest first, each with the newest attempt's delivery ID. */
export function failedDeliveries(ds: HookDelivery[], sinceMs: number): { guid: string; id: string }[] {
  const byGuid = new Map<string, { ok: boolean; id: string; at: number; first: number }>();
  for (const d of ds) {
    const at = Date.parse(d.delivered_at);
    if (!(at >= sinceMs)) continue;
    const ok = d.status_code >= 200 && d.status_code < 300;
    const cur = byGuid.get(d.guid);
    if (!cur) byGuid.set(d.guid, { ok, id: d.id, at, first: at });
    else {
      cur.ok ||= ok;
      if (at > cur.at) Object.assign(cur, { id: d.id, at });
      cur.first = Math.min(cur.first, at);
    }
  }
  return [...byGuid.entries()].filter(([, v]) => !v.ok).sort((a, b) => a[1].first - b[1].first).map(([guid, v]) => ({ guid, id: v.id }));
}

function resyncEvent(pr: number, now: Date): NormalizedEvent {
  return {
    kind: "pull_request.edited", delivery: `reconciler-${pr}-${now.getTime()}`, repo: null, sender: { id: null, login: null },
    // hygiene re-reads every PR fact from GitHub; only the number and `open` state are taken from here.
    pr: { number: pr, head_sha: "", base_ref: "", head_ref: "", head_repo: null, title: "", author_id: 0, author_login: "", state: "open", merged: false, merge_commit_sha: null },
  };
}

/** One run; throws ReconcilerRunError (after saving the checkpoint and doing the re-sync) when anything failed. */
export async function reconcile(d: ReconcilerDeps): Promise<ReconcilerResult> {
  const res = await reconcileOnce(d);
  if (res.errors.length) throw new ReconcilerRunError(res);
  return res;
}

/** One run that never throws for a GitHub/broker failure; failures are logged and counted in the result. */
export async function reconcileOnce(d: ReconcilerDeps): Promise<ReconcilerResult> {
  const now = d.now();
  const c = d.config;
  const warn = d.warn ?? d.log;
  const error = d.error ?? d.log;
  const res: ReconcilerResult = { redelivered: [], resynced: [], api_reachable: false, truncated: false, redeliver_refused: 0, redeliver_failed: 0, errors: [] };
  const cp = parseCheckpoint(await d.checkpoint.getObject());
  const resyncedMap = (cp.resynced ??= {});
  const since = now.getTime() - c.lookbackHours * 3_600_000;
  try {
    const all: HookDelivery[] = [];
    let cursor: string | undefined;
    let listed = true;
    try {
      for (let page = 0; page < c.maxPages; page++) {
        const r = await d.broker.listHookDeliveries({ per_page: c.pageSize, ...(cursor ? { cursor } : {}) });
        all.push(...r.deliveries);
        if (r.truncated) res.truncated = true;
        cursor = r.next_cursor;
        const oldest = r.deliveries.at(-1);
        if (!cursor || !oldest || Date.parse(oldest.delivered_at) < since) break;
        if (page === c.maxPages - 1) res.truncated = true;
      }
      if (res.truncated) warn("reconciler.deliveries-truncated", { fetched: all.length, max_pages: c.maxPages });
    } catch (e) {
      listed = false;
      res.errors.push(`list-deliveries: ${msg(e)}`);
      error("reconciler.list-failed", { error: msg(e) });
    }
    for (const f of listed ? failedDeliveries(all, since) : []) {
      if (cp.redelivered[f.guid]) continue;
      if (res.redelivered.length >= c.maxRedeliveriesPerRun) {
        res.truncated = true;
        break;
      }
      try {
        await d.broker.redeliverHookDelivery(f.id);
        cp.redelivered[f.guid] = now.toISOString();
        res.redelivered.push(f.guid);
      } catch (e) {
        if (e instanceof RedeliveryRefusedError && e.status !== undefined && PERMANENT_REFUSAL.has(e.status)) {
          res.redeliver_refused++;
          cp.redelivered[f.guid] = now.toISOString(); // asking again cannot succeed
          warn("reconciler.redeliver-refused", { guid: f.guid, id: f.id, status: e.status });
          continue;
        }
        res.redeliver_failed++;
        res.errors.push(`redeliver ${f.id}: ${msg(e)}`);
        error("reconciler.redeliver-failed", { guid: f.guid, id: f.id, error: msg(e) });
        // GitHub refused this one (rate limit, 5xx): try the others. Anything else: the broker is unusable this run.
        if (!(e instanceof RedeliveryRefusedError)) break;
      }
    }

    res.api_reachable = await d.taskApiReachable().catch(() => false);
    if (res.api_reachable) {
      const maxIssuePages = c.maxIssuePages ?? MAX_ISSUE_PAGES;
      const cooldownMs = c.resyncCooldownMs ?? DEFAULT_RESYNC_COOLDOWN_MS;
      const seenPrs = new Set<number>();
      try {
        for (let page = 1; page <= maxIssuePages && res.resynced.length < c.maxResyncPerRun; page++) {
          const items = await d.broker.listIssues({ state: "open", labels: UNVERIFIED_LABEL, per_page: c.pageSize, page });
          for (const i of items) {
            if (!i.pull_request || seenPrs.has(i.number)) continue;
            seenPrs.add(i.number);
            const prevAt = Date.parse(resyncedMap[String(i.number)] ?? "");
            if (cooldownMs > 0 && Number.isFinite(prevAt) && now.getTime() - prevAt < cooldownMs) continue;
            if (res.resynced.length >= c.maxResyncPerRun) {
              res.truncated = true;
              break;
            }
            try {
              await d.invokeHygiene(resyncEvent(i.number, now));
              resyncedMap[String(i.number)] = now.toISOString();
              res.resynced.push(i.number);
            } catch (e) {
              res.errors.push(`resync pr ${i.number}: ${msg(e)}`);
              error("reconciler.resync-pr-failed", { pr: i.number, error: msg(e) });
            }
          }
          if (items.length < c.pageSize) break;
          if (page === maxIssuePages || res.resynced.length >= c.maxResyncPerRun) {
            res.truncated = true;
            if (page === maxIssuePages) warn("reconciler.resync-pages-capped", { max_issue_pages: maxIssuePages });
            break;
          }
        }
      } catch (e) {
        res.errors.push(`resync: ${msg(e)}`);
        error("reconciler.resync-failed", { error: msg(e) });
      }
    }
  } finally {
    // Keep entries a day past the window so a late listing cannot trigger a second redelivery.
    const keep = since - 86_400_000;
    for (const [g, at] of Object.entries(cp.redelivered)) if (Date.parse(at) < keep) delete cp.redelivered[g];
    for (const [prNum, at] of Object.entries(resyncedMap)) if (Date.parse(at) < keep) delete resyncedMap[prNum];
    cp.last_run = now.toISOString();
    await d.checkpoint.putObject(JSON.stringify(cp));
  }
  return res;
}
