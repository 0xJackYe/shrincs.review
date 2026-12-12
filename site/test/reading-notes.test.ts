// Maintainers' reading notes (site/reading-notes/, ADR 0038): every note has the fixed form, names a real finding,
// and keeps to the plain-writing rule in its first four sections.
import { readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { loadReadingNotes, parseNoteBody } from "../src/lib/reading-notes.ts";

const ROOT = join(__dirname, "..", "..");
const notes = [...loadReadingNotes(ROOT).values()];
const findingIds = new Set(readdirSync(join(ROOT, "findings")).filter((n) => /^FND-\d{6}$/.test(n)));
const WORD = new RegExp(["quan", "tum"].join(""), "i");
const ABBREVIATION = new RegExp(["p", "q", "c"].join(""), "i");
const PROJECT_ID = /\b(?:FND|SPC|COD|CON|PIN|PRF|TASK|LSE|REV|DEC|COV|LEAD|GRV|IMN|EXP)-[A-Za-z0-9]/;
const words = (t: string) => t.replace(/\[([^\]]*)\]\([^)]*\)/g, "$1").split(/\s+/).filter((w) => /[A-Za-z0-9]/.test(w)).length;

describe("parseNoteBody", () => {
  const ok = "## What the text says\na\n\n## The issue\nb\n\n## Does it matter\nc\n\n## What would fix it\nd\n\n## Words the finder uses\nNone.\n";
  it("reads the five sections", () => {
    const s = parseNoteBody(ok);
    expect(typeof s === "string" ? s : s.words).toBe("None.");
  });
  it("names the first problem", () => {
    expect(parseNoteBody("intro\n" + ok)).toBe("text before the first section");
    expect(parseNoteBody(ok.replace("## The issue", "## Problem"))).toMatch(/expected "The issue"/);
    expect(parseNoteBody(ok.replace("d\n", ""))).toMatch(/empty/);
  });
});

describe("the reading notes", () => {
  it("exist, one per finding at most, each for a finding in the repository", () => {
    expect(notes.length).toBeGreaterThan(20);
    for (const n of notes) expect(findingIds.has(n.finding), n.path).toBe(true);
  });
  it("keep to the plain-writing rule: no project identifiers, 40 to 260 words in the first four sections, a short plain title", () => {
    for (const n of notes) {
      const four = [n.sections.says, n.sections.issue, n.sections.matters, n.sections.fix].join("\n");
      expect(PROJECT_ID.test(four), `${n.path}: project identifier`).toBe(false);
      expect(PROJECT_ID.test(n.plainTitle), `${n.path}: identifier in title`).toBe(false);
      expect(words(four), n.path).toBeGreaterThanOrEqual(40);
      expect(words(four), n.path).toBeLessThanOrEqual(260);
      expect(n.plainTitle.length, n.path).toBeLessThanOrEqual(110);
      expect(/```/.test(four), `${n.path}: code block`).toBe(false);
    }
  });
  it("never use the banned word or its abbreviation (owner rule)", () => {
    for (const n of notes) {
      const all = [n.plainTitle, ...Object.values(n.sections)].join("\n");
      expect(WORD.test(all), n.path).toBe(false);
      expect(ABBREVIATION.test(all), n.path).toBe(false);
    }
  });
});
