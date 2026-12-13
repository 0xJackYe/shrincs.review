// `similar` keeps each text's normal form and tokens between calls (the dedupe pass makes over a million calls on
// the real tree). It must answer exactly as the plain definition does, whatever was compared before.
import { describe, expect, it } from "vitest";
import { DEFAULT_FOLLOW_UP_POLICY, jaccard, normaliseText, similar, tokens } from "../src/follow-ups.ts";

/** The definition, with nothing kept between calls. */
function plain(a: string, b: string, p = DEFAULT_FOLLOW_UP_POLICY): boolean {
  const na = normaliseText(a);
  const nb = normaliseText(b);
  if (!na || !nb) return false;
  if (na === nb) return true;
  const ta = tokens(a);
  const tb = tokens(b);
  if (ta.size < p.min_tokens || tb.size < p.min_tokens) return false;
  return jaccard(ta, tb) >= p.similarity;
}

const TEXTS = [
  "", "   ", "!!!", "a", "of to in", "Counter overflow in the stateful path", "counter-overflow in the STATEFUL path!",
  "counter overflow in stateful path", "Leaf index reuse after restore", "leaf index reuse after a restore from backup",
  "Does the verifier reject a signature whose grinding counter is not the smallest one?",
  "Does the verifier reject signatures whose grinding counter is not the smallest?",
  "Is sk_seed mixed into the randomizer before or after the context string?", "ＦＵＬＬ width counter overflow in the stateful path",
  "Ünïcödé words stay words: naïve façade coöperate", "naive facade cooperate unicode words stay words",
  "one two three four five six seven eight nine ten", "ten nine eight seven six five four three two one",
  "one two three four five six seven eight nine eleven", "x".repeat(400), `${"word ".repeat(80)}tail`,
];

describe("similar, with texts prepared once", () => {
  it("answers as the plain definition for every pair, in both orders and when asked again", () => {
    for (let round = 0; round < 2; round++) {
      for (const a of TEXTS) for (const b of TEXTS) expect(similar(a, b), JSON.stringify([a.slice(0, 40), b.slice(0, 40)])).toBe(plain(a, b));
    }
  });

  it("follows the policy passed on each call, not the one used when a text was first seen", () => {
    const a = "one two three four five six seven eight nine ten";
    const b = "one two three four five six seven eight nine eleven";
    const strict = { ...DEFAULT_FOLLOW_UP_POLICY, similarity: 0.99 };
    const loose = { ...DEFAULT_FOLLOW_UP_POLICY, similarity: 0.5 };
    const long = { ...DEFAULT_FOLLOW_UP_POLICY, similarity: 0.5, min_tokens: 50 };
    expect(similar(a, b, strict)).toBe(false);
    expect(similar(a, b, loose)).toBe(true);
    expect(similar(a, b, long)).toBe(false);
    expect(similar(a, b, strict)).toBe(plain(a, b, strict));
  });

  it("stays right after more distinct texts than it keeps", () => {
    const a = "Counter overflow in the stateful path";
    const b = "counter overflow in stateful path";
    expect(similar(a, b)).toBe(true);
    for (let i = 0; i < 20_500; i++) similar(`filler text number ${i} with enough words`, a);
    expect(similar(a, b)).toBe(true);
    expect(similar(a, "Leaf index reuse after restore")).toBe(false);
  });

  it("does not let a caller of tokens() change later answers", () => {
    const a = "one two three four five six seven eight nine ten";
    const b = "one two three four five six seven eight nine eleven";
    const before = similar(a, b);
    tokens(a).clear();
    expect(similar(a, b)).toBe(before);
  });
});
