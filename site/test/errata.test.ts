import { describe, expect, it } from "vitest";
import type { PinFrontMatter, RecordFile, SnapshotImplementerEntry } from "@shrincs/checker";
import {
  buildErrataIndex,
  buildGitHubPermalink,
  formatLineRange,
  parseLineRange,
  renderErrataJson,
  renderErrataMarkdown,
  sampleErrataPins,
  type ErrataFindingInput,
  type ErrataLinkRef,
} from "../src/lib/errata.ts";

function pin(over: Partial<PinFrontMatter> & { id: string; key: string; baseline: string; repo: string; commit: string }): PinFrontMatter {
  return {
    type: "baseline-pin",
    title: over.title ?? over.id,
    summary: "Test pin",
    role: "spec",
    object_format: "sha1",
    paths: { "SHRINCS.md": "1".repeat(40), "src/sign.c": "2".repeat(40) },
    license: "MIT",
    family: "-",
    bip_window: "current",
    constant_time_claim: false,
    date_pinned: "2026-12-14",
    ...over,
  };
}

describe("site/src/lib/errata.ts", () => {
  it("parses and formats line ranges and builds safe commit-pinned GitHub permalinks", () => {
    expect(parseLineRange("126-160")).toEqual({ start: 126, end: 160 });
    expect(parseLineRange("42")).toEqual({ start: 42, end: 42 });
    expect(parseLineRange("80-50")).toEqual({ start: 50, end: 80 });
    expect(parseLineRange(undefined)).toEqual({ start: null, end: null });

    expect(formatLineRange(126, 160)).toBe("L126–160");
    expect(formatLineRange(42, 42)).toBe("L42");
    expect(formatLineRange(null, null)).toBe("file");

    const commit = "a".repeat(40);
    expect(buildGitHubPermalink("SHRINCS/bips", commit, "bip-XXXX.md", 10, 25)).toBe(
      `https://github.com/SHRINCS/bips/blob/${commit}/bip-XXXX.md#L10-L25`,
    );
    expect(buildGitHubPermalink("SHRINCS/bips", commit, "bip-XXXX.md", 10, 10)).toBe(
      `https://github.com/SHRINCS/bips/blob/${commit}/bip-XXXX.md#L10`,
    );
    expect(buildGitHubPermalink("SHRINCS/bips", commit, "../etc/passwd", 1, 2)).toBeNull();
    expect(buildGitHubPermalink("bad repo", commit, "bip-XXXX.md", 1, 2)).toBeNull();
  });

  it("canonicalizes historical pins onto active R4 pins, tags commit drift, sorts by path & line, and exports JSON & Markdown", () => {
    const r4BipCommit = "4a01ad55578d83931ffa4b29f6a8931691725a12";
    const r0BipCommit = "5a6878a03bb9e7be713b310f3d7ca31d8a05ec14";
    const r4LibCommit = "86cfca6ddcf79da87cd9a6d0ddc388cf43176b95";

    const pR4Bip = pin({ id: "PIN-R4-bip", key: "bip", baseline: "R4", repo: "SHRINCS/shrincs-bip", commit: r4BipCommit, title: "SHRINCS BIP" });
    const pR1BipSame = pin({ id: "PIN-R1-bip", key: "bip", baseline: "R1", repo: "SHRINCS/shrincs-bip", commit: r4BipCommit });
    const pR0BipOlder = pin({ id: "PIN-R0-bip", key: "bip", baseline: "R0", repo: "SHRINCS/shrincs-bip", commit: r0BipCommit });
    const pR4Lib = pin({ id: "PIN-R4-libshrincs", key: "libshrincs", baseline: "R4", repo: "SHRINCS/libshrincs", commit: r4LibCommit, title: "libshrincs" });

    const allPins: RecordFile<PinFrontMatter>[] = [pR4Bip, pR1BipSame, pR0BipOlder, pR4Lib].map((data) => ({
      path: `baseline/${data.baseline}/${data.id}.md`,
      data,
      body: "",
    }));

    const findings: ErrataFindingInput[] = [
      {
        id: "FND-000010",
        title: "Late-line accepted finding on R1 exact-commit pin",
        finding_type: "spec" as any,
        state: "accepted",
        claimed: "medium",
        verified: "high",
        summary: "Section 4 counter bound off by one.",
        pins: [{ pin: "PIN-R1-bip", path: "SHRINCS.md", lines: "200-220", symbol: "counter_check" }],
        targets: ["PIN-R1-bip"],
        evidence: ["findings/FND-000010/evidence/repro.py"],
      },
      {
        id: "FND-000011",
        title: "Early-line accepted finding on R0 older-commit pin",
        finding_type: "ambiguity",
        state: "accepted",
        claimed: "low",
        verified: "low",
        summary: "Earlier commit ambiguity in leaf indexing.",
        pins: [{ pin: "PIN-R0-bip", path: "SHRINCS.md", lines: "40-60" }],
        targets: ["PIN-R0-bip"],
        evidence: [],
      },
      {
        id: "FND-000012",
        title: "In-review finding on same file",
        finding_type: "math",
        state: "in-review",
        claimed: "medium",
        verified: null,
        provisional: true,
        summary: "Pending confirmation.",
        pins: [{ pin: "PIN-R4-bip", path: "SHRINCS.md", lines: "10-15" }],
        targets: ["PIN-R4-bip"],
        evidence: [],
      },
      {
        id: "FND-000013",
        title: "Refuted finding must be excluded",
        finding_type: "impl-bug",
        state: "refuted",
        claimed: "high",
        verified: null,
        summary: "False alarm.",
        pins: [{ pin: "PIN-R4-bip", path: "SHRINCS.md", lines: "1-5" }],
        targets: ["PIN-R4-bip"],
        evidence: [],
      },
    ];

    const outLinks = new Map<string, Map<string, ErrataLinkRef[]>>([
      ["FND-000010", new Map([["tested-by", [{ label: "tested-by", other: "TVS-000001" }]]])],
    ]);
    const inLinks = new Map<string, Map<string, ErrataLinkRef[]>>([
      ["FND-000010", new Map([["proved-by", [{ label: "proved-by", other: "PRF-000002" }]]])],
    ]);

    const implEntries = new Map<string, SnapshotImplementerEntry[]>([
      ["FND-000011", [{ id: "IMN-000001", kind: "addressed", subject: "FND-000011", author: 1, author_login: "dev", version: 1, supersedes: null, superseded_by: null, category: null, link: "a".repeat(40), round_task: null, at: "2026-12-15T00:00:00Z", label: "Implementer", body: { _untrusted: true, boundary: "0123456789abcdef", content: "", source_id: "IMN-000001", author: 1 } } as any]],
    ]);

    const dossierNode = {
      path: "web/dossiers/DOS-IMN-000001.md",
      data: {
        id: "DOS-IMN-000001",
        type: "implementer-dossier",
        title: "Counter bounds synthesis",
        summary: "All three labs confirmed.",
        focus_entry: "IMN-000001",
        sources: ["FND-000010", "GRV-000001", "GRV-000002"],
        targets: ["PIN-R4-bip"],
        pins: [{ pin: "PIN-R4-bip", path: "SHRINCS.md", lines: "200-220" }],
        authors: [7000011],
        created: "2026-12-16",
        updated: "2026-12-16",
      },
      body: "",
    };

    const idx = buildErrataIndex({
      repo: { baselineCurrent: "R4", pins: allPins, nodes: [dossierNode as any] },
      activePins: [pR4Bip, pR4Lib],
      findings,
      specVersions: {
        baseline: "R4",
        repo: "SHRINCS/shrincs-bip",
        chain: [
          { commit: r0BipCommit, commits_behind_r1: 57 },
          { commit: r4BipCommit, commits_behind_r1: 7 },
        ],
      },
      outgoing: (id) => outLinks.get(id) ?? new Map(),
      backlinks: (id) => inLinks.get(id) ?? new Map(),
      implementerEntriesFor: (id) => implEntries.get(id) ?? [],
      fixStatus: (entries) => (entries.some((e) => e.kind === "addressed") ? "addressed-upstream" : "reported"),
      proofStatus: (id) => (id === "PRF-000002" ? { label: "prover-verified" } : null),
    });

    const bip = idx.byPin.get("PIN-R4-bip")!;
    expect(bip.counts).toMatchObject({
      total: 3,
      accepted: 2,
      in_review: 1,
      unaddressed: 1,
      addressed_or_fixed: 1,
      exact_commit: 1,
      older_commit: 1,
      files: 1,
      dossiers: 1,
    });

    // Sorted ascending by start line: FND-000012 (10-15), FND-000011 (40-60), FND-000010 (200-220). FND-000013 excluded.
    const entries = bip.files[0]!.entries;
    expect(entries.map((e) => e.id)).toEqual(["FND-000012", "FND-000011", "FND-000010"]);
    expect(entries[1]).toMatchObject({
      id: "FND-000011",
      commit_match: "older-commit",
      commits_behind: 50,
      fix_status: "addressed-upstream",
    });
    expect(entries[2]).toMatchObject({
      id: "FND-000010",
      commit_match: "exact-commit",
      commits_behind: 0,
      severity: "high",
      vectors: ["TVS-000001"],
      proofs: [{ id: "PRF-000002", status: "prover-verified" }],
      evidence: ["findings/FND-000010/evidence/repro.py"],
      permalink: `https://github.com/SHRINCS/shrincs-bip/blob/${r4BipCommit}/SHRINCS.md#L200-L220`,
    });

    const json = renderErrataJson(bip, "2026-12-16T00:00:00Z");
    expect(json).toMatchObject({ schema: "shrincs-errata/1", baseline: "R4" });
    expect((json.dossiers as any[])[0].id).toBe("DOS-IMN-000001");

    const md = renderErrataMarkdown(bip, "https://shrincs.review");
    expect(md).toContain("# Errata for PIN-R4-bip");
    expect(md).toContain("- [x] **FND-000011**");
    expect(md).toContain("- [ ] **FND-000010**");
    expect(md).not.toContain("FND-000012"); // in-review excluded by default in checklist
    expect(md).toContain("DOS-IMN-000001");
    // Protocol F5: never emit `owner/repo#<n>` cross-repo notifications
    expect(md).not.toMatch(/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+#\d+/);
  });

  it("samples at most 4 stratified pins prioritizing bip, libshrincs, net-node, net-wallet", () => {
    const keys = ["alpha", "beta", "bip", "gamma", "libshrincs", "net-node", "net-wallet", "zeta"];
    const fakePins = keys.map((key) => ({
      pin: pin({ id: `PIN-R4-${key}`, key, baseline: "R4", repo: "SHRINCS/x", commit: "a".repeat(40) }),
      files: [],
      dossiers: [],
      counts: { total: 0, accepted: 0, in_review: 0, unaddressed: 0, addressed_or_fixed: 0, exact_commit: 0, older_commit: 0, files: 0, dossiers: 0 },
    }));
    expect(sampleErrataPins(fakePins).map((p) => p.pin.key)).toEqual(["bip", "libshrincs", "net-node", "net-wallet"]);
    expect(sampleErrataPins(fakePins.slice(0, 3)).map((p) => p.pin.key)).toEqual(["alpha", "beta", "bip"]);
  });

  it("matches active pins by (repo, commit) first and maps re-keyed repos accurately (PIN-R1-bip-pr -> PIN-R4-bip, PIN-R1-bip -> PIN-R4-bip-src)", () => {
    const bipsCommit = "7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de";
    const shrincsR1Commit = "4a01ad55578d83931ffa4b29f6a8931691725a12";
    const shrincsR4Commit = "aba7b302fbd97059a52f06c3feb2acde9d3f56e0";

    const pR4Bip = pin({ id: "PIN-R4-bip", key: "bip", baseline: "R4", repo: "SHRINCS/bips", commit: bipsCommit, lane: "spec" });
    const pR4BipSrc = pin({ id: "PIN-R4-bip-src", key: "bip-src", baseline: "R4", repo: "SHRINCS/shrincs-bip", commit: shrincsR4Commit, lane: "spec" });
    const pR4BipImpl = pin({ id: "PIN-R4-bip-impl", key: "bip-impl", baseline: "R4", repo: "SHRINCS/shrincs-bip", commit: shrincsR4Commit, lane: "as-deployed" });
    const pR1BipPr = pin({ id: "PIN-R1-bip-pr", key: "bip-pr", baseline: "R1", repo: "SHRINCS/bips", commit: bipsCommit, lane: "spec" });
    const pR1Bip = pin({ id: "PIN-R1-bip", key: "bip", baseline: "R1", repo: "SHRINCS/shrincs-bip", commit: shrincsR1Commit, lane: "spec" });

    const allPins = [pR4Bip, pR4BipSrc, pR4BipImpl, pR1BipPr, pR1Bip].map((data) => ({
      path: `baseline/${data.baseline}/${data.id}.md`,
      data,
      body: "",
    }));

    const findings: ErrataFindingInput[] = [
      {
        id: "FND-000101",
        title: "Finding against PIN-R1-bip-pr (SHRINCS/bips exact commit)",
        finding_type: "ambiguity",
        state: "accepted",
        claimed: "medium",
        verified: "medium",
        pins: [{ pin: "PIN-R1-bip-pr", path: "bip-XXXX.md", lines: "10-20" }],
        targets: ["PIN-R1-bip-pr"],
        evidence: [],
      },
      {
        id: "FND-000102",
        title: "Finding against PIN-R1-bip (SHRINCS/shrincs-bip drafting repo)",
        finding_type: "ambiguity",
        state: "accepted",
        claimed: "medium",
        verified: "medium",
        pins: [{ pin: "PIN-R1-bip", path: "SHRINCS.md", lines: "30-40" }],
        targets: ["PIN-R1-bip"],
        evidence: [],
      },
    ];

    const idx = buildErrataIndex({
      repo: { baselineCurrent: "R4", pins: allPins, nodes: [] },
      activePins: [pR4Bip, pR4BipSrc, pR4BipImpl],
      findings,
      outgoing: () => new Map(),
      backlinks: () => new Map(),
      implementerEntriesFor: () => [],
      fixStatus: () => "reported",
    });

    const r4Bip = idx.byPin.get("PIN-R4-bip")!;
    expect(r4Bip.files.flatMap((f) => f.entries).map((e) => [e.id, e.commit_match])).toEqual([
      ["FND-000101", "exact-commit"],
    ]);

    const r4BipSrc = idx.byPin.get("PIN-R4-bip-src")!;
    expect(r4BipSrc.files.flatMap((f) => f.entries).map((e) => [e.id, e.commit_match])).toEqual([
      ["FND-000102", "older-commit"],
    ]);
  });

  it("filters out decided and withdrawn findings even when carrying an unconfirmed provisional flag", () => {
    const pR4Bip = pin({ id: "PIN-R4-bip", key: "bip", baseline: "R4", repo: "SHRINCS/bips", commit: "a".repeat(40) });
    const allPins = [{ path: "baseline/R4/PIN-R4-bip.md", data: pR4Bip, body: "" }];
    const findings: ErrataFindingInput[] = [
      { id: "FND-000201", title: "Refuted with provisional flag", finding_type: "sec", state: "refuted", claimed: "high", verified: null, provisional: true, pins: [{ pin: "PIN-R4-bip", path: "bip.md", lines: "1-2" }], targets: [], evidence: [] },
      { id: "FND-000202", title: "Withdrawn with provisional flag", finding_type: "sec", state: "withdrawn", claimed: "high", verified: null, provisional: true, pins: [{ pin: "PIN-R4-bip", path: "bip.md", lines: "3-4" }], targets: [], evidence: [] },
      { id: "FND-000203", title: "Duplicate with provisional flag", finding_type: "sec", state: "duplicate", claimed: "high", verified: null, provisional: true, pins: [{ pin: "PIN-R4-bip", path: "bip.md", lines: "5-6" }], targets: [], evidence: [] },
      { id: "FND-000204", title: "Accepted with stale provisional flag", finding_type: "sec", state: "accepted", claimed: "high", verified: "high", provisional: true, pins: [{ pin: "PIN-R4-bip", path: "bip.md", lines: "7-8" }], targets: [], evidence: [] },
      { id: "FND-000205", title: "In-review provisional finding", finding_type: "sec", state: "in-review", claimed: "high", verified: null, provisional: true, pins: [{ pin: "PIN-R4-bip", path: "bip.md", lines: "9-10" }], targets: [], evidence: [] },
    ];

    const idx = buildErrataIndex({
      repo: { baselineCurrent: "R4", pins: allPins, nodes: [] },
      activePins: [pR4Bip],
      findings,
      outgoing: () => new Map(),
      backlinks: () => new Map(),
      implementerEntriesFor: () => [],
      fixStatus: () => "reported",
    });

    const entries = idx.byPin.get("PIN-R4-bip")!.files[0]!.entries;
    expect(entries.map((e) => [e.id, e.state, e.provisional])).toEqual([
      ["FND-000204", "accepted", false],
      ["FND-000205", "in-review", true],
    ]);
  });
});
