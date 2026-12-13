// RecordCache: a long-lived process (warm gate Lambda) reuses parsed records and per-record checks between trees.
// The cached path must give exactly what the uncached one gives, and shared records must be impossible to change.
import { cpSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { loadRepo } from "../src/loader.ts";
import { loadPolicy } from "../src/policy.ts";
import { RecordCache, deepFreeze } from "../src/record-cache.ts";
import { validateContent } from "../src/validate.ts";

const REPO = join(import.meta.dirname, "..", "..");
const FIXTURE = join(REPO, "tests", "fixtures", "content");
const policy = loadPolicy(REPO);

const dirs: string[] = [];
function copyFixture(): string {
  const d = mkdtempSync(join(tmpdir(), "record-cache-"));
  cpSync(FIXTURE, d, { recursive: true });
  dirs.push(d);
  return d;
}
afterEach(() => {
  for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true });
});

function check(root: string, cache?: RecordCache) {
  const issues = [] as ReturnType<typeof validateContent>;
  const repo = loadRepo(root, issues, cache);
  issues.push(...validateContent(repo, policy, { cache }));
  return { repo, issues };
}

describe("RecordCache", () => {
  it("gives the same issues as an uncached run, cold and warm", () => {
    const plain = check(FIXTURE).issues;
    expect(plain.length).toBeGreaterThan(0); // the fixture holds deliberate mistakes, so the comparison means something
    const cache = new RecordCache();
    expect(check(FIXTURE, cache).issues).toEqual(plain);
    const misses = cache.stats.misses;
    expect(check(FIXTURE, cache).issues).toEqual(plain);
    expect(cache.stats.misses).toBe(misses); // nothing parsed again
    expect(cache.stats.checkHits).toBeGreaterThan(0);
  });

  it("parses and checks again only the files whose text changed", () => {
    const a = copyFixture();
    const cache = new RecordCache();
    const first = check(a, cache);
    const task = first.repo.tasks[0]!;
    writeFileSync(join(a, task.path), `---\nid: ${String((task.data as { id: string }).id)}\ntitle: [unterminated\n---\nBody.\n`);
    const before = { ...cache.stats };
    const second = check(a, cache);
    expect(cache.stats.misses - before.misses).toBe(1);
    expect(second.issues).toEqual(check(a).issues); // same as uncached, including the new front-matter error
    expect(second.issues.some((i) => i.path === task.path && i.rule === "schema.front-matter")).toBe(true);
    // The remembered parse error is reported again, identically, without parsing.
    const misses = cache.stats.misses;
    expect(check(a, cache).issues).toEqual(second.issues);
    expect(cache.stats.misses).toBe(misses);
  });

  it("re-runs the per-record checks when the policy content changes, and only then", () => {
    const cache = new RecordCache();
    const repo = check(FIXTURE, cache).repo;
    // Every link host forbidden: content lint must run again and give the uncached answer.
    const changed = { ...policy, contentLint: { ...policy.contentLint, allowed_hosts: [] } } as typeof policy;
    const misses = cache.stats.checkMisses;
    expect(validateContent(repo, changed, { cache })).toEqual(validateContent(loadRepo(FIXTURE, []), changed));
    expect(cache.stats.checkMisses).toBeGreaterThan(misses);
    // A reloaded but equal policy (new objects, same content) is served from the cache.
    validateContent(repo, policy, { cache });
    const settled = cache.stats.checkMisses;
    validateContent(repo, loadPolicy(REPO), { cache });
    expect(cache.stats.checkMisses).toBe(settled);
  });

  it("hands out frozen records, so no caller can change what the next tree sees", () => {
    const cache = new RecordCache();
    const { repo } = check(FIXTURE, cache);
    const task = repo.tasks[0]!;
    expect(Object.isFrozen(task)).toBe(true);
    expect(Object.isFrozen(task.data)).toBe(true);
    expect(() => {
      (task.data as unknown as Record<string, unknown>).title = "changed";
    }).toThrow(TypeError);
    // Uncached loads stay mutable, as before.
    expect(Object.isFrozen(loadRepo(FIXTURE).tasks[0]!.data)).toBe(false);
  });

  it("forgets files no recent tree had", () => {
    const a = copyFixture();
    const cache = new RecordCache(2);
    check(a, cache);
    const files = cache.stats.files;
    const gone = loadRepo(a).tasks[0]!.path;
    rmSync(join(a, gone));
    check(a, cache);
    expect(cache.stats.files).toBe(files); // still kept for one more load
    check(a, cache);
    expect(cache.stats.files).toBe(files - 1);
  });

  it("deepFreeze freezes nested data and leaves primitives alone", () => {
    const v = deepFreeze({ a: [{ b: 1 }], c: "x" });
    expect(Object.isFrozen(v.a[0])).toBe(true);
    expect(deepFreeze(3)).toBe(3);
  });
});
