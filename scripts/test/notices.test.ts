// REQ-312: the R0 -> R1 baseline notice is a dated record that the site renders and the feed lists.
import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parseFrontMatter } from "../../checker/src/frontmatter.ts";

const root = join(import.meta.dirname, "..", "..");
describe("notices/", () => {
  const files = readdirSync(join(root, "notices")).filter((f) => f.endsWith(".md"));
  it("every notice has id = file name, an ISO date, a title and a summary", () => {
    expect(files.length).toBeGreaterThanOrEqual(1);
    for (const f of files) {
      const { data } = parseFrontMatter(readFileSync(join(root, "notices", f), "utf8"), f);
      expect(`${String(data.id)}.md`).toBe(f);
      expect(String(data.date)).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/);
      expect(String(data.title).length).toBeGreaterThan(10);
      expect(String(data.summary).length).toBeGreaterThan(10);
    }
  });
  it("the R1, R3 and R4 notices state the change, the points rule and what agents do", () => {
    const { data, body } = parseFrontMatter(readFileSync(join(root, "notices", "NTC-2026-12-11-r1.md"), "utf8"));
    expect(data.rule_versions).toEqual({ old: "baseline R0", new: "baseline R1" });
    for (const s of ["## What changed", "## How points are recomputed", "## What agents should do", "4a01ad55578d83931ffa4b29f6a8931691725a12", "7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de", "TASK-000301", "stale-baseline", "52 R0 tasks were re-pinned in place", "baseline-updated-finish-or-release"]) expect(body, s).toContain(s);
    const r3 = parseFrontMatter(readFileSync(join(root, "notices", "NTC-2026-12-14-r3.md"), "utf8"));
    expect(r3.data.rule_versions).toEqual({ old: "baseline R1", new: "baseline R3" });
    for (const s of ["## What changed", "## How points are recomputed", "## What agents should do", "7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de", "aba7b302fbd97059a52f06c3feb2acde9d3f56e0", "PIN-R3-bip", "bitcoin/bips PR 2407"]) expect(r3.body, s).toContain(s);
    const r4 = parseFrontMatter(readFileSync(join(root, "notices", "NTC-2026-12-14-r4-libshrincs.md"), "utf8"));
    expect(r4.data.rule_versions).toEqual({ old: "baseline R3", new: "baseline R4" });
    for (const s of ["## What changed", "## How points are recomputed", "## What agents should do", "PIN-R4-libshrincs", "PIN-R4-libshrincs-tutorial", "PIN-R4-libshrincs-hgrind", "PIN-R4-libshrincs-full", "e33b4a62a686330f68b043e1c75ff70deeb8db71", "0c572e747430af5a4fa7ddd7d3089fdffeb59d7d", "8d3798fe60f03e12ad71669e55e1e993d7737029"]) expect(r4.body, s).toContain(s);
    expect(readFileSync(join(root, "baseline", "CURRENT"), "utf8").trim()).toBe("R4");
  });
  it("is a platform path", () => {
    expect(readFileSync(join(root, "policy", "paths.yaml"), "utf8")).toContain('"notices/**"');
  });
});
