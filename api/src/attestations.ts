// Closed-loop offline execution attestations (result-collector -> POST /internal/events -> SQLite -> auto-review -> site).
import { Effect } from "effect";
import { SqlClient } from "effect/sql";
import type { SnapshotExecutionAttestation } from "@shrincs/checker";
import { appendAudit } from "./audit.ts";
import { designationRow, proverVerified, resettle } from "./autoreview.ts";
import type { Ctx } from "./context.ts";
import { tx } from "./db.ts";
import { runSqlSync } from "./sqlite-client.ts";
import { runSqlRead } from "./sqlite-reads.ts";
import { ApiError, iso } from "./util.ts";

export const ATTESTATION_STATUSES = ["passed", "failed", "skipped", "timeout", "error"] as const;
export type AttestationStatus = (typeof ATTESTATION_STATUSES)[number];
export const ATTESTATION_JOB_TYPES = ["harness-untrusted", "crosstest", "lean-build", "rocq-build"] as const;
export const LOG_EXCERPT_MAX_BYTES = 4096;

export interface ExecutionAttestationRow {
  object: string;
  content_hash: string;
  job_type: string;
  status: AttestationStatus;
  exit_code: number;
  duration_s: number;
  toolchain_digest: string | null;
  log_excerpt: string;
  check_url: string | null;
  at: string;
  delivery_key: string;
}

const OBJECT_ID_RE = /^[A-Z]+-[A-Za-z0-9-]{1,56}$/;
const HASH_RE = /^[0-9a-f]{40,64}$/;
const DIGEST_RE = /^[A-Za-z0-9:_./-]{1,128}$/;

function truncateUtf8Bytes(text: string, maxBytes: number): string {
  const buf = Buffer.from(text, "utf8");
  if (buf.byteLength <= maxBytes) return text;
  let end = maxBytes;
  while (end > 0 && (buf[end]! & 0xc0) === 0x80) end--;
  return buf.subarray(0, end).toString("utf8");
}

function normalizeCheckUrl(raw: unknown): string | null {
  if (raw === undefined || raw === null || raw === "") return null;
  if (typeof raw !== "string") throw new ApiError("invalid-input", "check_url");
  const trimmed = raw.trim();
  if (!trimmed) return null;
  if (!/^https:\/\/[^\s<>"]{1,500}$/.test(trimmed)) throw new ApiError("invalid-input", "check_url");
  return trimmed;
}

/**
 * Ingest a signed `execution.attested` internal event from `result-collector`.
 * Idempotent by `delivery_key` and `(object, content_hash, job_type)`.
 * In `runnerFleetMode === "live"`, passing `lean-build`/`rocq-build` attestations matching the designated hash
 * auto-call `proverVerified`, and passing `crosstest` attestations trigger re-settlement for `TVS-*`/`ADP-*`.
 */
export function recordExecutionAttestation(
  ctx: Ctx,
  ev: Record<string, unknown>,
  requestId: string,
): Record<string, unknown> {
  const object = typeof ev.object === "string" ? ev.object.trim() : "";
  if (!OBJECT_ID_RE.test(object)) throw new ApiError("invalid-input", "object");
  const contentHash = typeof ev.content_hash === "string" ? ev.content_hash.trim() : "";
  if (!HASH_RE.test(contentHash)) throw new ApiError("invalid-input", "content_hash");
  const jobType = typeof ev.job_type === "string" ? ev.job_type.trim() : "";
  if (!(ATTESTATION_JOB_TYPES as readonly string[]).includes(jobType)) throw new ApiError("invalid-input", "job_type");
  const status = typeof ev.status === "string" ? ev.status.trim() : "";
  if (!(ATTESTATION_STATUSES as readonly string[]).includes(status)) throw new ApiError("invalid-input", "status");
  const exitCode = typeof ev.exit_code === "number" && Number.isInteger(ev.exit_code) && ev.exit_code >= -1 && ev.exit_code <= 255
    ? ev.exit_code
    : null;
  if (exitCode === null) throw new ApiError("invalid-input", "exit_code");
  const durationS = typeof ev.duration_s === "number" && Number.isFinite(ev.duration_s) && ev.duration_s >= 0 && ev.duration_s <= 86400
    ? Math.round(ev.duration_s)
    : null;
  if (durationS === null) throw new ApiError("invalid-input", "duration_s");
  let toolchainDigest: string | null = null;
  if (ev.toolchain_digest !== undefined && ev.toolchain_digest !== null && ev.toolchain_digest !== "") {
    if (typeof ev.toolchain_digest !== "string" || !DIGEST_RE.test(ev.toolchain_digest)) {
      throw new ApiError("invalid-input", "toolchain_digest");
    }
    toolchainDigest = ev.toolchain_digest;
  }
  const logExcerpt = typeof ev.log_excerpt === "string" ? truncateUtf8Bytes(ev.log_excerpt, LOG_EXCERPT_MAX_BYTES) : "";
  const checkUrl = normalizeCheckUrl(ev.check_url);
  const at = typeof ev.at === "string" && ev.at.trim() ? ev.at.trim() : iso(ctx.now());
  const deliveryKey = typeof ev.delivery_key === "string" && ev.delivery_key.trim()
    ? ev.delivery_key.trim().slice(0, 200)
    : requestId;

  const inserted = tx(ctx.db, () => {
    const existing = runSqlRead(
      ctx.db,
      Effect.gen(function* () {
        const sql = yield* SqlClient.SqlClient;
        const rows = yield* sql<{ delivery_key: string }>`SELECT delivery_key FROM execution_attestations WHERE delivery_key = ${deliveryKey}`;
        return rows[0];
      }),
    );
    if (existing) return false;
    runSqlSync(
      ctx.db,
      Effect.gen(function* () {
        const sql = yield* SqlClient.SqlClient;
        yield* sql`INSERT INTO execution_attestations (object, content_hash, job_type, status, exit_code, duration_s, toolchain_digest, log_excerpt, check_url, at, delivery_key)
          VALUES (${object}, ${contentHash}, ${jobType}, ${status}, ${exitCode}, ${durationS}, ${toolchainDigest}, ${logExcerpt}, ${checkUrl}, ${at}, ${deliveryKey})
          ON CONFLICT(object, content_hash, job_type) DO UPDATE SET
            status = excluded.status,
            exit_code = excluded.exit_code,
            duration_s = excluded.duration_s,
            toolchain_digest = excluded.toolchain_digest,
            log_excerpt = excluded.log_excerpt,
            check_url = excluded.check_url,
            at = excluded.at,
            delivery_key = excluded.delivery_key`;
      }),
    );
    appendAudit(ctx.db, {
      at,
      actor: "system:witness-runner",
      op: "execution.attested",
      object,
      new_state: status,
      request_id: requestId,
      data: {
        delivery_key: deliveryKey,
        content_hash: contentHash,
        job_type: jobType,
        status,
        exit_code: exitCode,
        duration_s: durationS,
        toolchain_digest: toolchainDigest,
        log_excerpt: logExcerpt,
        check_url: checkUrl,
        at,
      },
    });
    return true;
  });

  if (!inserted) {
    return { recorded: true, duplicate: true, object, job_type: jobType, status };
  }

  let autoProverVerified = false;
  let resettled = false;
  if (ctx.config.runnerFleetMode === "live" && status === "passed") {
    if (jobType === "lean-build" || jobType === "rocq-build") {
      const d = designationRow(ctx, object);
      const hashMatches = d !== undefined && (d.finding_hash === contentHash || d.content_hash === contentHash);
      if (d && d.proof_related === 1 && !d.prover_verified_by && hashMatches) {
        const evidence = checkUrl || `offline runner ${jobType} (${deliveryKey})`;
        proverVerified(ctx, object, "system:witness-runner", evidence, deliveryKey);
        autoProverVerified = true;
      }
    } else if (jobType === "crosstest") {
      const d = designationRow(ctx, object);
      if (d && d.content_hash === contentHash) {
        resettle(ctx, requestId);
        resettled = true;
      }
    }
  }

  return {
    recorded: true,
    duplicate: false,
    object,
    job_type: jobType,
    status,
    mode: ctx.config.runnerFleetMode,
    ...(autoProverVerified ? { prover_verified: true } : {}),
    ...(resettled ? { resettled: true } : {}),
  };
}

/** Deterministic audit replay for `execution.attested` rows (snapshot.ts rebuildFromAudit). */
export function replayExecutionAttestation(
  ctx: Ctx,
  e: { op: string; object: string; data: unknown; at: string; request_id?: string },
): boolean {
  if (e.op !== "execution.attested") return false;
  const d = (e.data ?? {}) as Record<string, unknown>;
  const contentHash = String(d.content_hash ?? "");
  const jobType = String(d.job_type ?? "");
  const status = String(d.status ?? "error");
  const exitCode = Number(d.exit_code ?? -1);
  const durationS = Number(d.duration_s ?? 0);
  const toolchainDigest = typeof d.toolchain_digest === "string" ? d.toolchain_digest : null;
  const logExcerpt = typeof d.log_excerpt === "string" ? d.log_excerpt : "";
  const checkUrl = typeof d.check_url === "string" ? d.check_url : null;
  const at = typeof d.at === "string" ? d.at : e.at;
  const deliveryKey = typeof d.delivery_key === "string" && d.delivery_key ? d.delivery_key : (e.request_id ?? `${e.object}:${jobType}:${at}`);
  runSqlSync(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      yield* sql`INSERT INTO execution_attestations (object, content_hash, job_type, status, exit_code, duration_s, toolchain_digest, log_excerpt, check_url, at, delivery_key)
        VALUES (${e.object}, ${contentHash}, ${jobType}, ${status}, ${exitCode}, ${durationS}, ${toolchainDigest}, ${logExcerpt}, ${checkUrl}, ${at}, ${deliveryKey})
        ON CONFLICT(object, content_hash, job_type) DO UPDATE SET
          status = excluded.status,
          exit_code = excluded.exit_code,
          duration_s = excluded.duration_s,
          toolchain_digest = excluded.toolchain_digest,
          log_excerpt = excluded.log_excerpt,
          check_url = excluded.check_url,
          at = excluded.at,
          delivery_key = excluded.delivery_key`;
    }),
  );
  return true;
}

/** Return attestations for `object`, optionally filtered to one or more matching content hashes. */
export function attestationsForObject(
  ctx: Ctx,
  object: string,
  contentHashes?: readonly string[],
): ExecutionAttestationRow[] {
  const rows = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      return yield* sql<ExecutionAttestationRow>`SELECT * FROM execution_attestations WHERE object = ${object} ORDER BY at DESC, job_type ASC`;
    }),
  );
  if (!contentHashes || contentHashes.length === 0) return [...rows];
  const allowed = new Set(contentHashes.filter(Boolean));
  return rows.filter((r) => allowed.has(r.content_hash));
}

/** True iff runner fleet mode is `"live"` and a passing attestation exists for `(object, jobType, contentHash)`. */
export function hasLivePassingAttestation(
  ctx: Ctx,
  object: string,
  jobType: string,
  contentHash: string | null | undefined,
): boolean {
  if (ctx.config.runnerFleetMode !== "live" || !contentHash) return false;
  return runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      const rows = yield* sql<{ x: number }>`SELECT 1 AS x FROM execution_attestations
        WHERE object = ${object} AND job_type = ${jobType} AND content_hash = ${contentHash} AND status = 'passed'
        LIMIT 1`;
      return rows.length > 0;
    }),
  );
}

/** All execution attestations for `ApiSnapshot`. */
export function allExecutionAttestations(ctx: Ctx): SnapshotExecutionAttestation[] {
  const rows = runSqlRead(
    ctx.db,
    Effect.gen(function* () {
      const sql = yield* SqlClient.SqlClient;
      return yield* sql<ExecutionAttestationRow>`SELECT * FROM execution_attestations ORDER BY object ASC, at DESC, job_type ASC`;
    }),
  );
  return rows.map((r) => ({
    object: r.object,
    content_hash: r.content_hash,
    job_type: r.job_type,
    status: r.status,
    exit_code: r.exit_code,
    duration_s: r.duration_s,
    toolchain_digest: r.toolchain_digest,
    log_excerpt: r.log_excerpt,
    check_url: r.check_url,
    at: r.at,
    delivery_key: r.delivery_key,
  }));
}
