// The merge-train cycle (ADR 5098). One cycle: refresh candidates, honour the hold rule, build a batch of up to
// `maxBatch` eligible record PRs on the mirror, run the record-group checks once on the combined tree (dropping
// culprits, bisecting when the output names none), re-read every head, then push main once (live) or record what
// would have been pushed (dry-run). GitHub's queue keeps platform PRs; while it has entries the train holds, because a
// push that bypasses the queue restarts every merge group (merge-queue runbook 3.1).
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { buildBatch, type Batch, type Candidate } from "./batch.ts";
import { evaluate, GATE_APP, GATE_CHECK, OPEN_PRS_QUERY, pullsByNumberQuery, type GqlPull, type Verdict } from "./candidates.ts";
import { failingRecordPaths, type StepResult } from "./checks.ts";
import { gitIn, isAncestor, revParse, type Git, type Identity } from "./git.ts";
import type { GitHub } from "./github.ts";

export type Mode = "dry-run" | "live";

export interface TrainConfig {
  mode: Mode;
  owner: string;
  name: string;
  base: string;
  mirrorDir: string;
  workDir: string;
  maxBatch: number;
  identity: Omit<Identity, "when">;
  /** The remote the mirror fetches from and pushes to; default https://github.com/<owner>/<name>.git (tests use a path). */
  remoteUrl?: string;
  /** dry-run only: build and check a batch even while GitHub's queue has entries (nothing is pushed). */
  ignoreHoldInDryRun?: boolean;
  /**
   * At most this many PRs batched per hour (pushed, or would-merge in dry-run). Each costs hygiene a merge-group
   * evaluation (its GitHub reads), the load the gate's limits were sized for: raise it only with that budget in view.
   */
  maxPerHour?: number;
  /**
   * Hold while the token's GraphQL budget is below this. With the queue App the train shares the merge-queue Lambda's
   * budget, and starving that Lambda is how the queue froze on 2026-12-13.
   */
  minGraphqlRemaining?: number;
  /** Hold whenever GitHub's queue has entries (the rule until 2026-12-15). Default: push regardless. */
  holdForQueue?: boolean;
  /** Without `holdForQueue`: yield once the head of GitHub's queue has waited this long (ms; default 20 minutes). */
  queueStarveMs?: number;
  /** Pause between scan pages (ms). */
  scanPageDelayMs?: number;
  /** File that keeps the parked PRs across restarts (a restart otherwise re-discovers every refused PR). */
  parkFile?: string;
}

/** Runs the record-group checks on a materialized batch tree. The checker (no network) in production. */
export type CheckRunner = (batch: Batch) => Promise<{ ok: boolean; steps: StepResult[] }>;

/** The merge-group gate for the batch's PRs (hygiene's train.verdict). Missing = local dry run only. */
export type VerdictFn = (prs: { number: number; head_sha: string }[], batchId: string) => Promise<Map<number, { conclusion: "success" | "failure" | "unavailable"; reasons: string[] }>>;

export interface CycleReport {
  at: string;
  held?: string;
  candidates: number;
  batch?: { base: string; tip: string; prs: number[]; dropped: Batch["dropped"]; checks: { name: string; ok: boolean; ms: number }[]; rebuilds: number; verdict?: "passed" | "skipped-local" | { failed: number[]; unavailable: number[] } };
  /** live: the push happened. dry-run: what would have been pushed. */
  pushed?: { tip: string; prs: number[]; dryRun: boolean };
  /** PRs whose shrincs-gate was not the bot's when confirmed over REST. */
  gateRejected?: number[];
  /** PRs pushed more than 10 minutes ago that GitHub still shows open (it did not record them as merged). */
  unconfirmed?: number[];
  ms: { fetch: number; build: number; checks: number; verify: number; verdict: number; push: number; total: number };
  graphqlPoints: number;
}

export interface StateSink {
  report(r: CycleReport): Promise<void>;
  prState(n: number, state: "pending" | "merged" | "would-merge" | "dropped", detail: Record<string, unknown>): Promise<void>;
}

const HOLD_QUERY = `query($owner: String!, $name: String!, $base: String!) {
  rateLimit { cost remaining resetAt }
  repository(owner: $owner, name: $name) { mergeQueue(branch: $base) { entries(first: 1) { totalCount nodes { enqueuedAt } } } }
}`;

/** Skips that can clear without the PR's updatedAt changing (a check run finishing or being re-run). */
const WAITING: ReadonlySet<string> = new Set(["gate-missing", "gate-pending", "gate-failed", "check-failed", "record-pr-missing"]);

export class Train {
  readonly git: Git;
  private readonly eligible = new Map<number, Extract<Verdict, { ok: true }>>();
  private readonly skips = new Map<number, Extract<Verdict, { ok: false }>>();
  private scanCheckpoint = "";
  private lastFullScan = 0;
  private lastWaitingRefresh = 0;
  /**
   * Left out of batches, keyed to the head and gate they were judged on: until either changes (a conflict, a failed
   * check, a gate refusal, a would-merge in dry-run) or for two minutes (a head that moved, hygiene unavailable).
   */
  private readonly parked = new Map<number, { key: string; until: number; why: string }>();
  /** Pushed to main: left out until GitHub shows them closed; confirmed in the next cycles. */
  private readonly pushed = new Map<number, { head: string; at: number }>();
  /** Head SHA -> PR number, so check events without PR numbers (fork PRs) still wake the right PR. */
  private readonly heads = new Map<string, number>();
  /** When each batched PR was counted against maxPerHour. */
  private readonly batchedAt: number[] = [];
  /** head@gateAt of gates confirmed over REST as the bot's. */
  private readonly confirmedGates = new Set<string>();

  constructor(readonly cfg: TrainConfig, private readonly gh: GitHub, private readonly checks: CheckRunner, private readonly state: StateSink,
    private readonly verdict?: VerdictFn, private readonly now: () => Date = () => new Date()) {
    this.git = gitIn(cfg.mirrorDir);
    if (cfg.mode === "live" && !verdict) throw new Error("live mode needs the hygiene verdict");
    this.loadParked();
  }

  /** Lasting parks only (not the two-minute ones, not dry-run would-merge): they hold until the head or gate changes. */
  private loadParked(): void {
    if (!this.cfg.parkFile || !existsSync(this.cfg.parkFile)) return;
    try {
      const rows = JSON.parse(readFileSync(this.cfg.parkFile, "utf8")) as unknown;
      if (!Array.isArray(rows)) return;
      for (const r of rows as { n?: unknown; key?: unknown; why?: unknown }[]) {
        if (Number.isSafeInteger(r.n) && typeof r.key === "string" && typeof r.why === "string") this.parked.set(r.n as number, { key: r.key, until: Infinity, why: r.why });
      }
    } catch {
      // A damaged file only costs the re-discovery it was saving.
    }
  }

  private saveParked(): void {
    if (!this.cfg.parkFile) return;
    try {
      const rows = [...this.parked].filter(([, p]) => p.until === Infinity && p.why !== "would-merge" && p.key !== "*").map(([n, p]) => ({ n, key: p.key, why: p.why }));
      writeFileSync(`${this.cfg.parkFile}.tmp`, JSON.stringify(rows));
      renameSync(`${this.cfg.parkFile}.tmp`, this.cfg.parkFile);
    } catch {
      // Best effort.
    }
  }

  async ensureMirror(): Promise<void> {
    if (existsSync(join(this.cfg.mirrorDir, "HEAD"))) return;
    mkdirSync(this.cfg.mirrorDir, { recursive: true });
    await this.git(["init", "--bare", "-q"]);
    await this.git(["remote", "add", "origin", this.cfg.remoteUrl ?? `https://github.com/${this.cfg.owner}/${this.cfg.name}.git`]);
    await this.git(["config", "gc.auto", "0"]);
  }

  private apply(p: GqlPull): void {
    const v = evaluate(p, this.cfg.base);
    if (p.headRefOid) this.heads.set(p.headRefOid, p.number);
    if (v.ok) {
      this.eligible.set(p.number, v);
      this.skips.delete(p.number);
    } else {
      this.eligible.delete(p.number);
      if (v.skip === "closed") {
        this.skips.delete(p.number);
        this.parked.delete(p.number);
        this.pushed.delete(p.number);
      } else this.skips.set(p.number, v);
    }
  }

  private keyOf(n: number): string {
    const v = this.eligible.get(n);
    return v ? `${v.headOid}@${v.gateAt}` : "*";
  }

  /** Leave a PR out: until its head or gate changes, or for two minutes when `transient`. */
  park(n: number, why: string, transient = false): void {
    this.parked.set(n, { key: this.keyOf(n), until: transient ? this.now().getTime() + 2 * 60_000 : Infinity, why });
    if (!transient) this.saveParked();
  }

  private isParked(n: number): boolean {
    const p = this.parked.get(n);
    if (!p) return false;
    if (p.key !== this.keyOf(n) || this.now().getTime() >= p.until) {
      this.parked.delete(n);
      return false;
    }
    return true;
  }

  /** The PR whose head is `sha`, if the train has seen it. */
  numberForHead(sha: string): number | undefined {
    return this.heads.get(sha);
  }

  /** Open PRs updated since the last scan (all of them the first time). */
  async scan(): Promise<number> {
    let after: string | null = null;
    let newest = "";
    let seen = 0;
    for (;;) {
      const data: { repository: { pullRequests: { pageInfo: { hasNextPage: boolean; endCursor: string }; nodes: GqlPull[] } } } =
        await this.gh.graphql(OPEN_PRS_QUERY, { owner: this.cfg.owner, name: this.cfg.name, base: this.cfg.base, after });
      const page = data.repository.pullRequests;
      let stop = false;
      for (const p of page.nodes) {
        if (!newest) newest = p.updatedAt;
        if (this.scanCheckpoint && p.updatedAt < this.scanCheckpoint) {
          stop = true;
          break;
        }
        this.apply(p);
        seen++;
      }
      if (stop || !page.pageInfo.hasNextPage) break;
      // Out of budget mid-scan: stop without moving the checkpoint, so the next scan covers what this one missed.
      if ((this.gh.lastRate?.remaining ?? Infinity) < (this.cfg.minGraphqlRemaining ?? 0)) return seen;
      after = page.pageInfo.endCursor;
      // Pace the pages: the App's limits are shared with the merge-queue Lambda's own scan.
      if (this.cfg.scanPageDelayMs) await new Promise((r) => setTimeout(r, this.cfg.scanPageDelayMs));
    }
    if (newest) this.scanCheckpoint = newest;
    return seen;
  }

  /** Re-read named PRs (webhook wake-ups, and the pre-push check). */
  async refresh(numbers: readonly number[]): Promise<Map<number, GqlPull>> {
    const out = new Map<number, GqlPull>();
    for (let i = 0; i < numbers.length; i += 50) {
      const chunk = numbers.slice(i, i + 50);
      const data = await this.gh.graphql<{ repository: Record<string, GqlPull | null> }>(pullsByNumberQuery(chunk), { owner: this.cfg.owner, name: this.cfg.name });
      for (const n of chunk) {
        const p = data.repository[`p${n}`];
        if (!p) continue;
        this.apply(p);
        out.set(n, p);
      }
    }
    return out;
  }

  /**
   * Whether to wait for GitHub's queue. A push to main restarts the merge groups GitHub is checking, and the train
   * pushes more often than a group takes to check, so:
   *   - `holdForQueue` (the rule until 2026-12-15): hold whenever the queue has entries;
   *   - otherwise (default, owner decision 2026-12-15: "we always want to be moving forward"): push regardless, but
   *     yield once the entry at the head of the queue has waited `queueStarveMs` (default 20 minutes), until it is
   *     gone. Without that a platform PR could be restarted for ever.
   */
  async holdReason(): Promise<string | undefined> {
    const d = await this.gh.graphql<{ repository: { mergeQueue: { entries: { totalCount: number; nodes?: ({ enqueuedAt?: string } | null)[] } } | null } }>(HOLD_QUERY, { owner: this.cfg.owner, name: this.cfg.name, base: this.cfg.base });
    const n = d.repository.mergeQueue?.entries.totalCount ?? 0;
    if (n === 0) return undefined;
    if (this.cfg.holdForQueue) return `github-queue-has-${n}-entries`;
    const since = Date.parse(d.repository.mergeQueue?.entries.nodes?.[0]?.enqueuedAt ?? "");
    const waited = this.now().getTime() - since;
    const limit = this.cfg.queueStarveMs ?? 20 * 60_000;
    return Number.isFinite(waited) && waited > limit ? `github-queue-entry-waiting-${Math.floor(waited / 60_000)}-min` : undefined;
  }

  /** How many more PRs the hourly cap allows now. */
  private allowance(): number {
    if (!this.cfg.maxPerHour) return this.cfg.maxBatch;
    const hourAgo = this.now().getTime() - 3600_000;
    while (this.batchedAt.length && this.batchedAt[0]! < hourAgo) this.batchedAt.shift();
    return Math.max(0, Math.min(this.cfg.maxBatch, this.cfg.maxPerHour - this.batchedAt.length));
  }

  /** Oldest gate first: the PR that has waited longest goes first. */
  pick(): Candidate[] {
    return [...this.eligible.values()]
      .filter((v) => !this.pushed.has(v.number) && !this.isParked(v.number))
      .sort((a, b) => a.gateAt.localeCompare(b.gateAt) || a.number - b.number)
      .slice(0, this.allowance())
      .map((v) => ({ number: v.number, headOid: v.headOid, title: v.title }));
  }

  /**
   * A finished check run does not change a PR's updatedAt, so the incremental scan never sees a PR turn green. Re-read
   * the PRs that wait on a gate or a check every 5 minutes (at most 500, oldest first), and rescan everything every
   * 30 minutes.
   */
  private async catchUp(): Promise<void> {
    const now = this.now().getTime();
    if (now - this.lastFullScan >= 30 * 60_000) {
      this.scanCheckpoint = "";
      this.lastFullScan = now;
    }
    await this.scan();
    if (now - this.lastWaitingRefresh >= 5 * 60_000) {
      this.lastWaitingRefresh = now;
      const waiting = [...this.skips.values()].filter((v) => WAITING.has(v.skip)).map((v) => v.number).sort((a, b) => a - b).slice(0, 500);
      if (waiting.length) await this.refresh(waiting);
    }
  }

  /**
   * Gates whose App GraphQL did not show: confirm over REST (one call per head) that the newest shrincs-gate run on
   * that head is the bot's, bound to this PR and green. A PR that fails is parked until its head or gate changes.
   */
  private async confirmGates(cands: Candidate[], report: CycleReport): Promise<Candidate[]> {
    const out: Candidate[] = [];
    for (const c of cands) {
      const v = this.eligible.get(c.number);
      const key = `${c.headOid}@${v?.gateAt ?? ""}`;
      if (!v?.gateUnverified || this.confirmedGates.has(key)) {
        out.push(c);
        continue;
      }
      try {
        const r = await this.gh.rest<{ check_runs: { id: number; status: string; conclusion: string | null; external_id: string | null; app: { slug: string } | null }[] }>(
          `/repos/${this.cfg.owner}/${this.cfg.name}/commits/${c.headOid}/check-runs?check_name=${GATE_CHECK}&filter=latest&per_page=100`);
        const gate = r.check_runs.filter((x) => x.app?.slug === GATE_APP).sort((a, b) => b.id - a.id)[0];
        const newestAny = r.check_runs.sort((a, b) => b.id - a.id)[0];
        if (gate && gate === newestAny && gate.status === "completed" && gate.conclusion === "success" && gate.external_id === `pr:${c.number}`) {
          this.confirmedGates.add(key);
          out.push(c);
        } else {
          this.park(c.number, "gate-not-from-bot");
          (report.gateRejected ??= []).push(c.number);
        }
      } catch {
        this.park(c.number, "gate-unconfirmed", true);
      }
    }
    return out;
  }

  /** Pushed PRs GitHub still shows open: re-read them; report those still open 10 minutes after the push. */
  private async confirmPushed(report: CycleReport): Promise<void> {
    const now = this.now().getTime();
    const due = [...this.pushed].filter(([, p]) => now - p.at >= 10_000).map(([n]) => n);
    if (!due.length) return;
    await this.refresh(due);
    const late = [...this.pushed].filter(([, p]) => now - p.at >= 10 * 60_000).map(([n]) => n);
    if (late.length) report.unconfirmed = late;
  }

  private async fetch(prs: readonly number[]): Promise<string> {
    const refspecs = [`+refs/heads/${this.cfg.base}:refs/heads/${this.cfg.base}`, ...prs.map((n) => `+refs/pull/${n}/head:refs/pull/${n}/head`)];
    await this.git(["fetch", "--quiet", "--no-tags", "--prune", "origin", ...refspecs], { env: await this.gh.gitEnv() });
    return revParse(this.git, `refs/heads/${this.cfg.base}`);
  }

  /** Build and check; drop culprits named in the failing output, else bisect. Returns the batch that passed, if any. */
  private async buildChecked(base: string, cands: Candidate[], when: number, report: NonNullable<CycleReport["batch"]>, ms: CycleReport["ms"]): Promise<Batch | undefined> {
    let pool = cands;
    for (let round = 0; pool.length > 0 && round < 12; round++) {
      let t = Date.now();
      const batch = await buildBatch(this.git, base, pool, { ...this.cfg.identity, when });
      ms.build += Date.now() - t;
      report.dropped.push(...batch.dropped);
      if (batch.entries.length === 0) return undefined;
      if (!batch.scope.records) {
        // Each entry is record-only, so the combined diff is too; anything else is a bug: stop rather than guess.
        throw new Error(`batch scope is not record-only: ${batch.scope.reason}`);
      }
      t = Date.now();
      const result = await this.checks(batch);
      ms.checks += Date.now() - t;
      report.checks = result.steps.map((s) => ({ name: s.name, ok: s.ok, ms: s.ms }));
      if (result.ok) return batch;
      report.rebuilds++;
      const added = await this.addedPaths(batch);
      const tail = result.steps.filter((s) => !s.ok).map((s) => s.tail).join("\n");
      const named = new Set(failingRecordPaths(tail, [...added.keys()]).map((p) => added.get(p)!));
      const entries = batch.entries.map((e) => e.number);
      if (named.size > 0) {
        for (const n of named) report.dropped.push({ number: n, reason: "checks-failed", detail: "failed the record-group checks" });
        pool = pool.filter((c) => entries.includes(c.number) && !named.has(c.number));
      } else if (entries.length === 1) {
        report.dropped.push({ number: entries[0]!, reason: "checks-failed", detail: "failed the record-group checks" });
        return undefined;
      } else {
        // Nothing named: keep the older half; the rest waits for the next cycle.
        pool = pool.filter((c) => entries.includes(c.number)).slice(0, Math.ceil(entries.length / 2));
      }
    }
    return undefined;
  }

  /** Path → PR number for every file a batch entry adds. */
  private async addedPaths(batch: Batch): Promise<Map<string, number>> {
    const out = new Map<string, number>();
    let prev = batch.base;
    for (const e of batch.entries) {
      const names = (await this.git(["diff", "--name-only", "-z", prev, e.commit])).stdout.split("\0").filter(Boolean);
      for (const n of names) out.set(n, e.number);
      prev = e.commit;
    }
    return out;
  }

  async cycle(): Promise<CycleReport> {
    const t0 = Date.now();
    const points0 = this.gh.spent;
    const ms = { fetch: 0, build: 0, checks: 0, verify: 0, verdict: 0, push: 0, total: 0 };
    const report: CycleReport = { at: this.now().toISOString(), candidates: 0, ms, graphqlPoints: 0 };
    const finish = async () => {
      ms.total = Date.now() - t0;
      report.graphqlPoints = this.gh.spent - points0;
      await this.state.report(report);
      return report;
    };
    const floor = this.cfg.minGraphqlRemaining ?? 0;
    const remaining = this.gh.lastRate?.remaining;
    if (remaining !== undefined && remaining < floor && Date.parse(this.gh.lastRate!.resetAt) > this.now().getTime()) {
      report.held = `graphql-budget-low-${remaining}`;
      return finish();
    }
    await this.confirmPushed(report);
    await this.catchUp();
    const cands = this.pick();
    report.candidates = cands.length;
    if (cands.length === 0) return finish();
    const held = await this.holdReason();
    if (held && this.cfg.mode === "dry-run" && this.cfg.ignoreHoldInDryRun) report.held = `${held} (ignored: dry-run)`;
    else if (held) {
      report.held = held;
      return finish();
    }
    let t = Date.now();
    const confirmed = await this.confirmGates(cands, report);
    if (confirmed.length === 0) return finish();
    const base = await this.fetch(confirmed.map((c) => c.number));
    ms.fetch = Date.now() - t;
    // A fixed commit time per cycle: rebuilding the same PRs on the same base gives the same commits.
    const when = Math.floor(this.now().getTime() / 1000);
    const b: NonNullable<CycleReport["batch"]> = { base, tip: base, prs: [], dropped: [], checks: [], rebuilds: 0 };
    report.batch = b;
    let batch = await this.buildChecked(base, confirmed, when, b, ms);
    for (const d of b.dropped) {
      this.park(d.number, d.reason, d.reason === "head-missing" || d.reason === "head-moved");
      await this.state.prState(d.number, "dropped", { reason: d.reason, ...(d.detail ? { detail: d.detail } : {}) });
    }
    if (!batch) return finish();
    b.tip = batch.tip;
    b.prs = batch.entries.map((e) => e.number);

    // Re-read every head just before the push: a PR pushed to, closed, held or whose gate turned red since the
    // batch was built is never pushed with a stale head. It is left out and the rest is rebuilt and checked again in
    // this cycle (at most 3 times): with 300 PRs and a four-minute cycle a head moves in many cycles, and throwing
    // the whole batch away each time (the rule until 2026-12-15) cost a full cycle for one PR.
    for (let round = 0; ; round++) {
      t = Date.now();
      const live = await this.refresh(b.prs);
      ms.verify += Date.now() - t;
      const stale = batch.entries.filter((e) => {
        const v = this.eligible.get(e.number);
        return !live.has(e.number) || !v || v.headOid !== e.headOid;
      });
      if (stale.length === 0) break;
      for (const e of stale) {
        b.dropped.push({ number: e.number, reason: "head-moved", detail: "changed before the push" });
        this.park(e.number, "head-moved", true);
      }
      const out = new Set(stale.map((e) => e.number));
      const keep = batch.entries.filter((e) => !out.has(e.number)).map((e) => ({ number: e.number, headOid: e.headOid, title: this.eligible.get(e.number)?.title ?? "" }));
      if (round >= 3 || keep.length === 0 || keep.some((c) => !c.title)) return finish();
      const rebuilt = await this.buildChecked(base, keep, when, b, ms);
      for (const d of b.dropped) if (!this.parked.has(d.number)) this.park(d.number, d.reason, d.reason === "head-missing" || d.reason === "head-moved");
      if (!rebuilt) return finish();
      batch = rebuilt;
      b.tip = batch.tip;
      b.prs = batch.entries.map((e) => e.number);
      b.rebuilds++;
    }

    // The merge-group gate for every PR in the batch (lease, approvals, tier, form), as GitHub's queue gets it today.
    if (this.verdict) {
      t = Date.now();
      const v = await this.verdict(batch.entries.map((e) => ({ number: e.number, head_sha: e.headOid })), `train-${batch.tip.slice(0, 12)}`);
      ms.verdict = Date.now() - t;
      const failed = batch.entries.filter((e) => v.get(e.number)?.conclusion === "failure").map((e) => e.number);
      const unavailable = batch.entries.filter((e) => !v.has(e.number) || v.get(e.number)!.conclusion === "unavailable").map((e) => e.number);
      if (failed.length || unavailable.length) {
        b.verdict = { failed, unavailable };
        for (const n of failed) {
          this.park(n, "gate-failed");
          b.dropped.push({ number: n, reason: "gate-failed", detail: `merge-group gate: ${(v.get(n)?.reasons ?? []).join(",")}` });
          await this.state.prState(n, "dropped", { reason: "gate", reasons: v.get(n)?.reasons ?? [] });
        }
        for (const n of unavailable) this.park(n, "verdict-unavailable", true);
        // The verdict is per PR, so the PRs that passed keep theirs. Rebuild the batch from them alone and run the
        // checks again on that tree (seconds), then push in this cycle: what is pushed is still exactly a tree the
        // checks passed. Before 2026-12-15 the whole cycle was thrown away, and most batches hold a refused PR.
        const out = new Set([...failed, ...unavailable]);
        const keep = batch.entries.filter((e) => !out.has(e.number)).map((e) => ({ number: e.number, headOid: e.headOid, title: this.eligible.get(e.number)?.title ?? "" }));
        if (keep.length === 0 || keep.some((c) => !c.title)) return finish();
        const rebuilt = await this.buildChecked(base, keep, when, b, ms);
        for (const d of b.dropped) if (!this.parked.has(d.number)) this.park(d.number, d.reason, d.reason === "head-missing" || d.reason === "head-moved");
        if (!rebuilt) return finish();
        batch = rebuilt;
        b.tip = batch.tip;
        b.prs = batch.entries.map((e) => e.number);
        b.rebuilds++;
        t = Date.now();
        const again = await this.refresh(b.prs);
        ms.verify += Date.now() - t;
        if (batch.entries.some((e) => !again.has(e.number) || this.eligible.get(e.number)?.headOid !== e.headOid)) return finish();
      } else b.verdict = "passed";
    } else b.verdict = "skipped-local";

    t = Date.now();
    if (this.cfg.mode === "live") {
      // Fast-forward only: Ruleset M refuses anything else, and a moved main makes this fail safely.
      await this.git(["push", "--quiet", "--porcelain", "origin", `${batch.tip}:refs/heads/${this.cfg.base}`], { env: await this.gh.gitEnv() });
      if (!(await isAncestor(this.git, base, batch.tip))) throw new Error("pushed tip does not descend from base");
      const at = this.now().getTime();
      for (const e of batch.entries) {
        this.pushed.set(e.number, { head: e.headOid, at });
        await this.state.prState(e.number, "merged", { commit: e.commit, tip: batch.tip });
      }
    } else {
      for (const e of batch.entries) {
        this.park(e.number, "would-merge");
        await this.state.prState(e.number, "would-merge", { commit: e.commit, tip: batch.tip, at: report.at });
      }
    }
    for (let i = 0; i < batch.entries.length; i++) this.batchedAt.push(this.now().getTime());
    ms.push = Date.now() - t;
    report.pushed = { tip: batch.tip, prs: b.prs, dryRun: this.cfg.mode !== "live" };
    return finish();
  }

  /** Why each open PR is not eligible, counted (the dry-run report and the status API). */
  skipCounts(): Record<string, number> {
    const c: Record<string, number> = {};
    for (const v of this.skips.values()) c[v.skip] = (c[v.skip] ?? 0) + 1;
    return c;
  }

  /** The latest verdict per open PR the train has seen (status API). */
  *verdicts(): IterableIterator<[number, Verdict]> {
    yield* this.eligible;
    yield* this.skips;
  }

  get eligibleCount(): number {
    return this.eligible.size;
  }
}
