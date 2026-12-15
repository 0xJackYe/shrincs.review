// Owner decision 2026-12-10 (ADR 0015): the project is neutral and names no company as sponsor or host.
// Fails if the former sponsor's name reappears anywhere in a tracked file (case-insensitive).
import { execFileSync, spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";

const ROOT = resolve(import.meta.dirname, "..", "..");
// Built from parts so this file does not match itself.
const NAME = ["anchor", "watch"].join("");

describe("neutral project (ADR 0015)", () => {
  it("no tracked file mentions the former sponsor (case-insensitive)", () => {
    expect(execFileSync("git", ["rev-parse", "--is-inside-work-tree"], { cwd: ROOT, encoding: "utf8" }).trim()).toBe("true");
    // Native C SIMD git grep over all tracked files avoids reading 60k+ files into JS strings one by one.
    const res = spawnSync("git", ["grep", "-ilz", "--fixed-strings", NAME], {
      cwd: ROOT,
      encoding: "utf8",
      maxBuffer: 64 * 1024 * 1024,
    });
    expect([0, 1]).toContain(res.status);
    const hits = res.status === 0 ? res.stdout.split("\0").filter(Boolean) : [];
    expect(hits).toEqual([]);
  });

  it("config has no sponsor field", () => {
    const project = JSON.parse(readFileSync(join(ROOT, "config", "project.json"), "utf8")) as Record<string, unknown>;
    expect(project).not.toHaveProperty("sponsor");
  });
});
