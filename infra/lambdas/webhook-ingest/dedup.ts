// S3-backed DedupStore for webhook-ingest (ADR 5026). Keys, all under `dedup/<sha256(body)>/`:
//   done            — written last, after every route completed (create-only, If-None-Match: *)
//   route/<route>   — one per completed route (create-only, If-None-Match: *)
//   lock            — `{at, owner}` processing lock; created with `If-None-Match: *`, taken over atomically on
//                     TTL expiry with ETag CAS (`If-Match`), and released conditionally only by its owner.
// Raw payloads live separately under `audit/` and are write-once (never deleted by webhook-ingest).
// IAM: s3:GetObject, s3:PutObject, s3:DeleteObject on dedup/*, and s3:ListBucket (prefix dedup/) so a missing key reads
// as 404 rather than 403.
import { randomUUID } from "node:crypto";
import type { ObjectStore, VersionedObjectStore } from "../lib/ports.ts";
import type { DedupStore, Route } from "./core.ts";

export const DEDUP_PREFIX = "dedup/";

function isVersioned(store: ObjectStore): store is VersionedObjectStore {
  return typeof (store as Partial<VersionedObjectStore>).getVersioned === "function"
    && typeof (store as Partial<VersionedObjectStore>).putIfMatch === "function";
}

function parseLock(raw: Buffer | undefined): { at: number; owner?: string } {
  try {
    const j = JSON.parse(raw?.toString("utf8") ?? "{}") as { at?: unknown; owner?: unknown };
    return {
      at: Number(j.at) || 0,
      owner: typeof j.owner === "string" && j.owner.length > 0 ? j.owner : undefined,
    };
  } catch {
    return { at: 0 };
  }
}

export class S3Dedup implements DedupStore {
  /** Body hash → owner token held by this S3Dedup instance, so release() never clobbers another worker's lock. */
  private readonly owners = new Map<string, string>();

  constructor(
    private readonly store: ObjectStore,
    private readonly bucket: string,
    /** Must exceed the function timeout. */
    private readonly lockTtlMs = 120_000,
    private readonly now: () => number = Date.now,
  ) {}

  private key(h: string, rest: string): string {
    if (!/^[0-9a-f]{64}$/.test(h)) throw new Error("dedup: bad body hash");
    return `${DEDUP_PREFIX}${h}/${rest}`;
  }

  async isDone(h: string): Promise<boolean> {
    return (await this.store.get(this.bucket, this.key(h, "done"))) !== undefined;
  }

  async acquire(h: string): Promise<boolean> {
    const k = this.key(h, "lock");
    const owner = randomUUID();
    const body = JSON.stringify({ at: this.now(), owner });
    // Fast path: atomic conditional create (`If-None-Match: *`). 412 / 409 resolves false.
    if (await this.store.putIfAbsent(this.bucket, k, body, { contentType: "application/json" })) {
      this.owners.set(h, owner);
      return true;
    }
    if (!isVersioned(this.store)) return false;
    const cur = await this.store.getVersioned(this.bucket, k);
    if (!cur) {
      // Lock vanished between putIfAbsent and getVersioned: retry conditional create without ever deleting.
      if (await this.store.putIfAbsent(this.bucket, k, body, { contentType: "application/json" })) {
        this.owners.set(h, owner);
        return true;
      }
      return false;
    }
    const { at } = parseLock(cur.body);
    if (this.now() - at < this.lockTtlMs) return false;
    // Abandoned lock: atomic ETag CAS takeover (`If-Match`). Concurrent takers lose with 412/409 and never clobber.
    if (await this.store.putIfMatch(this.bucket, k, body, cur.etag, { contentType: "application/json" })) {
      this.owners.set(h, owner);
      return true;
    }
    return false;
  }

  async release(h: string): Promise<void> {
    const owner = this.owners.get(h);
    this.owners.delete(h);
    if (!owner) return;
    const k = this.key(h, "lock");
    if (isVersioned(this.store)) {
      const cur = await this.store.getVersioned(this.bucket, k);
      if (!cur) return;
      if (parseLock(cur.body).owner !== owner) return;
      if (this.store.deleteIfMatch) {
        await this.store.deleteIfMatch(this.bucket, k, cur.etag);
        return;
      }
    }
    await this.store.delete(this.bucket, k);
  }

  async routeDone(h: string, route: Route): Promise<boolean> {
    return (await this.store.get(this.bucket, this.key(h, `route/${route}`))) !== undefined;
  }

  async markRoute(h: string, route: Route): Promise<void> {
    await this.store.putIfAbsent(this.bucket, this.key(h, `route/${route}`), JSON.stringify({ at: this.now() }), { contentType: "application/json" });
  }

  async finish(h: string): Promise<void> {
    await this.store.putIfAbsent(this.bucket, this.key(h, "done"), JSON.stringify({ at: this.now() }), { contentType: "application/json" });
  }
}
