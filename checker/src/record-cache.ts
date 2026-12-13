// Work shared between loads of trees that hold mostly the same files (ADR 0016 merge trees, merge groups).
// The gate validates a whole tree of ~23,000 records for every pull request and merge group, and consecutive trees
// differ in a handful of files. Parsing the front matter of every file was ~70% of a validation and the per-record
// checks most of the rest (2026-12-13: 9.8 s load, 3.3 s validate on one core). A long-lived process (a warm
// Lambda, a local runner) keeps one RecordCache and passes it to `loadRepo` and `validateContent`.
//
// Everything the cache hands out is deeply frozen, so a caller that tried to change a shared record would throw
// instead of silently changing the next tree's result. Results are keyed by the file's exact text, never by time.
import type { Issue } from "./issues.ts";
import type { RecordFile } from "./model.ts";

interface FileEntry {
  text: string;
  rec?: RecordFile<unknown>;
  error?: Error;
  /** Load in which the entry was last used. */
  seen: number;
}

interface CheckEntry {
  kind: string;
  /** Inputs besides the record itself, compared by identity. */
  deps: readonly unknown[];
  issues: readonly Issue[];
}

/** Recursively freeze plain data (front matter, issues). Already frozen values are skipped. */
export function deepFreeze<T>(v: T): T {
  if (v === null || typeof v !== "object" || Object.isFrozen(v)) return v;
  Object.freeze(v);
  for (const k of Object.keys(v as object)) deepFreeze((v as Record<string, unknown>)[k]);
  return v;
}

export interface RecordCacheStats {
  hits: number;
  misses: number;
  checkHits: number;
  checkMisses: number;
  files: number;
}

export class RecordCache {
  private readonly files = new Map<string, FileEntry>();
  private checks = new WeakMap<object, CheckEntry[]>();
  private load = 0;
  readonly stats: RecordCacheStats = { hits: 0, misses: 0, checkHits: 0, checkMisses: 0, files: 0 };

  /**
   * @param keepLoads Entries not used in this many consecutive loads are dropped at the end of a load, so memory
   *   follows the trees in use (about one entry per file) rather than every version ever seen.
   */
  constructor(private readonly keepLoads = 3) {}

  /** Called by loadRepo before reading a tree. */
  beginLoad(): void {
    this.load++;
  }

  /** Called by loadRepo after reading a tree: forget files no recent tree had. */
  endLoad(): void {
    for (const [k, e] of this.files) if (this.load - e.seen >= this.keepLoads) this.files.delete(k);
    this.stats.files = this.files.size;
  }

  /**
   * The record for `path` with content `text`, parsed by `parse` only when this exact text was not parsed before.
   * A parse error is remembered and thrown again for the same text.
   */
  record<F>(path: string, text: string, parse: () => RecordFile<F>): RecordFile<F> {
    const e = this.files.get(path);
    if (e && e.text === text) {
      e.seen = this.load;
      this.stats.hits++;
      if (e.error) throw e.error;
      return e.rec as RecordFile<F>;
    }
    this.stats.misses++;
    const entry: FileEntry = { text, seen: this.load };
    this.files.set(path, entry);
    try {
      entry.rec = deepFreeze(parse()) as RecordFile<unknown>;
      return entry.rec as RecordFile<F>;
    } catch (err) {
      entry.error = err as Error;
      throw err;
    }
  }

  /**
   * Issues of a check that depends only on `rec` (a record this cache returned, compared by identity) and on
   * `deps` (compared by identity: the policy objects, the pin list). Computed once per combination.
   */
  checksOf(kind: string, rec: object, deps: readonly unknown[], run: () => Issue[]): readonly Issue[] {
    let list = this.checks.get(rec);
    const hit = list?.find((c) => c.kind === kind && c.deps.length === deps.length && c.deps.every((d, i) => d === deps[i]));
    if (hit) {
      this.stats.checkHits++;
      return hit.issues;
    }
    this.stats.checkMisses++;
    const issues = deepFreeze(run());
    if (!list) this.checks.set(rec, (list = []));
    // One entry per check kind: a new policy replaces the old result instead of growing the list.
    const i = list.findIndex((c) => c.kind === kind);
    const entry = { kind, deps: [...deps], issues };
    if (i >= 0) list[i] = entry;
    else list.push(entry);
    return issues;
  }

  /** The same array as last time when every element is the same object, so it can serve as a `checksOf` dependency. */
  private stable = new Map<string, unknown[]>();
  stableList<T>(name: string, items: T[]): T[] {
    const prev = this.stable.get(name) as T[] | undefined;
    if (prev && prev.length === items.length && prev.every((x, i) => x === items[i])) return prev;
    this.stable.set(name, items);
    return items;
  }

  clear(): void {
    this.files.clear();
    this.checks = new WeakMap();
    this.stable.clear();
  }
}
