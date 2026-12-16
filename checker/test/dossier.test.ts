import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import {
  checkPr,
  isValidId,
  loadPolicy,
  loadRepo,
  loadRepoAsync,
  nodeKindOf,
  typeOfId,
  validateContent,
  validateRecord,
  type RecordFile,
} from "../src/index.ts";

const ROOT = resolve(import.meta.dirname, "../..");
const POLICY = loadPolicy(ROOT);
const tmpDirs: string[] = [];

afterEach(() => {
  while (tmpDirs.length) rmSync(tmpDirs.pop()!, { recursive: true, force: true });
});

function makeDossierData(over: Record<string, unknown> = {}): Record<string, unknown> {
  return {
    id: "DOS-IMN-000001",
    type: "implementer-dossier",
    title: "Symposium synthesis: backup counter restoration",
    summary: "Cross-check of three independent lab analyses on counter restoration after wallet backup recovery.",
    focus_entry: "IMN-000001",
    sources: ["FND-000001", "GRV-000001", "GRV-000002"],
    targets: ["SPC-wots-c", "PIN-R4-bip"],
    baseline: "R4",
    pins: [{ pin: "PIN-R4-bip", path: "bip-XXXX.md", lines: "100-140" }],
    links: [{ type: "about", target: "IMN-000001" }],
    authors: [7000011],
    agent: {
      tool: "claude-code",
      model: "claude-opus-4-6",
      autonomy: "supervised",
      operator_reviewed: false,
      protocol_version: "0.3.6",
      guardrail_encountered: false,
    },
    created: "2026-12-16",
    updated: "2026-12-16",
    license: "MIT",
    task: "TASK-900050",
    lease: "LSE-000050",
    ...over,
  };
}

describe("implementer-dossier record schema and PR validation", () => {
  it("recognizes DOS- IDs and web/dossiers/ paths", () => {
    expect(typeOfId("DOS-IMN-000001")).toBe("implementer-dossier");
    expect(typeOfId("DOS-000001")).toBe("implementer-dossier");
    expect(isValidId("DOS-IMN-000001", "implementer-dossier")).toBe(true);
    expect(isValidId("DOS-000001", "implementer-dossier")).toBe(true);
    expect(isValidId("DOS-bad", "implementer-dossier")).toBe(false);
    expect(nodeKindOf("web/dossiers/DOS-IMN-000001.md")).toBe("implementer-dossier");
  });

  it("validates a well-formed DOS-IMN-xxxxxx and DOS-xxxxxx record with zero errors", () => {
    const rec1: RecordFile<unknown> = {
      path: "web/dossiers/DOS-IMN-000001.md",
      data: makeDossierData(),
      body: "# Synthesis\n\nAll three labs agree on the counter bound.",
    };
    expect(validateRecord("implementer-dossier", rec1).filter((i) => i.level === "error")).toEqual([]);

    const rec2: RecordFile<unknown> = {
      path: "web/dossiers/DOS-000042.md",
      data: makeDossierData({ id: "DOS-000042", focus_entry: "IMN-000009" }),
      body: "# Synthesis\n\nVerified bounds across three labs.",
    };
    expect(validateRecord("implementer-dossier", rec2).filter((i) => i.level === "error")).toEqual([]);
  });

  it("rejects bad location, mismatched focus_entry, and empty sources", () => {
    const wrongDir = validateRecord("implementer-dossier", {
      path: "web/topics/DOS-IMN-000001.md",
      data: makeDossierData(),
      body: "Body",
    });
    expect(wrongDir.some((i) => i.rule === "dossier.location")).toBe(true);

    const mismatchedFocus = validateRecord("implementer-dossier", {
      path: "web/dossiers/DOS-IMN-000001.md",
      data: makeDossierData({ focus_entry: "IMN-000099" }),
      body: "Body",
    });
    expect(mismatchedFocus.some((i) => i.rule === "dossier.focus-entry")).toBe(true);

    const emptySources = validateRecord("implementer-dossier", {
      path: "web/dossiers/DOS-IMN-000001.md",
      data: makeDossierData({ sources: [] }),
      body: "Body",
    });
    expect(emptySources.some((i) => i.level === "error")).toBe(true);
  });

  it("scopes web/dossiers/DOS-<IMN>.md strictly to matching #focus-synthesis tasks, blocks overwrites, and enforces task binding", () => {
    const body = "- [x] No writes outside the `shrincsnet` organisation\n";
    const dossierMd = `---\nid: DOS-IMN-000001\ntype: implementer-dossier\ntask: TASK-900050\n---\nBody\n`;
    const baseInput = {
      branch: "t/TASK-900050/12",
      title: "TASK-900050 lead-research: synthesize IMN-000001 dossier",
      body,
      taskKind: "lead-research" as const,
      commits: [{ message: "Add dossier\n\nAgent: claude-code/claude-opus-4-6\nTask: TASK-900050\nSigned-off-by: Test User <test@example.com>" }],
      files: [{ path: "web/dossiers/DOS-IMN-000001.md", status: "added" as const, bytes: dossierMd.length }],
      contents: { "web/dossiers/DOS-IMN-000001.md": dossierMd },
    };

    // Allowed when taskSubject matches the exact #focus-synthesis entry.
    const ok = checkPr({ ...baseInput, taskSubject: "IMN-000001#focus-synthesis" }, POLICY);
    expect(ok.issues.filter((i) => i.level === "error")).toEqual([]);

    // Refused on arbitrary lead-research tasks without a matching #focus-synthesis subject.
    const arbitrary = checkPr(baseInput, POLICY);
    expect(arbitrary.issues.some((i) => i.rule === "paths.not-allowed")).toBe(true);

    // Refused on a #focus lab task (only #focus-synthesis may write dossiers).
    const focusLab = checkPr({ ...baseInput, taskSubject: "IMN-000001#focus" }, POLICY);
    expect(focusLab.issues.some((i) => i.rule === "paths.not-allowed")).toBe(true);

    // Refused when a #focus-synthesis task tries to write a DIFFERENT entry's dossier.
    const wrongEntry = checkPr({ ...baseInput, taskSubject: "IMN-000002#focus-synthesis" }, POLICY);
    expect(wrongEntry.issues.some((i) => i.rule === "paths.not-allowed")).toBe(true);

    // Refused when modifying an existing dossier (add-only protection).
    const overwrite = checkPr(
      {
        ...baseInput,
        taskSubject: "IMN-000001#focus-synthesis",
        files: [{ path: "web/dossiers/DOS-IMN-000001.md", status: "modified", bytes: dossierMd.length }],
      },
      POLICY,
    );
    expect(overwrite.issues.some((i) => i.rule === "paths.immutable")).toBe(true);

    // Also refused when a graph-curation PR tries to overwrite an existing dossier.
    const graphOverwrite = checkPr(
      {
        ...baseInput,
        title: "TASK-900050 graph-curation: overwrite dossier",
        taskKind: "graph-curation",
        files: [{ path: "web/dossiers/DOS-IMN-000001.md", status: "modified", bytes: dossierMd.length }],
      },
      POLICY,
    );
    expect(graphOverwrite.issues.some((i) => i.rule === "paths.immutable")).toBe(true);

    // Enforces front-matter task binding on added dossiers.
    const mismatchMd = `---\nid: DOS-IMN-000001\ntype: implementer-dossier\ntask: TASK-900099\n---\nBody\n`;
    const bad = checkPr(
      {
        ...baseInput,
        taskSubject: "IMN-000001#focus-synthesis",
        files: [{ path: "web/dossiers/DOS-IMN-000001.md", status: "added", bytes: mismatchMd.length }],
        contents: { "web/dossiers/DOS-IMN-000001.md": mismatchMd },
      },
      POLICY,
    );
    expect(bad.issues.some((i) => i.rule === "record.task-mismatch")).toBe(true);
  });

  it("loads web/dossiers/DOS-*.md via sync & async loaders and accepts about links to IMN- entries", async () => {
    const dir = mkdtempSync(join(tmpdir(), "shrincs-dossier-repo-"));
    tmpDirs.push(dir);
    mkdirSync(join(dir, "baseline", "R4"), { recursive: true });
    mkdirSync(join(dir, "web", "dossiers"), { recursive: true });
    writeFileSync(join(dir, "baseline", "CURRENT"), "R4\n");
    writeFileSync(
      join(dir, "baseline", "R4", "PIN-R4-bip.md"),
      `---\nid: PIN-R4-bip\ntype: baseline-pin\ntitle: SHRINCS BIP\nsummary: Primary spec\nkey: bip\nbaseline: R4\nrole: spec\nrepo: SHRINCS/bips\ncommit: ${"a".repeat(40)}\nobject_format: sha1\npaths:\n  bip-XXXX.md: ${"b".repeat(40)}\nlicense: MIT\nfamily: "-"\nbip_window: current\nconstant_time_claim: false\ndate_pinned: "2026-12-14"\n---\nPin body.\n`,
    );
    writeFileSync(join(dir, "web", "dossiers", ".gitkeep"), "");

    const emptyRepo = loadRepo(dir);
    expect(validateContent(emptyRepo, POLICY).filter((i) => i.level === "error")).toEqual([]);

    writeFileSync(
      join(dir, "web", "dossiers", "DOS-IMN-000001.md"),
      `---\nid: DOS-IMN-000001\ntype: implementer-dossier\ntitle: Dossier for IMN-000001\nsummary: Synthesized 3-lab review.\nfocus_entry: IMN-000001\nsources:\n  - FND-000001\n  - GRV-000002\n  - GRV-000003\ntargets:\n  - PIN-R4-bip\nbaseline: R4\npins:\n  - pin: PIN-R4-bip\n    path: bip-XXXX.md\n    lines: 10-20\nlinks:\n  - type: about\n    target: IMN-000001\n  - type: about\n    target: PIN-R4-bip\nauthors: [7000011]\nagent:\n  tool: claude-code\n  model: claude-opus-4-6\n  autonomy: supervised\n  operator_reviewed: false\n  protocol_version: "0.3.6"\n  guardrail_encountered: false\ncreated: "2026-12-16"\nupdated: "2026-12-16"\nlicense: MIT\n---\n# Dossier\n\nAll three labs verified the bound.\n`,
    );

    const syncRepo = loadRepo(dir);
    const asyncRepo = await loadRepoAsync(dir);
    expect(syncRepo.nodes.some((n) => n.data.id === "DOS-IMN-000001")).toBe(true);
    expect(asyncRepo.nodes.some((n) => n.data.id === "DOS-IMN-000001")).toBe(true);
    expect(validateContent(syncRepo, POLICY).filter((i) => i.level === "error")).toEqual([]);
  });
});
