// Content sync from main (ADR 0031). The release tarball's content/ is fixed at packaging time; this module keeps
// the API's content current between releases: on a push to main, and on a fallback timer, it fetches the public
// repo at the pushed (or latest main) commit into a versioned directory outside the release, verifies it, imports
// it, and only then swaps `current` atomically. Any failure keeps the last good content and is audited and logged
// with the stable marker "ALERT content-sync-failed". Reads only: GitHub's commits, compare and tarball endpoints.
import { spawn } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync, readlinkSync, renameSync, rmSync, statSync, symlinkSync, writeFileSync } from "node:fs";
import { rm, writeFile } from "node:fs/promises";
import { join, resolve } from "node:path";
import { loadPolicy, loadRepoAsync, type RepoContent } from "@shrincs/checker";
import { appendAudit } from "./audit.ts";
import type { Ctx } from "./context.ts";
import { importRepo, type ImportResult } from "./tasks.ts";
import { iso } from "./util.ts";

const SHA40 = /^[0-9a-f]{40}$/;
const KEEP = 3;

export interface CommitInfo {
  sha: string;
  /** Committer date, ISO 8601. */
  date: string;
}

/** Read-only access to the public content repo. Injectable for tests. */
export interface ContentFetcher {
  /** The head of main; null when unchanged since the last call (conditional request). */
  latest(): Promise<CommitInfo | null>;
  commit(sha: string): Promise<CommitInfo>;
  /** A gzip tarball of the repo at `sha` (GitHub's: one top directory `<owner>-<repo>-<short sha>/`). */
  tarball(sha: string): Promise<Uint8Array>;
  /** True when `sha` is already contained in `head` (the same commit or an ancestor of it). Optional. */
  contains?(head: string, sha: string): Promise<boolean>;
  /**
   * Called after every sync. `ok` is true when the commit `latest()` returned (if any) was imported or deliberately
   * skipped. A fetcher with a conditional main lookup keeps that response's ETag only then, and forgets its ETag when
   * `ok` is false, so a failed sync is retried by the next poll instead of answered with 304. Optional.
   */
  settle?(ok: boolean): void;
}

/** GitHub REST, unauthenticated or with a read-only token; ETag on the main lookup so the timer costs no rate limit. */
export class GitHubContentFetcher implements ContentFetcher {
  /** ETag of the last main lookup whose commit was dealt with; sent as If-None-Match. */
  private etag: string | null = null;
  /** ETag of the latest main lookup, held until `settle` says whether its commit was dealt with. */
  private pendingEtag: string | null | undefined = undefined;
  /**
   * `token`: a fixed token, or a source of short-lived ones (the broker read credential). Without one the requests are
   * anonymous, and GitHub allows 60 of those an hour per address: on 2026-12-13 a busy merge queue used them up and
   * every sync failed with HTTP 403.
   */
  constructor(private readonly repo: string, private readonly token: string | (() => Promise<string>) | null = null, private readonly timeoutMs = 30_000) {}
  private async headers(extra: Record<string, string> = {}): Promise<Record<string, string>> {
    const token = typeof this.token === "function" ? await this.token() : this.token;
    return { Accept: "application/vnd.github+json", "User-Agent": "shrincs-review-api", ...(token ? { Authorization: `Bearer ${token}` } : {}), ...extra };
  }
  /** True when `sha` is already contained in `head` (`head` is the same commit or a descendant). */
  async contains(head: string, sha: string): Promise<boolean> {
    const res = await fetch(`https://api.github.com/repos/${this.repo}/compare/${sha}...${head}`, { headers: await this.headers(), signal: AbortSignal.timeout(this.timeoutMs) });
    // 404: GitHub does not know `head` (a release cut from a commit that is no longer reachable): it cannot be shown to
    // contain `sha`, so the sync proceeds rather than failing on every run.
    if (res.status === 404) return false;
    if (!res.ok) throw new Error(`compare/${sha}...${head}: HTTP ${res.status}`);
    const j = (await res.json()) as { status?: string };
    return j.status === "ahead" || j.status === "identical";
  }
  private async commitAt(ref: string, conditional: boolean): Promise<CommitInfo | null> {
    const h = await this.headers(conditional && this.etag ? { "If-None-Match": this.etag } : {});
    const res = await fetch(`https://api.github.com/repos/${this.repo}/commits/${ref}`, { headers: h, signal: AbortSignal.timeout(this.timeoutMs) });
    if (res.status === 304) return null;
    if (!res.ok) throw new Error(`commits/${ref}: HTTP ${res.status}`);
    if (conditional) this.pendingEtag = res.headers.get("etag");
    const j = (await res.json()) as { sha?: string; commit?: { committer?: { date?: string } } };
    if (!j.sha || !SHA40.test(j.sha)) throw new Error(`commits/${ref}: no sha`);
    return { sha: j.sha, date: j.commit?.committer?.date ?? "" };
  }
  async latest(): Promise<CommitInfo | null> {
    return this.commitAt("main", true);
  }
  settle(ok: boolean): void {
    if (!ok) this.etag = null;
    else if (this.pendingEtag !== undefined) this.etag = this.pendingEtag;
    this.pendingEtag = undefined;
  }
  async commit(sha: string): Promise<CommitInfo> {
    return (await this.commitAt(sha, false)) as CommitInfo;
  }
  async tarball(sha: string): Promise<Uint8Array> {
    // api.github.com redirects to codeload.github.com (both on the egress allow list).
    const res = await fetch(`https://api.github.com/repos/${this.repo}/tarball/${sha}`, { headers: await this.headers(), redirect: "follow", signal: AbortSignal.timeout(4 * this.timeoutMs) });
    if (!res.ok) throw new Error(`tarball/${sha}: HTTP ${res.status}`);
    return new Uint8Array(await res.arrayBuffer());
  }
}

export interface SyncState extends CommitInfo {
  at: string;
}

export type SyncOutcome =
  | { status: "imported"; sha: string; result: ImportResult }
  | { status: "unchanged"; sha: string | null }
  | { status: "older"; sha: string; current: string }
  | { status: "failed"; sha: string | null; error: string };

export interface ContentSyncOptions {
  /** Versioned content directories live here: `<stateDir>/<sha>/`, `<stateDir>/current` -> `<sha>`, `state.json`. */
  stateDir: string;
  fetcher: ContentFetcher;
  log?: (line: string) => void;
  /** Least time between the starts of two runs; triggers inside it collapse into one later run. Absent or 0: no limit. */
  minGapMs?: number;
}

/** The release's own commit and date (release.json beside content/, written by scripts/package/host.ts). */
export function releaseInfo(contentRoot: string): Partial<CommitInfo> {
  const p = join(contentRoot, "..", "release.json");
  if (!existsSync(p)) return {};
  try {
    const j = JSON.parse(readFileSync(p, "utf8")) as { git_commit?: string; git_commit_date?: string };
    return { ...(j.git_commit ? { sha: j.git_commit } : {}), ...(j.git_commit_date ? { date: j.git_commit_date } : {}) };
  } catch {
    return {};
  }
}

export function readState(stateDir: string): SyncState | null {
  const p = join(stateDir, "state.json");
  if (!existsSync(p)) return null;
  try {
    const s = JSON.parse(readFileSync(p, "utf8")) as SyncState;
    return SHA40.test(s.sha) && existsSync(join(stateDir, s.sha)) ? s : null;
  } catch {
    return null;
  }
}

/**
 * Boot choice (ADR 0031): the last synced content if it is strictly newer than the release's content, else the
 * release. A release without a recorded date is treated as newer (installing it is a deliberate act); the immediate
 * sync after boot then moves to the latest main either way.
 */
export function bootContentRoot(releaseRoot: string, stateDir: string): { root: string; source: "release" | "synced"; sha: string | null; date: string | null } {
  const rel = releaseInfo(releaseRoot);
  const st = readState(stateDir);
  if (st && st.sha !== rel.sha && rel.date && st.date && Date.parse(st.date) > Date.parse(rel.date)) {
    return { root: join(stateDir, st.sha), source: "synced", sha: st.sha, date: st.date };
  }
  return { root: releaseRoot, source: "release", sha: rel.sha ?? null, date: rel.date ?? null };
}

function runTarExtract(file: string, out: string): Promise<void> {
  return new Promise((resolveP, rejectP) => {
    const child = spawn("tar", ["-xzf", file, "-C", out, "--no-same-owner", "--no-same-permissions"], { stdio: ["ignore", "ignore", "pipe"] });
    let stderr = "";
    child.stderr.setEncoding("utf8");
    child.stderr.on("data", (chunk: string) => { if (stderr.length < 500) stderr += chunk; });
    child.on("error", (err) => rejectP(new Error(`tar: ${err.message.slice(0, 200)}`)));
    child.on("close", (code) => {
      if (code === 0) resolveP();
      else rejectP(new Error(`tar: ${(stderr.trim() || `exit ${code}`).slice(0, 200)}`));
    });
  });
}

export class ContentSync {
  private running: Promise<SyncOutcome> | null = null;
  private queued: string | undefined | null = null; // null: nothing queued; undefined: "latest"
  private hasQueued = false;
  /** When the last run started (wall clock), and the timer of a run held back by `minGapMs`. */
  private lastStart = 0;
  private timer: ReturnType<typeof setTimeout> | null = null;
  private readonly log: (line: string) => void;
  /** Commit the API's content is at (release commit at boot, then each synced commit). */
  currentSha: string | null;
  currentDate: string | null;

  constructor(private readonly ctx: Ctx, private readonly opts: ContentSyncOptions, boot: Partial<CommitInfo> = {}) {
    this.log = opts.log ?? ((l) => console.log(l));
    this.currentSha = boot.sha ?? null;
    this.currentDate = boot.date ?? null;
  }

  /** Fire and forget (push events, timer). Coalesces: one run at a time, at most one queued behind it. */
  trigger(sha?: string): { scheduled: true; sha: string | null } {
    if (this.running || this.timer) {
      this.queued = sha;
      this.hasQueued = true;
    } else if (this.wait() > 0) {
      this.later();
    } else {
      void this.sync(sha);
    }
    return { scheduled: true, sha: sha ?? null };
  }

  /**
   * Milliseconds until the next run may start (`minGapMs`, 0 = no limit). One import reads every task and blocks the
   * process while it does; with 13,000 tasks that is about 30 s, and a merge queue that lands a commit a minute had the
   * API frozen most of the time (2026-12-13). Triggers inside the gap collapse into one run of the latest main.
   */
  private wait(): number {
    const gap = this.opts.minGapMs ?? 0;
    return gap > 0 ? Math.max(0, this.lastStart + gap - Date.now()) : 0;
  }

  private later(): void {
    if (this.timer) return;
    this.timer = setTimeout(() => {
      this.timer = null;
      this.hasQueued = false;
      this.queued = null;
      void this.sync(); // the latest main, whatever commits were named while waiting
    }, this.wait());
    this.timer.unref?.();
  }

  /** Stop a held-back run (shutdown, tests). */
  stop(): void {
    if (this.timer) clearTimeout(this.timer);
    this.timer = null;
  }

  /** Run one sync now; never throws. */
  sync(sha?: string): Promise<SyncOutcome> {
    if (this.running) return this.running;
    this.lastStart = Date.now();
    this.running = this.syncOnce(sha).finally(() => {
      this.running = null;
      if (this.hasQueued) {
        if (this.wait() > 0) {
          this.later();
          return;
        }
        const next = this.queued ?? undefined;
        this.hasQueued = false;
        this.queued = null;
        void this.sync(next);
      }
    });
    return this.running;
  }

  private async syncOnce(sha?: string): Promise<SyncOutcome> {
    const out = await this.attempt(sha);
    // The main lookup's ETag counts only once its commit was imported or skipped on purpose: after a failure the next
    // poll must fetch main again, not get a 304 while the old content is still installed.
    this.opts.fetcher.settle?.(out.status !== "failed");
    return out;
  }

  private async attempt(sha?: string): Promise<SyncOutcome> {
    let target: CommitInfo | null = null;
    try {
      if (sha !== undefined && !SHA40.test(sha)) throw new Error(`not a commit sha: ${sha}`);
      target = sha ? await this.opts.fetcher.commit(sha) : await this.opts.fetcher.latest();
      if (!target) return { status: "unchanged", sha: this.currentSha };
      if (sha && target.sha !== sha) throw new Error(`commit lookup returned ${target.sha}, expected ${sha}`);
      if (target.sha === this.currentSha) return { status: "unchanged", sha: target.sha };
      // Ancestry decides, not dates: merge-queue commits carry the date their group was built, so a child can be dated
      // before its parent, and a release can be cut from a commit dated after main's head (2026-12-13: syncing stopped
      // for both reasons, and a delayed push could have rolled content back). Skip `target` only when the content in
      // use already contains it; otherwise import it, which includes a `currentSha` that is not on main (a release cut
      // from a branch). One compare per candidate import; the unchanged paths above cost none. A fetcher that cannot
      // answer `contains` keeps the date rule.
      const { fetcher } = this.opts;
      const older = this.currentSha && fetcher.contains
        ? await fetcher.contains(this.currentSha, target.sha)
        : Boolean(this.currentDate && target.date && Date.parse(target.date) < Date.parse(this.currentDate));
      if (older) {
        this.log(JSON.stringify({ msg: "content-sync.older", sha: target.sha, current: this.currentSha }));
        return { status: "older", sha: target.sha, current: this.currentSha ?? "" };
      }
      const { dir, policy, repo } = await this.fetchVerified(target.sha);
      const result = this.importAndSwap(dir, target, policy, repo);
      this.log(JSON.stringify({ msg: "content-sync.imported", sha: target.sha, ...result }));
      void this.prune();
      return { status: "imported", sha: target.sha, result };
    } catch (e) {
      const error = String(e instanceof Error ? e.message : e).slice(0, 500);
      this.log(`ALERT content-sync-failed ${JSON.stringify({ msg: "content-sync.failed", sha: target?.sha ?? sha ?? null, kept: this.currentSha, error })}`);
      try {
        appendAudit(this.ctx.db, { at: iso(this.ctx.now()), actor: "system:content-sync", op: "content.sync", object: target?.sha ?? sha ?? "main", new_state: "failed", reason: error, request_id: "content-sync", data: { kept: this.currentSha } });
      } catch {
        // the audit write itself failed; the log line above is the alert
      }
      return { status: "failed", sha: target?.sha ?? sha ?? null, error };
    }
  }

  /** Download, unpack asynchronously, check the top directory names the commit, and load it once cooperatively. */
  private async fetchVerified(sha: string): Promise<{ dir: string; policy: Ctx["policy"]; repo: RepoContent }> {
    const { stateDir } = this.opts;
    mkdirSync(stateDir, { recursive: true }); // an unwritable state dir fails this sync (alerted), never the API
    const final = join(stateDir, sha);
    if (existsSync(final)) {
      const policy = loadPolicy(final);
      return { dir: final, policy, repo: await loadRepoAsync(final) };
    }
    const tmp = join(stateDir, `.tmp-${sha}-${process.pid}`);
    await rm(tmp, { recursive: true, force: true });
    mkdirSync(tmp, { recursive: true });
    try {
      const tgz = await this.opts.fetcher.tarball(sha);
      const file = join(tmp, "content.tar.gz");
      await writeFile(file, tgz);
      const out = join(tmp, "x");
      mkdirSync(out);
      await runTarExtract(file, out);
      const tops = readdirSync(out);
      if (tops.length !== 1 || !statSync(join(out, tops[0] as string)).isDirectory()) throw new Error(`tarball must have one top directory, got ${tops.length}`);
      const m = /-([0-9a-f]{7,40})$/.exec(tops[0] as string);
      if (!m || !sha.startsWith(m[1] as string)) throw new Error(`tarball top directory ${tops[0]} does not name commit ${sha}`);
      const root = join(out, tops[0] as string);
      if (!existsSync(join(root, "config", "project.json"))) throw new Error("content has no config/project.json");
      const policy = loadPolicy(root);
      const repo = await loadRepoAsync(root); // throws on malformed front matter, as CI does; read once and handed to the import
      renameSync(root, final);
      repo.root = final; // the directory it was read from has just been renamed
      return { dir: final, policy, repo };
    } finally {
      await rm(tmp, { recursive: true, force: true }).catch(() => {});
    }
  }

  /** Import first; swap `current` and state.json only after the import succeeded. */
  private importAndSwap(dir: string, target: CommitInfo, policy: Ctx["policy"], repo: RepoContent): ImportResult {
    const { ctx } = this;
    const prev = { root: ctx.repoRoot, policy: ctx.policy, repo: ctx.repo, governance: ctx.governance };
    let result: ImportResult;
    try {
      ctx.policy = policy;
      ctx.repoRoot = dir;
      result = importRepo(ctx, "content-sync", "system:content-sync", repo);
    } catch (e) {
      Object.assign(ctx, { repoRoot: prev.root, policy: prev.policy, repo: prev.repo, governance: prev.governance });
      throw e;
    }
    const { stateDir } = this.opts;
    const link = join(stateDir, "current");
    const tmpLink = join(stateDir, `.current-${process.pid}`);
    rmSync(tmpLink, { force: true });
    symlinkSync(target.sha, tmpLink);
    renameSync(tmpLink, link);
    const state: SyncState = { ...target, at: iso(ctx.now()) };
    writeFileSync(join(stateDir, ".state.json.tmp"), `${JSON.stringify(state)}\n`);
    renameSync(join(stateDir, ".state.json.tmp"), join(stateDir, "state.json"));
    appendAudit(ctx.db, { at: iso(ctx.now()), actor: "system:content-sync", op: "content.sync", object: target.sha, prior_state: this.currentSha, new_state: "imported", request_id: "content-sync", data: { ...result, date: target.date } });
    this.currentSha = target.sha;
    this.currentDate = target.date || this.currentDate;
    return result;
  }

  private async prune(): Promise<void> {
    const { stateDir } = this.opts;
    let keep = "";
    try {
      keep = readlinkSync(join(stateDir, "current"));
    } catch {
      return;
    }
    const dirs = readdirSync(stateDir).filter((d) => SHA40.test(d) && d !== keep)
      .map((d) => ({ d, t: statSync(join(stateDir, d)).mtimeMs })).sort((a, b) => b.t - a.t);
    for (const { d } of dirs.slice(KEEP - 1)) {
      if (resolve(stateDir, d) !== resolve(this.ctx.repoRoot)) {
        await rm(join(stateDir, d), { recursive: true, force: true }).catch(() => {});
      }
    }
  }
}
