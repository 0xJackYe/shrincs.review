// Owner decision 2026-12-10 (ADR 0015): the project is neutral and names no company as sponsor or host.
// Fails if the former sponsor's name reappears anywhere in a tracked file (case-insensitive).
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";

const ROOT = resolve(import.meta.dirname, "..", "..");
// Built from parts so this file does not match itself.
const NAME = ["anchor", "watch"].join("");

describe("neutral project (ADR 0015)", () => {
  it(`no tracked file mentions the former sponsor (case-insensitive)`, () => {
    const files = execFileSync("git", ["ls-files", "-z"], { cwd: ROOT, encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }).split("\0").filter(Boolean);
    expect(files.length).toBeGreaterThan(100);
    const hits: string[] = [];
    for (const f of files) {
      let text: string;
      try { text = readFileSync(join(ROOT, f), "latin1"); } catch { continue; } // deleted in the working tree
      if (text.toLowerCase().includes(NAME)) hits.push(f);
    }
    expect(hits).toEqual([]);
  });

  it("config has no sponsor field", () => {
    const project = JSON.parse(readFileSync(join(ROOT, "config", "project.json"), "utf8")) as Record<string, unknown>;
    expect(project).not.toHaveProperty("sponsor");
  });
});
