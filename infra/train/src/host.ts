// The merge-train daemon on its host (ADR 5098), bundled as app/train.js and run by shrincs-merge-train.service.
// Configuration is /etc/shrincs/train.env (infra/train-host/README.md). GitHub tokens come from broker-train, the
// merge-group verdict from hygiene, the checks from the checker over a Unix socket (it has no network). State goes to
// DynamoDB: a single-writer lock, per-PR states and the cycle history the status API reads.
import { createConnection } from "node:net";
import { chmodSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { Aws, isConditionalFailure } from "./aws.ts";
import type { StepResult } from "./checks.ts";
import { BrokerTokens, GitHub } from "./github.ts";
import { Train, type CycleReport, type Mode, type StateSink, type VerdictFn } from "./train.ts";
import { publish, StatusBook } from "./publish.ts";
import { ensureDeps, manifestPaths, materialize } from "./workspace.ts";

const REQUIRED = ["TRAIN_MODE", "CONTENT_REPO", "TASK_API_BASE", "AWS_REGION", "EVENTS_QUEUE_URL", "STATE_TABLE", "STATUS_BUCKET", "BROKER_FUNCTION_NAME", "HYGIENE_FUNCTION_NAME", "MIRROR_DIR", "WORK_DIR", "CHECKER_SOCKET"] as const;
export type HostEnv = Record<(typeof REQUIRED)[number], string> & Record<string, string | undefined>;

export function readHostEnv(env: Record<string, string | undefined>): HostEnv {
  for (const k of REQUIRED) if (!env[k]) throw new Error(`${k} is required`);
  if (env.TRAIN_MODE !== "dry-run" && env.TRAIN_MODE !== "live") throw new Error("TRAIN_MODE must be dry-run or live");
  if (!/^[A-Za-z0-9-]+\/[A-Za-z0-9._-]+$/.test(env.CONTENT_REPO!)) throw new Error("CONTENT_REPO must be owner/name");
  return env as HostEnv;
}

/** A positive integer setting, or the default. */
export function positive(v: string | undefined, d: number): number {
  const n = Number(v ?? d);
  if (!Number.isSafeInteger(n) || n < 1) throw new Error(`not a positive integer: ${v}`);
  return n;
}

const log = (msg: string, fields: Record<string, unknown> = {}) => console.log(JSON.stringify({ level: "info", msg, ...fields }));
const s = (v: string) => ({ S: v });
const n = (v: number) => ({ N: String(v) });
const DAY = 86_400;

/** DynamoDB state: `lock/writer`, `status/current`, `pr#<n>/state`, `cycle/<at>`. History expires after 30 days. */
export class DynamoState implements StateSink {
  constructor(private readonly aws: Aws, private readonly table: string, private readonly now: () => Date = () => new Date()) {}

  private ttl(days: number): { N: string } {
    return n(Math.floor(this.now().getTime() / 1000) + days * DAY);
  }

  /** Take or renew the single-writer lock; false while another live owner holds it. */
  async lock(owner: string, leaseSeconds = 120): Promise<boolean> {
    const now = Math.floor(this.now().getTime() / 1000);
    try {
      await this.aws.ddb("PutItem", {
        TableName: this.table,
        Item: { pk: s("lock"), sk: s("writer"), owner: s(owner), until: n(now + leaseSeconds) },
        ConditionExpression: "attribute_not_exists(pk) OR #o = :me OR #u < :now",
        ExpressionAttributeNames: { "#o": "owner", "#u": "until" },
        ExpressionAttributeValues: { ":me": s(owner), ":now": n(now) },
      });
      return true;
    } catch (e) {
      if (isConditionalFailure(e)) return false;
      throw e;
    }
  }

  async report(r: CycleReport): Promise<void> {
    const body = s(JSON.stringify(r));
    await this.aws.ddb("PutItem", { TableName: this.table, Item: { pk: s("cycle"), sk: s(`${r.at}`), report: body, expires_at: this.ttl(30) } });
  }

  async status(fields: Record<string, unknown>): Promise<void> {
    await this.aws.ddb("PutItem", { TableName: this.table, Item: { pk: s("status"), sk: s("current"), status: s(JSON.stringify({ ...fields, at: this.now().toISOString() })) } });
  }

  async prState(pr: number, state: string, detail: Record<string, unknown>): Promise<void> {
    await this.aws.ddb("PutItem", {
      TableName: this.table,
      Item: { pk: s(`pr#${pr}`), sk: s("state"), state: s(state), detail: s(JSON.stringify(detail)), at: s(this.now().toISOString()), expires_at: this.ttl(30) },
    });
  }
}

/** One request to the checker over its socket: a JSON line out, a JSON line back. */
export function askChecker(socket: string, req: { tree: string; context: string | null }, timeoutMs = 15 * 60_000): Promise<{ ok: boolean; steps: StepResult[] }> {
  return new Promise((resolve, reject) => {
    const c = createConnection(socket);
    let buf = "";
    const timer = setTimeout(() => { c.destroy(); reject(new Error("checker: timeout")); }, timeoutMs);
    c.on("connect", () => c.write(JSON.stringify(req) + "\n"));
    c.on("data", (d) => {
      buf += d.toString("utf8");
      const nl = buf.indexOf("\n");
      if (nl < 0) return;
      clearTimeout(timer);
      c.end();
      try {
        const r = JSON.parse(buf.slice(0, nl)) as { ok?: unknown; steps?: unknown; error?: string };
        if (typeof r.ok !== "boolean" || !Array.isArray(r.steps)) reject(new Error(`checker: ${r.error ?? "bad answer"}`));
        else resolve(r as { ok: boolean; steps: StepResult[] });
      } catch (e) {
        reject(e);
      }
    });
    c.on("error", (e) => { clearTimeout(timer); reject(e); });
  });
}

/** hygiene's train.verdict, 10 PRs per synchronous invoke, the chunks in parallel. */
export function hygieneVerdict(aws: Aws, fn: string, repo: string): VerdictFn {
  return async (prs, batchId) => {
    const out = new Map<number, { conclusion: "success" | "failure" | "unavailable"; reasons: string[] }>();
    const chunks: (typeof prs)[] = [];
    for (let i = 0; i < prs.length; i += 10) chunks.push(prs.slice(i, i + 10));
    await Promise.all(chunks.map(async (chunk, i) => {
      try {
        const r = await aws.invoke<{ verdicts: { number: number; conclusion: "success" | "failure" | "unavailable"; reasons: string[] }[] }>(fn, {
          kind: "train.verdict", delivery: `${batchId}-${i}`, repo, train: { prs: chunk },
        });
        for (const v of r.verdicts ?? []) out.set(v.number, { conclusion: v.conclusion, reasons: v.reasons });
      } catch (e) {
        log("train.verdict-unavailable", { chunk: i, error: (e as Error).message.slice(0, 200) });
      }
    }));
    return out;
  };
}

/**
 * PR numbers named by train events (NormalizedEvent JSON from webhook-ingest): the PR, a review's PR, a check's PRs,
 * and for checks without PR numbers (fork PRs) the PR whose head is the check's SHA, when the train has seen it.
 */
export function prsFromEvents(bodies: readonly string[], numberForHead: (sha: string) => number | undefined = () => undefined): number[] {
  const out = new Set<number>();
  for (const b of bodies) {
    try {
      const e = JSON.parse(b) as { pr?: { number?: unknown }; review?: { pr?: unknown }; check?: { pull_requests?: unknown; head_sha?: unknown } };
      if (typeof e.pr?.number === "number") out.add(e.pr.number);
      if (typeof e.review?.pr === "number") out.add(e.review.pr);
      if (Array.isArray(e.check?.pull_requests)) for (const p of e.check.pull_requests) if (typeof p === "number") out.add(p);
      if (typeof e.check?.head_sha === "string") {
        const n = numberForHead(e.check.head_sha);
        if (n !== undefined) out.add(n);
      }
    } catch {
      // A malformed body is a wake-up all the same.
    }
  }
  return [...out].filter((x) => Number.isSafeInteger(x) && x > 0);
}

export async function main(env: Record<string, string | undefined> = process.env): Promise<never> {
  const cfg = readHostEnv(env);
  const [owner, name] = cfg.CONTENT_REPO.split("/") as [string, string];
  const aws = new Aws(cfg.AWS_REGION, env);
  const gh = new GitHub(new BrokerTokens(aws, cfg.BROKER_FUNCTION_NAME), fetch, env.HTTPS_PROXY);
  gh.onRateLimit = (e) => log("train.rate-limited", { status: e.status, wait_s: Math.round(e.waitMs / 1000), attempt: e.attempt, message: e.message });
  const state = new DynamoState(aws, cfg.STATE_TABLE);
  const book = new StatusBook();
  // Every PR-state write also lands in the public status (prs.json).
  const sink = {
    report: async (r: CycleReport) => { book.cycle(r); await state.report(r); },
    prState: async (pr: number, st: string, detail: Record<string, unknown>) => {
      book.set(pr, { state: st as "merged" | "would-merge" | "dropped", ...(typeof detail.reason === "string" ? { reason: detail.reason } : {}), ...(typeof detail.tip === "string" ? { tip: detail.tip } : {}) });
      await state.prState(pr, st, detail);
    },
  };
  const me = `${env.HOSTNAME ?? "host"}-${process.pid}-${Date.now()}`;
  const contextFile = join(cfg.WORK_DIR, "implementer-context.json");
  const deps = join(cfg.WORK_DIR, "..", "deps");

  const train: Train = new Train(
    { mode: cfg.TRAIN_MODE as Mode, owner, name, base: env.DEFAULT_BRANCH ?? "main", mirrorDir: cfg.MIRROR_DIR, workDir: cfg.WORK_DIR,
      maxBatch: positive(env.MAX_BATCH, 100), maxPerHour: positive(env.MAX_PER_HOUR, 1200), minGraphqlRemaining: positive(env.MIN_GRAPHQL_REMAINING, 3000),
      parkFile: join(cfg.WORK_DIR, "..", "parked.json"),
      holdForQueue: env.HOLD_FOR_GITHUB_QUEUE === "true", queueStarveMs: positive(env.QUEUE_STARVE_MINUTES, 20) * 60_000,
      ignoreHoldInDryRun: env.IGNORE_HOLD_IN_DRY_RUN === "true", scanPageDelayMs: positive(env.SCAN_PAGE_DELAY_MS, 1000),
      identity: { name: env.GIT_IDENTITY_NAME ?? "shrincs-review-train[bot]", email: env.GIT_IDENTITY_EMAIL ?? "shrincs-review-train[bot]@users.noreply.github.com" } },
    gh,
    async (batch) => {
      // The daemon prepares everything that needs the network or the mirror; the checker gets a plain tree.
      const d = await ensureDeps(train.git, batch.tip, deps, env);
      const tree = join(cfg.WORK_DIR, `batch-${batch.tip.slice(0, 12)}`);
      await materialize(cfg.MIRROR_DIR, batch.tip, tree, d, await manifestPaths(train.git, batch.tip), env);
      let ctx: string | null = contextFile;
      try {
        const r = await fetch(`${cfg.TASK_API_BASE}/api/v1/implementer/context-index`, { signal: AbortSignal.timeout(20_000), ...(env.HTTPS_PROXY ? { proxy: env.HTTPS_PROXY } : {}) } as RequestInit);
        if (!r.ok) throw new Error(String(r.status));
        writeFileSync(contextFile, await r.text());
        chmodSync(contextFile, 0o640);
      } catch {
        log("train.context-index-unavailable");
        ctx = null;
      }
      try {
        return await askChecker(cfg.CHECKER_SOCKET, { tree, context: ctx });
      } finally {
        // One tree per batch: never let them pile up on the root volume.
        rmSync(tree, { recursive: true, force: true });
      }
    },
    sink,
    hygieneVerdict(aws, cfg.HYGIENE_FUNCTION_NAME, cfg.CONTENT_REPO),
  );

  await train.ensureMirror();
  log("train.start", { mode: cfg.TRAIN_MODE, owner: me });
  for (;;) {
    try {
      if (!(await state.lock(me))) {
        await state.status({ mode: cfg.TRAIN_MODE, waiting: "lock held by another writer" });
        await new Promise((r) => setTimeout(r, 30_000));
        continue;
      }
      const r = await train.cycle();
      await state.status({ mode: cfg.TRAIN_MODE, eligible: train.eligibleCount, skips: train.skipCounts(), last: { at: r.at, held: r.held, pushed: r.pushed?.prs.length ?? 0, dry_run: r.pushed?.dryRun, ms: r.ms }, graphql_remaining: gh.lastRate?.remaining });
      for (const [num, v] of train.verdicts()) {
        const prev = book.prs.get(num);
        if (!prev || prev.state === "eligible" || prev.state === "skipped") book.set(num, v.ok ? { state: "eligible", head: v.headOid } : { state: "skipped", reason: v.skip });
      }
      await publish(aws, cfg.STATUS_BUCKET, book.documents({ mode: cfg.TRAIN_MODE, eligible: train.eligibleCount, skips: train.skipCounts(), graphqlRemaining: gh.lastRate?.remaining }))
        .catch((e: unknown) => log("train.publish-failed", { error: (e as Error).message.slice(0, 200) }));
      log("train.cycle", { held: r.held, candidates: r.candidates, pushed: r.pushed?.prs.length ?? 0, dropped: r.batch?.dropped.length ?? 0, ms: r.ms, points: r.graphqlPoints });
      // Pushed or a full batch waiting: go again at once. Otherwise wait for a wake-up (long poll, 20 s).
      const busy = (r.pushed && !r.pushed.dryRun) || r.candidates >= train.cfg.maxBatch;
      const msgs = (await aws.sqsReceive(cfg.EVENTS_QUEUE_URL, busy ? 0 : 20)).Messages ?? [];
      if (msgs.length) {
        await aws.sqsDelete(cfg.EVENTS_QUEUE_URL, msgs.map((m) => m.ReceiptHandle));
        const prs = prsFromEvents(msgs.map((m) => m.Body), (sha) => train.numberForHead(sha));
        if (prs.length) await train.refresh(prs);
      }
    } catch (e) {
      log("train.error", { error: (e as Error).message.slice(0, 500) });
      // A failed cycle starts its scan over: never retry faster than once a minute.
      await new Promise((r) => setTimeout(r, 60_000));
    }
  }
}

if (process.argv[1] && /(?:host\.ts|train\.js)$/.test(process.argv[1])) void main();
