// Fast O(tokens) semantic duplicate lookup over task and deliverable titles using an inverted token index with
// Jaccard prefix filtering. Only titles with at least `follow_ups.min_tokens` distinct tokens (default 3) are indexed
// or matched, so short or generic titles (such as synthetic test stubs like "t" or "Question") never trigger false
// positives.
import { followUpPolicy, tokens, type FollowUpPolicy, type Policy } from "@shrincs/checker";

export interface IndexedTitle<T = undefined> {
  id: string;
  title: string;
  meta: T;
}

interface StoredEntry<T> extends IndexedTitle<T> {
  /** Distinct token IDs of the title. */
  toks: Uint32Array;
}

const NO_POSTINGS: readonly number[] = [];

export class TitleIndex<T = undefined> {
  private readonly pol: FollowUpPolicy;
  private readonly entries: StoredEntry<T>[] = [];
  /** Token -> token ID; `postings[id]` lists the entries holding it, ascending. */
  private readonly tokenIds = new Map<string, number>();
  private readonly postings: number[][] = [];
  /** Equal to `stamp` where the entry was already compared, or the token is in the query, in the current `match`. */
  private visited = new Uint32Array(0);
  private inQuery = new Uint32Array(0);
  private stamp = 0;

  constructor(policy: Policy) {
    this.pol = followUpPolicy(policy);
  }

  get minTokens(): number {
    return this.pol.min_tokens;
  }

  get size(): number {
    return this.entries.length;
  }

  /** Add a title to the index if it has at least `min_tokens` distinct tokens. Returns true when indexed. */
  add(id: string, title: string, meta?: T): boolean {
    if (!title) return false;
    const words = tokens(title);
    if (words.size < this.pol.min_tokens) return false;
    const idx = this.entries.length;
    const toks = new Uint32Array(words.size);
    let n = 0;
    for (const word of words) {
      let tok = this.tokenIds.get(word);
      if (tok === undefined) {
        tok = this.postings.length;
        this.tokenIds.set(word, tok);
        this.postings.push([]);
      }
      toks[n++] = tok;
      this.postings[tok]!.push(idx);
    }
    this.entries.push({ id, title, meta: meta as T, toks });
    return true;
  }

  private beginQuery(): number {
    if (this.visited.length < this.entries.length) this.visited = new Uint32Array(this.entries.length * 2);
    if (this.inQuery.length < this.postings.length) this.inQuery = new Uint32Array(this.postings.length * 2);
    if (this.stamp === 0xffffffff) {
      this.visited.fill(0);
      this.inQuery.fill(0);
      this.stamp = 0;
    }
    return ++this.stamp;
  }

  /**
   * Return the first indexed entry whose title is `similar()` to `title` (excluding `excludeId`), or null.
   * Titles with fewer than `min_tokens` distinct tokens never match anything.
   *
   * Prefix-filtering bound (Pigeonhole Principle): for sets A, B with |A|, |B| >= min_tokens, Jaccard(A, B) >= s
   * requires |A ∩ B| >= minShared = ceil(s * |B|). Therefore B can miss at most `|B| - minShared` tokens in A, so
   * every true match MUST appear in at least one of the `prefixLen = |B| - minShared + 1` rarest posting lists of B.
   * Scanning only those rarest lists avoids high-frequency domain tokens while preserving zero false negatives.
   *
   * The result is the lowest-numbered matching entry. Posting lists are ascending, so each scan stops at the best hit
   * so far. An import matches thousands of titles against tens of thousands of entries, so this allocates nothing per
   * candidate: candidate sets and their sorted copies were a large part of an import's garbage (2026-12-15).
   */
  match(title: string, excludeId?: string): IndexedTitle<T> | null {
    if (this.entries.length === 0 || !title) return null;
    const words = tokens(title);
    const bSize = words.size;
    if (bSize < this.pol.min_tokens) return null;
    const s = this.pol.similarity;
    const minShared = Math.max(1, Math.ceil(s * bSize - 1e-12));
    const maxASize = Math.floor(bSize / s + 1e-12);
    const prefixLen = Math.min(bSize, bSize - minShared + 1);
    const stamp = this.beginQuery();
    const { entries, visited, inQuery } = this;
    // Collect posting lists sorted by ascending length so we only touch the `prefixLen` rarest tokens.
    const lists: (readonly number[])[] = [];
    for (const word of words) {
      const tok = this.tokenIds.get(word);
      if (tok !== undefined) inQuery[tok] = stamp;
      lists.push(tok === undefined ? NO_POSTINGS : this.postings[tok]!);
    }
    lists.sort((a, b) => a.length - b.length);
    let best = entries.length;
    for (let i = 0; i < prefixLen; i++) {
      const list = lists[i]!;
      for (let j = 0; j < list.length; j++) {
        const idx = list[j]!;
        if (idx >= best) break;
        if (visited[idx] === stamp) continue;
        visited[idx] = stamp;
        const entry = entries[idx]!;
        const toks = entry.toks;
        const aSize = toks.length;
        if (aSize < minShared || aSize > maxASize) continue;
        if (excludeId !== undefined && entry.id === excludeId) continue;
        let shared = 0;
        for (let k = 0; k < aSize; k++) if (inQuery[toks[k]!] === stamp) shared++;
        if (shared >= minShared && shared / (aSize + bSize - shared) >= s) {
          best = idx;
          break;
        }
      }
    }
    return entries[best] ?? null;
  }

  /** Return the first match across a candidate's non-empty duplicate-comparison texts (excluding `excludeId`). */
  matchAny(titles: readonly string[], excludeId?: string): IndexedTitle<T> | null {
    for (const title of titles) {
      const hit = this.match(title, excludeId);
      if (hit) return hit;
    }
    return null;
  }
}
