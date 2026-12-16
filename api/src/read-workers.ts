// Main-thread side of the read workers. Building the 130 MB snapshot and searching the corpus took whole seconds of the
// API's only event loop (2026-12-15); both only read, so they run on other cores over read-only connections.
import { existsSync } from "node:fs";
import { Worker } from "node:worker_threads";
import type { Ctx } from "./context.ts";
import { InvalidParams, TooLarge, type ToolCallerAuth } from "./mcp/tools.ts";
import type { ReadJob, ReadState, SnapshotBody, WorkerInit, WorkerReply, WorkerRequest } from "./read-worker-protocol.ts";

/** The worker could not answer (it died, or the job failed for a reason that is not the caller's). The caller may run the read itself. */
export class ReadWorkerUnavailable extends Error {
  override readonly name = "ReadWorkerUnavailable";
}
/** The worker is alive but too slow or too busy. Running the read on the main thread would make that worse. */
export class ReadWorkerBusy extends Error {}

export interface ReadWorkerOptions extends WorkerInit {
  /** Worker entry (tests bundle their own). Default: next to this module, `.js` in a release and `.ts` from source. */
  url?: URL;
  timeoutMs?: number;
  maxPending?: number;
  /** Called when the worker dies or a job fails in it, which callers otherwise only notice as slowness. */
  onFailure?: (reason: string) => void;
}

interface Pending {
  resolve: (value: SnapshotBody | string) => void;
  reject: (error: Error) => void;
  timer: ReturnType<typeof setTimeout>;
  onWorked?: (ms: number) => void;
}

const RESPAWN_AFTER_MS = 5_000;

export class ReadWorker {
  private worker: Worker | null = null;
  private sent: ReadState | null = null;
  private readonly pending = new Map<number, Pending>();
  private nextId = 1;
  private diedAt = -Infinity;
  private disposed = false;
  private readonly ctx: Ctx;
  private readonly opts: ReadWorkerOptions;
  private readonly onThroughput: (people: number[]) => void;

  constructor(ctx: Ctx, opts: ReadWorkerOptions, onThroughput: (people: number[]) => void) {
    this.ctx = ctx;
    this.opts = opts;
    this.onThroughput = onThroughput;
  }

  private retire(worker: Worker, error: Error): void {
    if (this.worker !== worker) return;
    this.worker = null;
    this.sent = null;
    this.diedAt = performance.now();
    if (!this.disposed) this.opts.onFailure?.(error.message);
    for (const p of this.pending.values()) {
      clearTimeout(p.timer);
      p.reject(error);
    }
    this.pending.clear();
    void worker.terminate();
  }

  private start(): Worker {
    if (this.worker) return this.worker;
    if (this.disposed || performance.now() - this.diedAt < RESPAWN_AFTER_MS) throw new ReadWorkerUnavailable("read worker is down");
    const { dbPath, spoolDir } = this.opts;
    const worker = new Worker(this.opts.url ?? readWorkerUrl(), { workerData: { dbPath, spoolDir } satisfies WorkerInit });
    worker.on("message", (m: WorkerReply) => this.settle(m));
    worker.on("error", (e) => this.retire(worker, new ReadWorkerUnavailable(e instanceof Error ? e.name : "read worker error")));
    worker.on("exit", () => this.retire(worker, new ReadWorkerUnavailable("read worker exited")));
    // Requests and the server keep the process alive, not this thread.
    worker.unref();
    return (this.worker = worker);
  }

  private settle(m: WorkerReply): void {
    const p = this.pending.get(m.id);
    if (!p) return;
    this.pending.delete(m.id);
    clearTimeout(p.timer);
    p.onWorked?.(m.ms);
    if (!m.ok) {
      if (m.kind === "failed") this.opts.onFailure?.(m.message);
      p.reject(m.kind === "invalid-params" ? new InvalidParams(m.message) : m.kind === "too-large" ? new TooLarge(m.message) : new ReadWorkerUnavailable(m.message));
      return;
    }
    if (m.throughput.length > 0) this.onThroughput(m.throughput);
    p.resolve(m.value);
  }

  /** Send the current policy, governance and content root if they changed (a content sync replaces them). */
  refresh(): void {
    const { config, policy, governance, repoRoot } = this.ctx;
    const worker = this.start();
    const s = this.sent;
    if (s && s.config === config && s.policy === policy && s.governance === governance && s.repoRoot === repoRoot) return;
    this.sent = { config, policy, governance, repoRoot, autoReviewGate: Boolean(this.ctx.autoReview || this.ctx.autoReviewGate) };
    worker.postMessage({ type: "state", state: this.sent } satisfies WorkerRequest);
  }

  private request(job: ReadJob, onWorked?: (ms: number) => void): Promise<SnapshotBody | string> {
    return new Promise((resolve, reject) => {
      if (this.pending.size >= (this.opts.maxPending ?? 64)) throw new ReadWorkerBusy("too many reads waiting");
      this.refresh();
      const worker = this.start();
      const id = this.nextId++;
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new ReadWorkerBusy("read timed out"));
      }, this.opts.timeoutMs ?? 60_000);
      this.pending.set(id, { resolve, reject, timer, onWorked });
      worker.postMessage({ type: "job", id, job } satisfies WorkerRequest);
    });
  }

  snapshot(nowMs: number): Promise<SnapshotBody> {
    return this.request({ type: "snapshot", nowMs }) as Promise<SnapshotBody>;
  }

  /** `onWorked` gets the worker time the call took, if the worker answered. */
  tool(name: string, args: unknown, auth?: ToolCallerAuth, onWorked?: (ms: number) => void): Promise<string> {
    return this.request({
      type: "tool", nowMs: this.ctx.now().getTime(), name, args: args ?? {},
      ...(auth ? { auth: { person: auth.person, requestId: auth.requestId } } : {}),
    }, onWorked) as Promise<string>;
  }

  async dispose(): Promise<void> {
    this.disposed = true;
    const worker = this.worker;
    if (!worker) return;
    this.retire(worker, new ReadWorkerUnavailable("read worker disposed"));
    await worker.terminate();
  }
}

export function readWorkerUrl(): URL {
  const ext = import.meta.url.endsWith(".js") ? ".js" : ".ts";
  return new URL(`./read-worker${ext}`, import.meta.url);
}

/** File of the main database, or null for an in-memory one, which another connection cannot read. */
export function databaseFile(db: Ctx["db"]): string | null {
  const main = (db.prepare("PRAGMA database_list").all() as { name: string; file: string | null }[]).find((r) => r.name === "main");
  return main?.file && existsSync(main.file) ? main.file : null;
}
