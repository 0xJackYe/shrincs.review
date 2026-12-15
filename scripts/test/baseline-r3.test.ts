// Baseline R3 (ADR 0045): promotes the SHRINCS BIP submission (SHRINCS/bips@7bfbd44, bitcoin/bips PR 2407 head)
// to the primary `bip` source pin, tracks SHRINCS/shrincs-bip@aba7b30 (+7 commits) on bip-src/bip-impl/bip-vectors,
// and preserves R0, R1 and R2 unchanged.
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { describe, expect, it } from "vitest";
import { parseFrontMatter, validateRecord, type PinFrontMatter, type RecordFile, type TaskFrontMatter } from "../../checker/src/index.ts";

const root = join(import.meta.dirname, "..", "..");
function loadRecords<F>(base: string, re: RegExp): RecordFile<F>[] {
  const out: RecordFile<F>[] = [];
  const walk = (dir: string) => {
    if (!existsSync(dir)) return;
    for (const ent of readdirSync(dir, { withFileTypes: true }).sort((a, b) => (a.name < b.name ? -1 : a.name > b.name ? 1 : 0))) {
      const p = join(dir, ent.name);
      if (ent.isSymbolicLink() ? statSync(p).isDirectory() : ent.isDirectory()) walk(p);
      else if (re.test(ent.name)) {
        const rel = relative(root, p).split("\\").join("/");
        const { data, body } = parseFrontMatter(readFileSync(p, "utf8"), rel);
        out.push({ path: rel, data: data as unknown as F, body });
      }
    }
  };
  walk(base);
  return out;
}

const baselineCurrent = readFileSync(join(root, "baseline", "CURRENT"), "utf8").trim();
const pins = loadRecords<PinFrontMatter>(join(root, "baseline"), /^PIN-R\d+-.+\.md$/);
const r3 = new Map(pins.filter((p) => p.data.baseline === "R3").map((p) => [p.data.key, p]));
const r2Keys = pins.filter((p) => p.data.baseline === "R2").map((p) => p.data.key);
const pin = (k: string) => r3.get(k)!.data;

const BIP_PR_HEAD = "7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de";
const DRAFTING_HEAD = "aba7b302fbd97059a52f06c3feb2acde9d3f56e0";

describe("baseline R3 (ADR 0045)", () => {
  it("is preserved immutably alongside R0/R1/R2 (while baseline/CURRENT has advanced to R4) and validates every R3 pin with zero schema errors", () => {
    expect(baselineCurrent).toBe("R4");
    expect(r2Keys).toHaveLength(33);
    for (const k of r2Keys) {
      if (k !== "bip-pr") expect(r3.has(k), k).toBe(true);
    }
    expect(r3.has("bip-pr")).toBe(false);
    expect(r3.has("bip-src")).toBe(true);
    expect(r3.size).toBe(33);
    for (const p of r3.values()) {
      expect(p.path).toBe(`baseline/R3/${p.data.id}.md`);
      expect(p.data.date_pinned).toBe("2026-12-14");
      expect(p.data.changed_since_previous, p.data.id).toBeTruthy();
      expect(validateRecord("baseline-pin", p).filter((i) => i.level === "error"), p.path).toEqual([]);
    }
  });

  it("promotes the BIP submission (SHRINCS/bips@7bfbd44) to primary `bip` with all 11 verified file blobs", () => {
    const bip = pin("bip");
    expect(bip.repo).toBe("SHRINCS/bips");
    expect(bip.branch).toBe("shrincs-bip");
    expect(bip.commit).toBe(BIP_PR_HEAD);
    expect(bip.upstream_pr).toBe("bitcoin/bips PR 2407");
    expect(Object.keys(bip.paths)).toHaveLength(11);
    expect(Object.values(bip.paths)).not.toContain("unverified");
    expect(bip.paths["bip-XXXX.md"]).toBe("1269d9fabe800d835f1cec0a09066c6c3a4cb763");
    expect(bip.paths["bip-XXXX/docs/state.md"]).toBe("67ab237bca8c7b68ae73153e3ab4020737dc9e9d");
    expect(bip.paths["bip-XXXX/impl/shrincs.py"]).toBe(pin("bip-impl").paths["impl/shrincs.py"]);
  });

  it("advances bip-src, bip-impl and bip-vectors to SHRINCS/shrincs-bip@aba7b30 with verified blobs", () => {
    for (const k of ["bip-src", "bip-impl", "bip-vectors"]) {
      expect(pin(k).repo).toBe("SHRINCS/shrincs-bip");
      expect(pin(k).commit).toBe(DRAFTING_HEAD);
      expect(pin(k).bip_window).toBe(DRAFTING_HEAD);
      expect(Object.values(pin(k).paths)).not.toContain("unverified");
    }
    expect(pin("bip-src").paths["SHRINCS.md"]).toBe("63d6e69c432cb5bc8dff6589069e332be7ff48c8");
    expect(pin("bip-src").paths["docs/state.md"]).toBe("c3dc47f54d33ac5168f6d693508d196ef92861b4");
  });

  it("publishes a valid 11-commit spec-version map ending at aba7b30", () => {
    const sv = JSON.parse(readFileSync(join(root, "baseline/R3/spec-versions.json"), "utf8")) as {
      chain: { commit: string; used_by: string[]; commits_to_next: number | null; commits_behind_r1: number }[];
    };
    expect(sv.chain).toHaveLength(11);
    expect(sv.chain.at(-2)?.commit).toBe("4a01ad55578d83931ffa4b29f6a8931691725a12");
    expect(sv.chain.at(-1)?.commit).toBe(DRAFTING_HEAD);
    sv.chain.forEach((c, i) => {
      expect(c.commits_behind_r1).toBe(sv.chain.slice(i, -1).reduce((n, x) => n + (x.commits_to_next ?? 0), 0));
    });
    const ids = new Set(pins.map((p) => p.data.id));
    for (const c of sv.chain) for (const id of c.used_by) expect(ids.has(id), id).toBe(true);
  });

  it("never writes owner/repo#N references or clickable bitcoin/bips PR/issue URLs (protocol F4 & F5)", () => {
    for (const p of r3.values()) {
      const raw = readFileSync(join(root, p.path), "utf8");
      expect(raw, p.path).not.toMatch(/(?<![\w/.-])[A-Za-z0-9][\w.-]*\/[\w.-]+#\d+(?!\w)/);
      expect(raw, p.path).not.toMatch(/https?:\/\/(?:www\.)?github\.com\/bitcoin\/bips\/(?:pull|issues|commit)/i);
    }
  });

  it("seeds 20 high-priority maintainer-directed R3 source-diff critical questions (TASK-031001..031020)", () => {
    const r3Tasks = loadRecords<TaskFrontMatter>(join(root, "tasks"), /^TASK-0310(?:0[1-9]|1[0-9]|20)\.md$/);
    expect(r3Tasks).toHaveLength(20);
    for (const t of r3Tasks) {
      expect(t.data.baseline, t.path).toBe("R3");
      expect(t.data.kind, t.path).toBe("lead-research");
      expect(t.data.scope_author_maintainer, t.path).toBe(true);
      expect(t.data.priority, t.path).toBeGreaterThanOrEqual(50);
      expect((t.data.pins ?? []).length, t.path).toBeGreaterThan(0);
      for (const pr of t.data.pins ?? []) expect(pr.pin, t.path).toMatch(/^PIN-R3-/);
      expect(validateRecord("task", t).filter((i) => i.level === "error"), t.path).toEqual([]);
      const raw = readFileSync(join(root, t.path), "utf8");
      expect(raw, t.path).toMatch(/\n\*\*Question:\*\* [^\n]+\?\n/);
      expect(raw, t.path).not.toMatch(/\b(contact|reach out|notify|email|mailing list|comment on)\b/i);
      expect(raw, t.path).not.toMatch(/(?<![\w/.-])[A-Za-z0-9][\w.-]*\/[\w.-]+#\d+(?!\w)/);
      expect(raw, t.path).not.toMatch(/https?:\/\/(?:www\.)?github\.com\/(?!shrincsnet\/)[\w.-]+\/[\w.-]+\/(?:pull|pulls|issues|discussions|commit|commits)\b/i);
    }
  });
});
