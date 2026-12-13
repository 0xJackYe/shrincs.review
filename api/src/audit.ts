// Hash-chained append-only audit log (REQ-611, REQ-612, REQ-614).
import type { SnapshotAuditEntry } from "@shrincs/checker";
import { all, get, run, type Db } from "./db.ts";
import { canonical, sha256 } from "./util.ts";

export const GENESIS = "0".repeat(64);

/** An audit entry as stored and exported. `data` carries the replay payload for REQ-614 rebuilds. */
export interface AuditEntry extends SnapshotAuditEntry {
  data: Record<string, unknown> | null;
}

export interface AuditInput {
  at: string;
  actor: string;
  op: string;
  object: string;
  prior_state?: string | null;
  new_state?: string | null;
  reason?: string | null;
  request_id: string;
  data?: Record<string, unknown> | null;
}

/** Keys that must never be written to the public log (REQ-612). */
const FORBIDDEN_KEYS = /^(?:access_token|refresh_token|token|device_code|poll_token|email|address|ip|addr|github_token|csrf_token|cookie|set_cookie|authorization|session_id|password|passphrase|secret|api_key|private_key|hmac_key)$/i;

function scrub(v: unknown, depth = 0): unknown {
  if (depth > 32) return "[truncated]";
  if (v === null || typeof v !== "object") return v;
  if (Array.isArray(v)) return v.map((x) => scrub(x, depth + 1));
  const out: Record<string, unknown> = {};
  for (const [k, val] of Object.entries(v as Record<string, unknown>)) {
    if (FORBIDDEN_KEYS.test(k)) continue;
    out[k] = scrub(val, depth + 1);
  }
  return out;
}

export function entryHash(e: Omit<AuditEntry, "hash">): string {
  return sha256(
    canonical({
      seq: e.seq, at: e.at, actor: e.actor, op: e.op, object: e.object, prior_state: e.prior_state,
      new_state: e.new_state, reason: e.reason, request_id: e.request_id, data: e.data, prev_hash: e.prev_hash,
    }),
  );
}

interface Row {
  seq: number; at: string; actor: string; op: string; object: string; prior_state: string | null; new_state: string | null;
  reason: string | null; request_id: string; data: string | null; prev_hash: string; hash: string;
}

const fromRow = (r: Row): AuditEntry => ({ ...r, data: r.data ? (JSON.parse(r.data) as Record<string, unknown>) : null });

/** Databases being rebuilt from an audit export: state replays must not write new entries. */
export const suppressed = new WeakSet<Db>();

/** Append one entry. Call inside the mutation's transaction so state and log commit together. */
export function appendAudit(db: Db, input: AuditInput): AuditEntry {
  if (suppressed.has(db)) return { ...input, seq: 0, prior_state: null, new_state: null, reason: null, data: null, prev_hash: GENESIS, hash: GENESIS };
  const last = get<{ seq: number; hash: string }>(db, "SELECT seq, hash FROM audit ORDER BY seq DESC LIMIT 1");
  const data = input.data ? (scrub(input.data) as Record<string, unknown>) : null;
  const base = {
    seq: (last?.seq ?? 0) + 1,
    at: input.at,
    actor: input.actor,
    op: input.op,
    object: input.object,
    prior_state: input.prior_state ?? null,
    new_state: input.new_state ?? null,
    reason: input.reason ?? null,
    request_id: input.request_id,
    data,
    prev_hash: last?.hash ?? GENESIS,
  };
  const entry: AuditEntry = { ...base, hash: entryHash(base) };
  run(
    db,
    "INSERT INTO audit (seq, at, actor, op, object, prior_state, new_state, reason, request_id, data, prev_hash, hash) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
    entry.seq, entry.at, entry.actor, entry.op, entry.object, entry.prior_state, entry.new_state, entry.reason,
    entry.request_id, data ? JSON.stringify(data) : null, entry.prev_hash, entry.hash,
  );
  return entry;
}

export interface AuditQuery {
  after?: number;
  limit?: number;
  object?: string;
  op?: string;
}

export function listAudit(db: Db, q: AuditQuery = {}): AuditEntry[] {
  const where: string[] = ["seq > ?"];
  const params: (string | number)[] = [q.after ?? 0];
  if (q.object) {
    where.push("object = ?");
    params.push(q.object);
  }
  if (q.op) {
    where.push("op = ?");
    params.push(q.op);
  }
  const limit = Math.max(1, Math.min(q.limit ?? 100, 1000));
  return all<Row>(db, `SELECT * FROM audit WHERE ${where.join(" AND ")} ORDER BY seq LIMIT ${limit}`, ...params).map(fromRow);
}

export function allAudit(db: Db): AuditEntry[] {
  return all<Row>(db, "SELECT * FROM audit ORDER BY seq").map(fromRow);
}

export function auditTail(db: Db, n: number): AuditEntry[] {
  return all<Row>(db, "SELECT * FROM audit ORDER BY seq DESC LIMIT ?", n).map(fromRow).reverse();
}

/** Verify sequence continuity and the hash chain. Returns the first bad seq, or null when intact. */
export function verifyChain(entries: AuditEntry[]): { ok: boolean; bad_seq: number | null; head: string } {
  let prev = GENESIS;
  let expectSeq = entries[0]?.seq ?? 1;
  for (const e of entries) {
    const { hash, ...rest } = e;
    if (e.seq !== expectSeq || e.prev_hash !== prev || entryHash(rest) !== hash) return { ok: false, bad_seq: e.seq, head: prev };
    prev = hash;
    expectSeq++;
  }
  return { ok: true, bad_seq: null, head: prev };
}

export function verifyDbChain(db: Db): { ok: boolean; bad_seq: number | null; head: string } {
  return verifyChain(allAudit(db));
}
