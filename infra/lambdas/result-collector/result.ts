// Result object format and parsing (03 §2.3 B Outputs/Logs; 01 REQ-577; T-12, T-13; ADR 5032).
// `results/<instance-id>/result.tar.zst` = zstd-compressed ustar archive with exactly:
//   manifest.json  (schema below; ≤ 64 KiB)
//   log.txt        (optional; raw job log, untrusted bytes)
//   host.txt       (optional; quarantine test jobs only: the host agent's host report / host isolation output, read
//                   by infra/tests/phase4/read-result.ts; the collector never puts it in check-run text)
// Decompression uses node:zlib zstd (Node ≥ 22.15) with a hard output cap; the tar reader is ours (no links,
// no directories outside the root, no other members), so nothing from the job is ever written to disk.
import { zstdDecompressSync } from "node:zlib";

export const MANIFEST_SCHEMA = "shrincs-result-1";
export const RESULT_STATUSES = ["passed", "failed", "skipped", "error"] as const;
export type ResultStatus = (typeof RESULT_STATUSES)[number];

export interface ResultManifest {
  schema: typeof MANIFEST_SCHEMA;
  instance_id: string;
  job_type: string;
  status: ResultStatus;
  exit_code: number;
  duration_s: number;
  tests?: { passed: number; failed: number; skipped: number };
  object_id?: string;
  content_hash?: string;
  toolchain_digest?: string;
}

export class ResultError extends Error {
  constructor(public readonly code: "too-large" | "decompress" | "tar" | "members" | "manifest") {
    super(code);
    this.name = "ResultError";
  }
}

export function decompress(buf: Uint8Array, maxOutputBytes: number): Buffer {
  try {
    return zstdDecompressSync(buf, { maxOutputLength: maxOutputBytes });
  } catch (e) {
    if ((e as { code?: string }).code === "ERR_BUFFER_TOO_LARGE") throw new ResultError("too-large");
    throw new ResultError("decompress");
  }
}

function octal(b: Buffer, off: number, len: number): number {
  const s = b.subarray(off, off + len).toString("latin1").replace(/\0.*$/s, "").trim();
  if (!/^[0-7]*$/.test(s)) throw new ResultError("tar");
  return s === "" ? 0 : parseInt(s, 8);
}

function cstr(b: Buffer, off: number, len: number): string {
  const raw = b.subarray(off, off + len);
  const z = raw.indexOf(0);
  return raw.subarray(0, z === -1 ? len : z).toString("utf8");
}

const MEMBERS = new Set(["manifest.json", "log.txt", "host.txt"]);

/** Minimal ustar reader: regular files only, each known member at most once, checksums verified. */
export function readTar(buf: Buffer): Map<string, Buffer> {
  const out = new Map<string, Buffer>();
  let off = 0;
  while (off + 512 <= buf.length) {
    const h = buf.subarray(off, off + 512);
    if (h.every((x) => x === 0)) return out; // end-of-archive marker
    let sum = 0;
    for (let i = 0; i < 512; i++) sum += i >= 148 && i < 156 ? 32 : h[i]!;
    if (octal(h, 148, 8) !== sum) throw new ResultError("tar");
    const type = String.fromCharCode(h[156]!);
    const prefix = h.subarray(257, 263).toString("latin1").startsWith("ustar") ? cstr(h, 345, 155) : "";
    const name = (prefix ? `${prefix}/` : "") + cstr(h, 0, 100);
    const size = octal(h, 124, 12);
    off += 512;
    const norm = name.replace(/^\.\//, "");
    if (type === "5" && (norm === "" || norm === "./" || norm === ".")) continue; // a bare root directory entry
    if (type !== "0" && type !== "\0") throw new ResultError("members");
    if (!MEMBERS.has(norm) || out.has(norm)) throw new ResultError("members");
    if (off + size > buf.length) throw new ResultError("tar");
    out.set(norm, Buffer.from(buf.subarray(off, off + size)));
    off += Math.ceil(size / 512) * 512;
  }
  if (off !== buf.length) throw new ResultError("tar");
  return out;
}

const nonNegInt = (v: unknown, max: number) => typeof v === "number" && Number.isInteger(v) && v >= 0 && v <= max;
const OBJECT_ID_RE = /^[A-Z]+-[A-Za-z0-9-]{1,56}$/;
const HEX64_RE = /^[0-9a-f]{64}$/;
const DIGEST_RE = /^[A-Za-z0-9:_./-]{1,128}$/;

/** Strict manifest check: only known keys, bounded numbers. The instance and job type must match the job row. */
export function parseManifest(raw: Buffer | undefined, expect: { instance_id: string; job_type: string }): ResultManifest {
  if (!raw || raw.length > 64 * 1024) throw new ResultError("manifest");
  let m: Record<string, unknown>;
  try {
    m = JSON.parse(raw.toString("utf8")) as Record<string, unknown>;
  } catch {
    throw new ResultError("manifest");
  }
  if (!m || typeof m !== "object" || Array.isArray(m)) throw new ResultError("manifest");
  const allowed = new Set([
    "schema", "instance_id", "job_type", "status", "exit_code", "duration_s", "tests",
    "object_id", "content_hash", "toolchain_digest",
  ]);
  if (Object.keys(m).some((k) => !allowed.has(k))) throw new ResultError("manifest");
  if (m.schema !== MANIFEST_SCHEMA || m.instance_id !== expect.instance_id || m.job_type !== expect.job_type) throw new ResultError("manifest");
  if (!RESULT_STATUSES.includes(m.status as ResultStatus)) throw new ResultError("manifest");
  if (typeof m.exit_code !== "number" || !Number.isInteger(m.exit_code) || m.exit_code < -1 || m.exit_code > 255) throw new ResultError("manifest");
  if (typeof m.duration_s !== "number" || !Number.isFinite(m.duration_s) || m.duration_s < 0 || m.duration_s > 86400) throw new ResultError("manifest");
  let tests: ResultManifest["tests"];
  if (m.tests !== undefined) {
    const t = m.tests as Record<string, unknown>;
    if (!t || typeof t !== "object" || Object.keys(t).some((k) => !["passed", "failed", "skipped"].includes(k))) throw new ResultError("manifest");
    if (![t.passed, t.failed, t.skipped].every((x) => nonNegInt(x, 1_000_000))) throw new ResultError("manifest");
    tests = { passed: t.passed as number, failed: t.failed as number, skipped: t.skipped as number };
  }
  if (m.object_id !== undefined && (typeof m.object_id !== "string" || !OBJECT_ID_RE.test(m.object_id))) throw new ResultError("manifest");
  if (m.content_hash !== undefined && (typeof m.content_hash !== "string" || !HEX64_RE.test(m.content_hash))) throw new ResultError("manifest");
  if (m.toolchain_digest !== undefined && (typeof m.toolchain_digest !== "string" || !DIGEST_RE.test(m.toolchain_digest))) throw new ResultError("manifest");
  return {
    schema: MANIFEST_SCHEMA, instance_id: expect.instance_id, job_type: expect.job_type, status: m.status as ResultStatus,
    exit_code: m.exit_code, duration_s: Math.round(m.duration_s), ...(tests ? { tests } : {}),
    ...(typeof m.object_id === "string" ? { object_id: m.object_id } : {}),
    ...(typeof m.content_hash === "string" ? { content_hash: m.content_hash } : {}),
    ...(typeof m.toolchain_digest === "string" ? { toolchain_digest: m.toolchain_digest } : {}),
  };
}

// ---- writer (used by tests and documented for the host agent) --------------------------------------------------

function header(name: string, size: number): Buffer {
  const h = Buffer.alloc(512);
  h.write(name, 0, 100, "utf8");
  h.write("0000644\0", 100, "latin1");
  h.write("0000000\0", 108, "latin1");
  h.write("0000000\0", 116, "latin1");
  h.write(size.toString(8).padStart(11, "0") + "\0", 124, "latin1");
  h.write("00000000000\0", 136, "latin1");
  h.write("        ", 148, "latin1");
  h.write("0", 156, "latin1");
  h.write("ustar\0", 257, "latin1");
  h.write("00", 263, "latin1");
  let sum = 0;
  for (const x of h) sum += x;
  h.write(sum.toString(8).padStart(6, "0") + "\0 ", 148, "latin1");
  return h;
}

/** Build a ustar archive from members (name → bytes). */
export function writeTar(members: [string, Buffer][]): Buffer {
  const parts: Buffer[] = [];
  for (const [name, data] of members) {
    parts.push(header(name, data.length), data, Buffer.alloc((512 - (data.length % 512)) % 512));
  }
  parts.push(Buffer.alloc(1024));
  return Buffer.concat(parts);
}
