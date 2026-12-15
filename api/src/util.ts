import { createHash, createHmac, randomBytes, timingSafeEqual } from "node:crypto";

/** Error categories exactly as 01 §6.3. */
export type ErrorCategory =
  | "unauthenticated" | "not-eligible" | "no-work" | "slot-taken" | "task-not-open" | "limit-reached"
  | "attention-required" | "paused" | "invalid-input" | "idempotency-conflict" | "rate-limited" | "unavailable";

/** HTTP status per category (ADR 4001). */
export const HTTP_STATUS: Record<ErrorCategory, number> = {
  unauthenticated: 401,
  "not-eligible": 403,
  "no-work": 404,
  "slot-taken": 409,
  "task-not-open": 409,
  "limit-reached": 403,
  "attention-required": 409,
  paused: 503,
  "invalid-input": 400,
  "idempotency-conflict": 409,
  "rate-limited": 429,
  unavailable: 503,
};

export class ApiError extends Error {
  public alternatives?: ReadonlyArray<Record<string, unknown>>;
  constructor(
    public readonly category: ErrorCategory,
    public readonly reason?: string,
    public readonly retryAfter?: number,
    public readonly httpStatus: number = HTTP_STATUS[category],
  ) {
    super(reason ? `${category}: ${reason}` : category);
  }
  withAlternatives(alts: ReadonlyArray<Record<string, unknown>>): this {
    if (alts.length > 0) this.alternatives = alts;
    return this;
  }
  toJSON(): {
    error: ErrorCategory;
    reason?: string;
    retry_after?: number;
    alternatives?: ReadonlyArray<Record<string, unknown>>;
  } {
    const out: {
      error: ErrorCategory;
      reason?: string;
      retry_after?: number;
      alternatives?: ReadonlyArray<Record<string, unknown>>;
    } = { error: this.category };
    if (this.reason !== undefined) out.reason = this.reason;
    if (this.retryAfter !== undefined) out.retry_after = this.retryAfter;
    if (this.alternatives !== undefined && this.alternatives.length > 0) out.alternatives = this.alternatives;
    return out;
  }
}

export const notFound = (what: string): ApiError => new ApiError("invalid-input", `not-found: ${what}`, undefined, 404);

export interface Clock {
  now(): Date;
}
export const systemClock: Clock = { now: () => new Date() };

export function sha256(s: string | Buffer): string {
  return createHash("sha256").update(s).digest("hex");
}
export function hmacHex(key: string | Buffer, s: string | Buffer): string {
  return createHmac("sha256", key).update(s).digest("hex");
}
export function randomToken(bytes = 32): string {
  return randomBytes(bytes).toString("base64url");
}
export function safeEqual(a: string, b: string): boolean {
  const ab = Buffer.from(a);
  const bb = Buffer.from(b);
  if (ab.length !== bb.length) {
    timingSafeEqual(ab, ab);
    return false;
  }
  return timingSafeEqual(ab, bb);
}

export const iso = (d: Date): string => d.toISOString();
export const addMs = (d: Date | string, ms: number): Date => new Date(new Date(d).getTime() + ms);
export const MIN = 60_000;
export const HOUR = 60 * MIN;
export const DAY = 24 * HOUR;
export const utcDay = (d: Date | string): string => new Date(d).toISOString().slice(0, 10);

export function formatId(prefix: string, n: number): string {
  return `${prefix}-${String(n).padStart(6, "0")}`;
}
export function parseIdNumber(id: string): number | null {
  const m = /^[A-Z]+-(\d{6,})$/.exec(id);
  return m ? Number(m[1]) : null;
}

/** Stable JSON (sorted keys) for hashing. */
export function canonical(v: unknown): string {
  if (v === null || typeof v !== "object") return JSON.stringify(v ?? null);
  if (Array.isArray(v)) return `[${v.map(canonical).join(",")}]`;
  const o = v as Record<string, unknown>;
  return `{${Object.keys(o).filter((k) => o[k] !== undefined).sort().map((k) => `${JSON.stringify(k)}:${canonical(o[k])}`).join(",")}}`;
}

export function parseJson<T>(s: string | null | undefined, fallback: T): T {
  if (s === null || s === undefined || s === "") return fallback;
  try {
    return JSON.parse(s) as T;
  } catch {
    return fallback;
  }
}

export const TIER_RANK: Record<string, number> = { T0: 0, T1: 1, T2: 2, T3: 3, T4: 4, T5: 5 };
export const SEV_RANK: Record<string, number> = { informational: 0, low: 1, medium: 2, high: 3, critical: 4 };

export function isStringArray(v: unknown): v is string[] {
  return Array.isArray(v) && v.every((x) => typeof x === "string");
}

/**
 * One request field that has more than one accepted name (the API's own name and the name protocol.txt gives).
 * Returns the value sent, or undefined when none of the names is present (null counts as absent). When several
 * names are sent with different values the request is refused instead of one being picked silently.
 */
export function aliased(body: Record<string, unknown>, names: readonly string[]): unknown {
  const sent = names.filter((n) => body[n] !== undefined && body[n] !== null);
  const first = sent[0];
  if (first === undefined) return undefined;
  const value = body[first];
  const other = sent.find((n) => canonical(body[n]) !== canonical(value));
  if (other) throw new ApiError("invalid-input", `${first} and ${other} are the same field and were sent with different values; send one`);
  return value;
}

/** Release reason of a lease the holder gave up because their model refused the work (ADR 0043). */
export const GUARDRAIL_REASON = "guardrail";
