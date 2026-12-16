// Messages between the API's main thread and its read workers (read-worker.ts, read-workers.ts).
import type { ToolCallerAuth } from "./mcp/tools.ts";
import type { Ctx } from "./context.ts";

/** What a read needs from the main thread. The worker loads the content itself from `repoRoot`: copying it would read every record body. */
export interface ReadState {
  config: Ctx["config"];
  policy: Ctx["policy"];
  governance: Ctx["governance"];
  repoRoot: string;
  /** Automatic review is on, so a finding is final only after it (`requireFinalAutoReview`). */
  autoReviewGate: boolean;
}

export interface WorkerInit {
  dbPath: string;
  /** Directory on a real disk for record bodies and the search index. */
  spoolDir: string;
}

export type ReadJob =
  | { type: "snapshot"; nowMs: number }
  | { type: "tool"; nowMs: number; name: string; args: unknown; auth?: ToolCallerAuth };

export type WorkerRequest = { type: "state"; state: ReadState } | { type: "job"; id: number; job: ReadJob };

export interface SnapshotBody {
  /** Optional uncompressed UTF-8 JSON (omitted by the worker to avoid pinning 170+ MB raw buffers in RAM). */
  readonly raw?: Uint8Array;
  readonly gzip: Uint8Array;
  readonly generatedAt: string;
}

/** `ms` is the time the job itself ran: not the wait for its turn, nor loading content or bringing the corpus and index up to date. `throughput` lists people whose throughput change still needs its one-time audit entry, which only the main thread can write. */
export type WorkerReply =
  | { id: number; ok: true; value: SnapshotBody | string; ms: number; throughput: number[] }
  | { id: number; ok: false; kind: "invalid-params" | "too-large" | "failed"; message: string; ms: number };
