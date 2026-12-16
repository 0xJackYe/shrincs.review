// Read worker entry: builds the public snapshot or runs corpus-based MCP tools on another core. It has its own read-only
// SQLite connection (WAL: it never blocks the writer, and a write fails) and its own copy of the content.
import { DatabaseSync } from "node:sqlite";
import { parentPort, workerData } from "node:worker_threads";
import { gzipSync } from "node:zlib";
import { LeanRecordCache, loadRepoAsync, type RepoContent } from "@shrincs/checker";
import type { Ctx } from "./context.ts";
import { corpus } from "./mcp/corpus.ts";
import { SearchIndex } from "./mcp/search-index.ts";
import { InvalidParams, TooLarge, callTool } from "./mcp/tools.ts";
import type { ReadJob, ReadState, SnapshotBody, WorkerInit, WorkerReply, WorkerRequest } from "./read-worker-protocol.ts";
import { buildSnapshot } from "./snapshot.ts";

const port = parentPort;
if (!port) throw new Error("read-worker must run as a worker thread");
const init = workerData as WorkerInit;
const db = new DatabaseSync(init.dbPath, { readOnly: true });
db.exec("PRAGMA busy_timeout = 5000;");
if (init.dbPath !== ":memory:") {
  db.exec("PRAGMA cache_size = -65536;");
  db.exec("PRAGMA mmap_size = 2147483648;");
}
const records = new LeanRecordCache(init.spoolDir);
let searchIndex: SearchIndex | undefined;

let loaded: { state: ReadState; repo: RepoContent } | undefined;
let wanted: ReadState | undefined;
let loading: Promise<void> | undefined;

/** Load the newest requested state. Jobs keep using the previous one until the new one is complete. */
function load(): Promise<void> {
  return (loading ??= (async () => {
    try {
      while (wanted) {
        const state = wanted;
        wanted = undefined;
        const repo = loaded?.state.repoRoot === state.repoRoot ? loaded.repo : await loadRepoAsync(state.repoRoot, undefined, undefined, records);
        loaded = { state, repo };
      }
    } finally {
      loading = undefined;
    }
  })());
}

function run(job: ReadJob, { state, repo }: NonNullable<typeof loaded>, throughput: Set<number>, onStart: () => void): SnapshotBody | string {
  const now = new Date(job.nowMs);
  // Only what a read touches. Anything else (github, secrets, the auto-review runtime) is absent and fails loudly.
  const ctx = {
    ...state, repo, db, clock: { now: () => now }, now: () => now, startedAt: now, random: Math.random,
    deferThroughputAudit: (id: number) => { throughput.add(id); },
  } as unknown as Ctx;
  // Every table is read from the same committed state.
  db.exec("BEGIN");
  try {
    if (job.type === "snapshot") {
      const snapshot = buildSnapshot(ctx);
      const raw = new TextEncoder().encode(JSON.stringify(snapshot));
      const gzip = gzipSync(raw, { level: 4 });
      return { gzip: new Uint8Array(gzip), generatedAt: snapshot.generated_at };
    }
    searchIndex ??= new SearchIndex(init.spoolDir);
    ctx.searchIndex = searchIndex;
    if (repo) searchIndex.sync(corpus(ctx).entries);
    onStart();
    return callTool(ctx, job.name, job.args, job.auth);
  } finally {
    db.exec("COMMIT");
  }
}

async function handle(id: number, job: ReadJob): Promise<void> {
  let reply: WorkerReply;
  const transfer: ArrayBuffer[] = [];
  let started: number | undefined;
  const ms = () => (started === undefined ? 0 : performance.now() - started);
  try {
    if (!loaded) await load();
    if (!loaded) throw new Error("no state");
    const throughput = new Set<number>();
    const value = run(job, loaded, throughput, () => { started = performance.now(); });
    if (typeof value !== "string") {
      if (value.raw) transfer.push(value.raw.buffer as ArrayBuffer);
      transfer.push(value.gzip.buffer as ArrayBuffer);
    }
    reply = { id, ok: true, value, ms: ms(), throughput: [...throughput] };
  } catch (error) {
    const kind = error instanceof InvalidParams ? "invalid-params" : error instanceof TooLarge ? "too-large" : "failed";
    // Only the two errors written for callers keep their message: any other one can carry row data.
    reply = { id, ok: false, kind, message: kind !== "failed" ? (error as Error).message : error instanceof Error ? error.name : "failure", ms: ms() };
  }
  port!.postMessage(reply, transfer);
}

port.on("message", (m: WorkerRequest) => {
  if (m.type === "state") {
    wanted = m.state;
    // A failed load keeps the previous content; with none, the next job reports the failure.
    load().catch(() => undefined);
  } else void handle(m.id, m.job);
});
