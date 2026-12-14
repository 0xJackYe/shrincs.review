// scripts/maintainer/pr-inventory.sh with a stub `gh` on PATH (no GitHub). Same pattern as queue-health.test.ts:
// the stub serves fixture pages and logs every call. Issue 8303: large PR listings came back as HTTP 502.
import { spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { afterAll, describe, expect, it } from "vitest";

const SCRIPT = resolve(import.meta.dirname, "..", "maintainer", "pr-inventory.sh");
const roots: string[] = [];
afterAll(() => {
  for (const d of roots) rmSync(d, { recursive: true, force: true });
});

// Page N is $FIX/page-N.json. A file $FIX/fail-N holding a number makes that many calls for page N fail first
// with GitHub's 502 text; $FIX/junk-N makes one call answer with something that is not a list.
const GH_STUB = `#!/usr/bin/env bash
printf '%s\\n' "$*" >> "$FIX/calls.log"
[ "$1" = api ] || { echo "stub gh: unexpected $*" >&2; exit 9; }
n="$(printf '%s' "$2" | sed -n 's/.*[?&]page=\\([0-9]*\\).*/\\1/p')"
if [ -f "$FIX/fail-$n" ]; then
  left="$(cat "$FIX/fail-$n")"
  if [ "$left" -gt 0 ]; then echo $((left - 1)) > "$FIX/fail-$n"; echo "gh: HTTP 502: 502 Bad Gateway" >&2; exit 1; fi
fi
if [ -f "$FIX/junk-$n" ]; then rm "$FIX/junk-$n"; echo '{"message":"Server Error"}'; exit 0; fi
if [ -f "$FIX/page-$n.json" ]; then cat "$FIX/page-$n.json"; else echo '[]'; fi
`;

const pr = (number: number, ref: string, over: Record<string, unknown> = {}) => ({
  number, state: "open", draft: false, head: { ref }, user: { login: "alice" },
  created_at: "2026-12-13T00:00:00Z", updated_at: "2026-12-13T01:00:00Z", merged_at: null, ...over,
});
const full = (from: number) => Array.from({ length: 100 }, (_, i) => pr(from + i, `t/TASK-${String(from + i).padStart(6, "0")}/7`));

function sandbox(pages: unknown[][], o: { fail?: Record<number, number>; junk?: number[] } = {}) {
  const base = mkdtempSync(join(tmpdir(), "pr-inventory-"));
  roots.push(base);
  const bin = join(base, "bin"), fix = join(base, "fix");
  mkdirSync(bin);
  mkdirSync(fix);
  writeFileSync(join(bin, "gh"), GH_STUB);
  chmodSync(join(bin, "gh"), 0o755);
  pages.forEach((p, i) => writeFileSync(join(fix, `page-${i + 1}.json`), JSON.stringify(p)));
  for (const [n, times] of Object.entries(o.fail ?? {})) writeFileSync(join(fix, `fail-${n}`), String(times));
  for (const n of o.junk ?? []) writeFileSync(join(fix, `junk-${n}`), "");
  const run = (args: string[] = [], env: Record<string, string> = {}) => {
    const r = spawnSync("bash", [SCRIPT, ...args], { encoding: "utf8", env: { ...process.env, PATH: `${bin}:${process.env.PATH}`, FIX: fix, GH_REPO: "", PR_INVENTORY_WAIT_SECONDS: "0", ...env } });
    return { code: r.status, out: r.stdout, err: r.stderr, rows: r.stdout.split("\n").filter(Boolean).map((l) => JSON.parse(l) as Record<string, unknown>) };
  };
  const calls = () => (existsSync(join(fix, "calls.log")) ? readFileSync(join(fix, "calls.log"), "utf8").split("\n").filter(Boolean) : []);
  return { run, calls, base };
}

describe("pr-inventory.sh", () => {
  it("is valid bash", () => {
    expect(spawnSync("bash", ["-n", SCRIPT]).status).toBe(0);
  });

  it("reads page after page until a short one, with reads only, and names each PR's kind", () => {
    const last = [pr(201, "r/REV-000009"), pr(202, "m/fix-board", { draft: true }), pr(203, "p/tiers"), pr(204, "patch-1", { user: null }), pr(205, "t/TASK-000205/9", { state: "closed", merged_at: "2026-12-13T02:00:00Z" })];
    const s = sandbox([full(1), full(101), last]);
    const r = s.run(["--state", "all"]);
    expect(r.code).toBe(0);
    expect(r.rows).toHaveLength(205);
    expect(r.rows.slice(200).map((x) => [x.number, x.kind, x.state])).toEqual([[201, "r", "open"], [202, "m", "open"], [203, "p", "open"], [204, "other", "open"], [205, "t", "merged"]]);
    expect(r.rows[201]).toEqual({ number: 202, state: "open", draft: true, branch: "m/fix-board", kind: "m", author: "alice", created_at: "2026-12-13T00:00:00Z", updated_at: "2026-12-13T01:00:00Z", merged_at: null });
    expect(r.rows[203]).toMatchObject({ author: null });
    expect(r.err).toContain("205 pull requests (m 1, other 1, p 1, r 1, t 201)");
    expect(s.calls()).toEqual([1, 2, 3].map((n) => `api repos/shrincsnet/shrincs.review/pulls?state=all&sort=created&direction=asc&per_page=100&page=${n}`));
  });

  it("tries a failed page again and loses nothing (HTTP 502, then an answer that is not a list)", () => {
    const s = sandbox([full(1), [pr(101, "t/TASK-000101/7")]], { fail: { 1: 2 }, junk: [2] });
    const r = s.run();
    expect(r.code).toBe(0);
    expect(r.rows).toHaveLength(101);
    expect(r.err).toContain("page 1 failed (try 1 of 5)");
    expect(r.err).toContain("page 2 failed (try 1 of 5)");
    expect(s.calls().map((c) => c.replace(/.*page=/, ""))).toEqual(["1", "1", "1", "2", "2"]);
  });

  it("gives up after the last try, exits 2 and writes nothing", () => {
    const s = sandbox([full(1), [pr(101, "t/TASK-000101/7")]], { fail: { 2: 9 } });
    const out = join(s.base, "prs.jsonl");
    const r = s.run(["--out", out], { PR_INVENTORY_TRIES: "3" });
    expect(r.code).toBe(2);
    expect(r.err).toContain("page 2 failed 3 times: gh: HTTP 502");
    expect(existsSync(out)).toBe(false);
    expect(r.out).toBe("");
    expect(s.calls()).toHaveLength(4);
  });

  it("keeps one row for a PR that shows up on two pages", () => {
    const first = full(1);
    const r = sandbox([first, [first[99], pr(101, "t/TASK-000101/7")]]).run();
    expect(r.rows.map((x) => x.number)).toEqual(Array.from({ length: 101 }, (_, i) => i + 1));
  });

  it("writes --out in one step and leaves a fresh enough file alone", () => {
    const s = sandbox([[pr(1, "t/TASK-000001/7")]]);
    const out = join(s.base, "prs.jsonl");
    expect(s.run(["--out", out, "--max-age", "10"]).code).toBe(0);
    expect(readFileSync(out, "utf8").trim().split("\n")).toHaveLength(1);
    expect(readdirSync(s.base).filter((f) => f.startsWith("prs.jsonl"))).toEqual(["prs.jsonl"]);
    const again = s.run(["--out", out, "--max-age", "10"]);
    expect(again.code).toBe(0);
    expect(again.err).toContain("less than 10 minutes old; kept");
    expect(s.calls()).toHaveLength(1);
    // Without --max-age the file is read again.
    expect(s.run(["--out", out]).code).toBe(0);
    expect(s.calls()).toHaveLength(2);
  });

  it("refuses bad arguments before any call", () => {
    const s = sandbox([]);
    for (const args of [["--state", "merged"], ["--repo", "a b"], ["--max-age", "5"], ["--out"], ["--nope"]]) expect(s.run(args).code).toBe(2);
    expect(s.run([], { PR_INVENTORY_TRIES: "0" }).code).toBe(2);
    expect(s.calls()).toEqual([]);
  });
});
