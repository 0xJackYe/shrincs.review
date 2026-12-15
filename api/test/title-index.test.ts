import { followUpPolicy, loadPolicy, tokens } from "@shrincs/checker";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { TitleIndex } from "../src/dedup.ts";

/** The definition `TitleIndex.match` must agree with: the first entry with Jaccard similarity of at least `s`. */
function firstSimilar(entries: { id: string; title: string }[], title: string, exclude: string | undefined, min: number, s: number) {
  const b = tokens(title);
  if (b.size < min) return undefined;
  return entries.find((e) => {
    const a = tokens(e.title);
    if (a.size < min || e.id === exclude) return false;
    const shared = [...b].filter((t) => a.has(t)).length;
    return shared / (a.size + b.size - shared) >= s;
  });
}

describe("TitleIndex.match", () => {
  it("returns the first similar title, as an exhaustive comparison does", () => {
    const base = loadPolicy(join(import.meta.dirname, "../.."));
    let seed = 7;
    const rnd = (n: number) => (seed = (seed * 48271) % 2147483647) % n;
    const words = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot", "golf", "hotel", "india"];
    const title = () => Array.from({ length: 2 + rnd(7) }, () => words[rnd(words.length)]).join(" ");
    let hits = 0;
    for (const similarity of [0.5, 0.6, 0.75, 0.8, 1]) {
      const policy = structuredClone(base);
      (policy.rates as Record<string, unknown>).follow_ups = { ...followUpPolicy(base), similarity };
      const index = new TitleIndex(policy);
      const entries: { id: string; title: string }[] = [];
      for (let i = 0; i < 250; i++) {
        const entry = { id: `T-${rnd(80)}`, title: title() };
        entries.push(entry);
        index.add(entry.id, entry.title);
        const query = title();
        const exclude = rnd(2) ? `T-${rnd(80)}` : undefined;
        const want = firstSimilar(entries, query, exclude, index.minTokens, similarity);
        const got = index.match(query, exclude);
        expect(got && { id: got.id, title: got.title }).toEqual(want ?? null);
        if (want) hits++;
      }
    }
    expect(hits).toBeGreaterThan(200);
  });
});
