// Off-main-thread GET /api/v1/snapshot. The body is ~100+ MB of JSON: building it on the API's one event loop pegged the core
// and starved every other request. A worker thread opens its own read-only SQLite connection, builds the exact same
// object `readSnapshot` builds, serializes and gzips it, and hands back one transferred buffer. The main thread only
// caches and serves that buffer: stale-while-revalidate, one build in flight, last good build kept on failure.
import { Worker } from "node:worker_threads";
import { gunzip, gzipSync } from "node:zlib";
import type { Ctx } from "./context.ts";
import { buildSnapshot } from "./snapshot.ts";

/** A snapshot is fresh for this long; the site build accepts up to 5 minutes. */
export const SNAPSHOT_TTL_MS = 15_000;
/** Do not hammer a failing build: the next attempt waits at least this long. */
export const SNAPSHOT_RETRY_MS = 5_000;
/** A build running longer than this is abandoned and its worker replaced. */
export const SNAPSHOT_BUILD_TIMEOUT_MS = 300_000;

export interface SnapshotBlob {
  /** gzip of the exact JSON `JSON.stringify(buildSnapshot(...))` produces. */
  readonly gzip: Uint8Array;
  /** Uncompressed JSON size in bytes. */
  readonly rawBytes: number;
  /** The `generated_at` inside the body (the instant the build read the database). */
  readonly generatedAt: string;
  /** Clock reading when the build started; ages the blob. */
  readonly builtAtMs: number;
}

export type SnapshotBuilder = (nowMs: number) => Promise<Omit<SnapshotBlob, "builtAtMs">>;

/** Serialize and compress a built snapshot. Shared by the worker and by in-process equivalence checks. */
export function encodeSnapshot(snapshot: { generated_at: string }): Omit<SnapshotBlob, "builtAtMs"> {
  const raw = Buffer.from(JSON.stringify(snapshot));
  return { gzip: gzipSync(raw, { level: 4 }), rawBytes: raw.length, generatedAt: snapshot.generated_at };
}

/** The old in-process path, for equivalence tests and as the fallback builder. */
export function buildSnapshotInProcess(ctx: Ctx): SnapshotBuilder {
  return async (nowMs) => encodeSnapshot(buildSnapshot({ ...ctx, now: () => new Date(nowMs) }));
}

export interface SnapshotServiceOptions {
  build: SnapshotBuilder;
  nowMs: () => number;
  ttlMs?: number;
  retryMs?: number;
  /** Called with a build failure; the last good blob keeps being served. Never receives secrets, only the error. */
  onError?: (error: unknown) => void;
}

/**
 * Stale-while-revalidate cache around a builder. `get()` never blocks on a rebuild once a good blob exists, and
 * concurrent callers (and the background refresh) share one in-flight build.
 */
export class SnapshotService {
  private good: SnapshotBlob | null = null;
  private inflight: Promise<SnapshotBlob> | null = null;
  private nextAttemptAt = 0;
  private lastError: unknown = null;
  private builds = 0;
  private readonly ttl: number;
  private readonly retry: number;

  private readonly opts: SnapshotServiceOptions;

  // No parameter properties: the worker entry imports this module and runs as plain type-stripped TypeScript under Node.
  constructor(opts: SnapshotServiceOptions) {
    this.opts = opts;
    this.ttl = opts.ttlMs ?? SNAPSHOT_TTL_MS;
    this.retry = opts.retryMs ?? SNAPSHOT_RETRY_MS;
  }

  get stats() {
    return { builds: this.builds, inflight: this.inflight !== null, hasGood: this.good !== null, lastError: this.lastError };
  }

  /** The cached blob when one exists (refreshing it in the background if stale); otherwise waits for the one build. */
  async get(): Promise<SnapshotBlob> {
    const now = this.opts.nowMs();
    const good = this.good;
    if (good) {
      if (now - good.builtAtMs >= this.ttl && now >= this.nextAttemptAt) void this.refresh().catch(() => undefined);
      return good;
    }
    return this.inflight ?? this.refresh();
  }

  /** Start a build unless one is running. Resolves with the new blob, or rejects (the last good blob is kept). */
  refresh(): Promise<SnapshotBlob> {
    if (this.inflight) return this.inflight;
    const started = this.opts.nowMs();
    this.builds++;
    const run = this.opts.build(started).then((built) => {
      const blob: SnapshotBlob = { ...built, builtAtMs: started };
      this.good = blob;
      this.lastError = null;
      return blob;
    }, (error: unknown) => {
      this.lastError = error;
      this.nextAttemptAt = this.opts.nowMs() + this.retry;
      try { this.opts.onError?.(error); } catch { /* reporting must not fail the request */ }
      throw error;
    }).finally(() => { this.inflight = null; });
    this.inflight = run;
    return run;
  }

  /** Age of the served blob in ms, or null before the first build. */
  age(): number | null {
    return this.good ? Math.max(0, this.opts.nowMs() - this.good.builtAtMs) : null;
  }
}

/** Gunzip without blocking the event loop (zlib's thread pool), for clients that do not accept gzip. */
export function gunzipAsync(bytes: Uint8Array): Promise<Uint8Array> {
  return new Promise((resolve, reject) => gunzip(bytes, (err, out) => (err ? reject(err) : resolve(out))));
}

export function acceptsGzip(header: string | null | undefined): boolean {
  if (!header) return false;
  for (const part of header.split(",")) {
    const [coding, ...params] = part.trim().split(";");
    if (coding?.trim().toLowerCase() !== "gzip" && coding?.trim() !== "*") continue;
    const q = params.map((p) => /^\s*q\s*=\s*([\d.]+)\s*$/i.exec(p)?.[1]).find((v) => v !== undefined);
    return q === undefined || Number(q) > 0;
  }
  return false;
}

// ---- worker plumbing ------------------------------------------------------------------------------------------------

/** The slice of the main thread's context a snapshot read needs. Only plain, cloneable data. */
export interface SnapshotCtxState {
  config: Ctx["config"];
  policy: Ctx["policy"];
  governance: Ctx["governance"];
  repo: Ctx["repo"];
  repoRoot: string;
}

export type WorkerRequest =
  | { type: "init"; dbPath: string }
  | { type: "ctx"; state: SnapshotCtxState }
  | { type: "build"; id: number; nowMs: number };

export type WorkerReply =
  | { id: number; ok: true; gzip: ArrayBuffer; rawBytes: number; generatedAt: string }
  | { id: number; ok: false; error: string };

/** Where the worker entry lives next to this module: `.ts` from source, `.js` inside the bundled release. */
function workerUrl(): URL {
  const ext = import.meta.url.endsWith(".js") ? ".js" : ".ts";
  return new URL(`./snapshot-worker${ext}`, import.meta.url);
}

export interface WorkerBuilder {
  build: SnapshotBuilder;
  dispose(): Promise<void>;
}

/**
 * Builder backed by one long-lived worker. The worker is replaced after a crash or timeout; a build in flight when it
 * dies fails (the service keeps the last good blob). Context data is re-sent only when its identity changes
 * (content sync swaps repo, policy, governance and repoRoot).
 */
export function createWorkerBuilder(ctx: Ctx, dbPath: string, opts: { timeoutMs?: number; url?: URL; execArgv?: string[] } = {}): WorkerBuilder {
  const timeoutMs = opts.timeoutMs ?? SNAPSHOT_BUILD_TIMEOUT_MS;
  let worker: Worker | null = null;
  let sent: SnapshotCtxState | null = null;
  let nextId = 1;
  let disposed = false;
  let pending: { id: number; resolve: (r: Omit<SnapshotBlob, "builtAtMs">) => void; reject: (e: Error) => void; timer: ReturnType<typeof setTimeout> } | null = null;

  const failPending = (error: Error) => {
    const p = pending;
    pending = null;
    if (p) { clearTimeout(p.timer); p.reject(error); }
  };
  const retire = (w: Worker, error: Error) => {
    if (worker === w) { worker = null; sent = null; }
    failPending(error);
    void w.terminate();
  };
  const spawn = (): Worker => {
    const w = new Worker(opts.url ?? workerUrl(), opts.execArgv ? { execArgv: opts.execArgv } : undefined);
    w.on("message", (m: WorkerReply) => {
      const p = pending;
      if (!p || p.id !== m.id) return;
      pending = null;
      clearTimeout(p.timer);
      if (m.ok) p.resolve({ gzip: new Uint8Array(m.gzip), rawBytes: m.rawBytes, generatedAt: m.generatedAt });
      else p.reject(new Error(`snapshot worker: ${m.error}`));
    });
    w.on("error", (e) => retire(w, e instanceof Error ? e : new Error("snapshot worker error")));
    w.on("exit", () => retire(w, new Error("snapshot worker exited")));
    w.postMessage({ type: "init", dbPath } satisfies WorkerRequest);
    return w;
  };

  return {
    build(nowMs) {
      if (disposed) return Promise.reject(new Error("snapshot worker disposed"));
      if (pending) return Promise.reject(new Error("snapshot build already running"));
      const w = (worker ??= spawn());
      const state: SnapshotCtxState = { config: ctx.config, policy: ctx.policy, governance: ctx.governance, repo: ctx.repo, repoRoot: ctx.repoRoot };
      if (!sent || sent.config !== state.config || sent.policy !== state.policy || sent.governance !== state.governance || sent.repo !== state.repo || sent.repoRoot !== state.repoRoot) {
        w.postMessage({ type: "ctx", state } satisfies WorkerRequest);
        sent = state;
      }
      const id = nextId++;
      return new Promise((resolve, reject) => {
        const timer = setTimeout(() => retire(w, new Error("snapshot build timed out")), timeoutMs);
        pending = { id, resolve, reject, timer };
        w.postMessage({ type: "build", id, nowMs } satisfies WorkerRequest);
      });
    },
    async dispose() {
      disposed = true;
      const w = worker;
      worker = null;
      failPending(new Error("snapshot worker disposed"));
      await w?.terminate();
    },
  };
}
