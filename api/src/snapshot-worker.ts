// Worker entry for snapshot-offload.ts. Reads through its own read-only SQLite connection (WAL: never blocks the writer)
// inside one read transaction, so every table comes from the same committed state.
import { DatabaseSync } from "node:sqlite";
import { parentPort } from "node:worker_threads";
import type { Ctx } from "./context.ts";
import { encodeSnapshot, type SnapshotCtxState, type WorkerReply, type WorkerRequest } from "./snapshot-offload.ts";
import { buildSnapshot } from "./snapshot.ts";

const port = parentPort;
if (!port) throw new Error("snapshot-worker must run as a worker thread");

let db: DatabaseSync | null = null;
let state: SnapshotCtxState | null = null;

function build(nowMs: number): Omit<Extract<WorkerReply, { ok: true }>, "id" | "ok" | "gzip"> & { gzip: Uint8Array } {
  if (!db || !state) throw new Error("worker not initialised");
  const now = new Date(nowMs);
  // Only what a snapshot read touches. Anything else (github, secrets, auto-review) stays undefined and fails loudly.
  const ctx = {
    db, clock: { now: () => now }, now: () => now, startedAt: now, random: Math.random,
    config: state.config, policy: state.policy, governance: state.governance, repo: state.repo, repoRoot: state.repoRoot,
  } as unknown as Ctx;
  db.exec("BEGIN");
  try {
    return encodeSnapshot(buildSnapshot(ctx));
  } finally {
    db.exec("COMMIT");
  }
}

port.on("message", (m: WorkerRequest) => {
  if (m.type === "init") {
    db?.close();
    db = new DatabaseSync(m.dbPath, { readOnly: true });
    db.exec("PRAGMA busy_timeout = 5000;");
  } else if (m.type === "ctx") {
    state = m.state;
  } else {
    try {
      const out = build(m.nowMs);
      const buf = out.gzip.buffer.slice(out.gzip.byteOffset, out.gzip.byteOffset + out.gzip.byteLength) as ArrayBuffer;
      const reply: WorkerReply = { id: m.id, ok: true, gzip: buf, rawBytes: out.rawBytes, generatedAt: out.generatedAt };
      port.postMessage(reply, [buf]);
    } catch (error) {
      // Never forward a stack or a thrown value: it can carry row data.
      port.postMessage({ id: m.id, ok: false, error: error instanceof Error ? error.name : "failure" } satisfies WorkerReply);
    }
  }
});
