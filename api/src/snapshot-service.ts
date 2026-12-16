// Cache in front of the snapshot worker: one build at a time, and no request waits for a rebuild while a recent enough
// body exists.
import type { SnapshotBody } from "./read-worker-protocol.ts";

/** A body is refreshed once it is this old (60 s limits rebuild churn while staying well under the 5-minute site-build freshness window). */
export const SNAPSHOT_TTL_MS = 60_000;
/** A body older than this is not served while a build can still replace it. The site build accepts up to 5 minutes. */
export const SNAPSHOT_MAX_STALE_MS = 180_000;
const RETRY_MS = 5_000;

export interface BuiltSnapshot extends SnapshotBody {
  readonly builtAtMs: number;
}

export class SnapshotService {
  private good: BuiltSnapshot | null = null;
  private building: Promise<BuiltSnapshot> | null = null;
  private retryAt = -Infinity;
  private readonly build: (nowMs: number) => Promise<SnapshotBody>;
  private readonly nowMs: () => number;

  constructor(build: (nowMs: number) => Promise<SnapshotBody>, nowMs: () => number) {
    this.build = build;
    this.nowMs = nowMs;
  }

  /** The current body. Rejects only when there is none to serve and building one failed. */
  async get(): Promise<BuiltSnapshot> {
    const now = this.nowMs();
    const good = this.good;
    if (!good) return this.refresh();
    const age = now - good.builtAtMs;
    if (age < SNAPSHOT_TTL_MS || (now < this.retryAt && !this.building)) return good;
    const next = this.refresh();
    if (age < SNAPSHOT_MAX_STALE_MS) {
      next.catch(() => undefined);
      return good;
    }
    return next.catch(() => good);
  }

  refresh(): Promise<BuiltSnapshot> {
    if (this.building) return this.building;
    const builtAtMs = this.nowMs();
    const run = this.build(builtAtMs).then((body) => (this.good = { ...body, builtAtMs }), (error: unknown) => {
      this.retryAt = this.nowMs() + RETRY_MS;
      throw error;
    }).finally(() => { this.building = null; });
    return (this.building = run);
  }
}

/** Whether an Accept-Encoding header allows gzip. */
export function acceptsGzip(header: string | undefined): boolean {
  let any = false;
  for (const part of (header ?? "").split(",")) {
    const [coding, ...params] = part.split(";").map((x) => x.trim().toLowerCase());
    const q = params.map((p) => /^q=([\d.]+)$/.exec(p)?.[1]).find((v) => v !== undefined);
    const ok = q === undefined || Number(q) > 0;
    if (coding === "gzip") return ok;
    if (coding === "*") any = ok;
  }
  return any;
}
