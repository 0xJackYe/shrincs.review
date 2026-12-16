// Entries of the audit log with the hashes that the server checks (`canonical` and `append_audit` in rust-api/src).
import { createHash } from "node:crypto";
import type { DatabaseSync } from "node:sqlite";

function canonical(v: unknown): string {
  if (v === null || typeof v !== "object") return JSON.stringify(v ?? null);
  if (Array.isArray(v)) return `[${v.map(canonical).join(",")}]`;
  const o = v as Record<string, unknown>;
  return `{${Object.keys(o).filter((k) => o[k] !== undefined).sort().map((k) => `${JSON.stringify(k)}:${canonical(o[k])}`).join(",")}}`;
}

export class Audit {
  private last: { seq: number; hash: string };
  private readonly insert;
  constructor(db: DatabaseSync) {
    this.last = db.prepare("SELECT seq, hash FROM audit ORDER BY seq DESC LIMIT 1").get() as { seq: number; hash: string };
    this.insert = db.prepare("INSERT INTO audit (seq, at, actor, op, object, prior_state, new_state, reason, request_id, data, prev_hash, hash) VALUES (?, ?, ?, ?, ?, NULL, ?, NULL, ?, ?, ?, ?)");
  }
  add(e: { at: string; actor: string; op: string; object: string; new_state: string; data: object }): void {
    const seq = this.last.seq + 1, request_id = `req_${seq}`, prev_hash = this.last.hash;
    const hash = createHash("sha256").update(canonical({ seq, ...e, prior_state: null, reason: null, request_id, prev_hash })).digest("hex");
    this.insert.run(seq, e.at, e.actor, e.op, e.object, e.new_state, request_id, JSON.stringify(e.data), prev_hash, hash);
    this.last = { seq, hash };
  }
}
