import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { PRELOAD_FORMAT, readPreloadedRepo, writePreloadedRepo } from "../src/lib/preload.ts";

const dirs: string[] = [];
function tmpFile(): string {
  const d = mkdtempSync(join(tmpdir(), "preload-test-"));
  dirs.push(d);
  return join(d, "repo.jsonl");
}
afterEach(() => {
  for (const d of dirs.splice(0)) rmSync(d, { recursive: true, force: true });
});

describe("preloaded repo file", () => {
  it("round-trips arrays, empty arrays and non-array fields", () => {
    const repo = {
      root: "/repo",
      governance: { maintainers: [1, 2] },
      baselineCurrent: null,
      graveyard: [
        { path: "graveyard/GRV-000001.md", data: { id: "GRV-000001" }, body: "line one\nline two\r\n  é 😀" },
        { path: "graveyard/GRV-000002.md", data: { id: "GRV-000002", tags: [] }, body: "" },
      ],
      findings: [{ path: "findings/FND-000001.md", data: { id: "FND-000001" }, body: "x" }],
      leads: [],
    };
    const f = tmpFile();
    writePreloadedRepo(f, repo);
    expect(readPreloadedRepo(f)).toEqual(repo);
  });

  it("writes one record per line after a header, so no line holds the whole repo", () => {
    const repo = { tasks: Array.from({ length: 50 }, (_, i) => ({ id: i, body: "a\nb" })), root: "r" };
    const f = tmpFile();
    writePreloadedRepo(f, repo);
    const lines = readFileSync(f, "utf8").trimEnd().split("\n");
    expect(lines).toHaveLength(51);
    expect(JSON.parse(lines[0]!).format).toBe(PRELOAD_FORMAT);
    expect(JSON.parse(lines[1]!)).toEqual(["tasks", { id: 0, body: "a\nb" }]);
  });

  it("rejects a file in the old single-JSON format", () => {
    const f = tmpFile();
    writeFileSync(f, JSON.stringify({ tasks: [] }));
    expect(() => readPreloadedRepo(f)).toThrow(/not a shrincs-preloaded-repo/);
  });

  it("rejects a record for a field the header did not declare", () => {
    const f = tmpFile();
    writeFileSync(f, `${JSON.stringify({ format: PRELOAD_FORMAT, arrays: ["tasks"], scalars: {} })}\n${JSON.stringify(["nodes", {}])}\n`);
    expect(() => readPreloadedRepo(f)).toThrow(/undeclared field/);
  });
});
