import { describe, expect, it } from "vitest";
import { parseAutoReviewOutput } from "../src/auto-review.ts";
import { deriveAll, deriveFinding, type DeriveContext } from "../src/derive.ts";
import { FrontMatterError, parseFrontMatter } from "../src/frontmatter.ts";
import { indexRepo } from "../src/graph.ts";
import { signInternal, verifyInternal } from "../src/internal-hmac.ts";
import { computeInputsMerkleRoot, validateKnowledgeWeb } from "../src/knowledge-web.ts";
import { checkLinks } from "../src/links.ts";
import { lintNotifications } from "../src/lint-notify.ts";
import type { CommonFrontMatter, FindingBundle, WebDigestFrontMatter } from "../src/model.ts";
import { checkPaths, checkTreeEntries } from "../src/pr.ts";
import { renderMarkdown } from "../src/render.ts";
import { validateRecord } from "../src/schema.ts";
import { COMMIT, common, conRec, emptyRepo, findingData, pinRec, policy, rec, reviewRec } from "./fixtures.ts";

describe("security hardening (checker)", () => {
  it("SEC-CHK-H01 & L01: rejects modifying immutable record directories outside amendments and rejects executable files", () => {
    const modFnd = checkPaths("area-review", [{ path: "findings/FND-000010/finding.md", status: "modified" }], policy, { finding: "FND-000010" });
    expect(modFnd.map((i) => i.rule)).toContain("paths.immutable");
    const modRev = checkPaths("object-review", [{ path: "reviews/REV-000010.md", status: "modified" }], policy, { review: "REV-000010" });
    expect(modRev.map((i) => i.rule)).toContain("paths.immutable");
    const amendOk = checkPaths("amendment", [{ path: "findings/FND-000010/finding.md", status: "modified" }], policy, { finding: "FND-000010" });
    expect(amendOk).toEqual([]);

    expect(checkTreeEntries([{ path: "findings/FND-000010/evidence/poc.sh", status: "added", executable: true }]).map((i) => i.rule)).toEqual(["paths.executable"]);
    expect(checkTreeEntries([{ path: "scripts/tool.sh", status: "added", executable: true }], { allowExecutable: true })).toEqual([]);
  });

  it("SEC-CHK-H02: rejects YAML anchors/aliases inside flow sequences and duplicate top-level keys after sequence items", () => {
    const flowAlias = "---\na: [&x 1, *x]\n---\nbody\n";
    expect(() => parseFrontMatter(flowAlias, "test.md")).toThrow(FrontMatterError);

    const flowDup = "---\na: [{x: 1, x: 2}]\n---\nbody\n";
    expect(() => parseFrontMatter(flowDup, "test.md")).toThrow(FrontMatterError);

    const multilineFlowAlias = "---\na: [\n  &x 1,\n  *x\n]\n---\nbody\n";
    expect(() => parseFrontMatter(multilineFlowAlias, "test.md")).toThrow(FrontMatterError);

    const dupAfterSeq = "---\nid: FND-000001\nlinks:\n- type: about\n  target: SPC-root\nid: FND-999999\n---\nbody\n";
    expect(() => parseFrontMatter(dupAfterSeq, "test.md")).toThrow(FrontMatterError);

    const xmlNonChar = "---\nid: FND-000001\ntitle: bad\uFFFFchar\n---\nbody\n";
    expect(() => parseFrontMatter(xmlNonChar, "test.md")).toThrow(FrontMatterError);
  });

  it("SEC-CHK-H03: flags web.merkle-mismatch unconditionally even when a declared input record is missing or dirty", () => {
    const grv = rec("graveyard/GRV-000001.md", common("GRV-000001", "graveyard", {
      kind: "null-result",
      subject: "SPC-root",
      reason_code: "claim-survived",
      what_was_tried: "t",
      where_it_broke: "b",
      links: [{ type: "about", target: "PIN-R0-bip" }],
    }) as any);
    const fakeMerkle = "0".repeat(64);
    const badInputs = [
      { id: "GRV-000001", sha256: "a".repeat(64), state: "accepted" },
      { id: "GRV-999999", sha256: "b".repeat(64), state: "accepted" }, // missing -> dirty_records.length > 0
    ];
    expect(computeInputsMerkleRoot(badInputs)).not.toBe(fakeMerkle);
    const dig = rec<CommonFrontMatter>("web/digests/DIG-proto-001.md", common("DIG-proto-001", "web-digest", {
      stratum: "core-protocol",
      targets: ["PIN-R0-bip"],
      inputs_merkle_root: fakeMerkle,
      records: badInputs,
    } as Partial<WebDigestFrontMatter>) as unknown as CommonFrontMatter);
    const repo = emptyRepo({ pins: [pinRec()], graveyard: [grv], nodes: [dig] });
    const issues = validateKnowledgeWeb(repo, policy);
    expect(issues.some((i) => i.level === "error" && i.rule === "web.merkle-mismatch")).toBe(true);
  });

  it("SEC-CHK-H04: blocks CommonMark backtick-in-info-string fence bypasses, unclosed fences, and github.com. / double-slash URLs", () => {
    const infoBacktickBypass = "```a`\n@victim https://github.com/bitcoin/bips/issues/1\n```";
    const res1 = lintNotifications(infoBacktickBypass, "PR body", ["bitcoin"]).map((i) => i.rule);
    expect(res1).toContain("notify.mention");
    expect(res1).toContain("notify.upstream-url");

    const unclosedFence = "```\n@victim see bitcoin/bips#2407";
    const res2 = lintNotifications(unclosedFence, "PR body", ["bitcoin"]).map((i) => i.rule);
    expect(res2).toContain("notify.mention");
    expect(res2).toContain("notify.cross-ref");

    expect(lintNotifications("https://github.com./bitcoin/bips/pull/1", "PR body").map((i) => i.rule)).toEqual(["notify.upstream-url"]);
    expect(lintNotifications("https://github.com//bitcoin/bips/issues/2", "PR body").map((i) => i.rule)).toEqual(["notify.upstream-url"]);
  });

  it("SEC-CHK-H05: prevents unaccepted draft/rejected nodes from deprecating accepted nodes via supersedes", () => {
    const acceptedNode = conRec("established", { authors: [10] });
    const unreviewedAttacker = conRec("unreviewed", {
      authors: [99],
      links: [{ type: "supersedes", target: "CON-established" }],
    });
    const revs = [
      reviewRec("CON-established", 201, "valid", "medium", { review_round: 1 }),
      reviewRec("CON-established", 202, "valid", "medium", { review_round: 1 }),
    ];
    const ctx: DeriveContext = {
      policy,
      now: new Date("2026-12-15T00:00:00Z"),
      people: () => ({ tier: "T2", badge: false }),
    };
    const repo = emptyRepo({ pins: [pinRec()], nodes: [acceptedNode, unreviewedAttacker], reviews: revs });
    const derived = deriveAll(repo, ctx);
    expect(derived.nodes["CON-established"]).toBe("accepted");
    expect(derived.nodes["CON-unreviewed"]).toBe("draft");
  });

  it("SEC-CHK-H06: prevents post-designation withdrawal from overriding a terminal auto-review refutation", () => {
    const bundle: FindingBundle = {
      dir: "findings/FND-000777",
      finding: rec("findings/FND-000777/finding.md", findingData("FND-000777", { claimed_severity: "medium" })),
      reviews: [],
      decisions: [],
      evidence: [],
      withdrawal: rec("findings/FND-000777/withdrawal.md", {
        id: "WDR-000777",
        type: "withdrawal",
        subject: "FND-000777",
        authors: [1],
        created: "2026-12-15",
        updated: "2026-12-15",
        reason: "trying to dodge refutation penalty",
      } as any),
    };
    const ctx: DeriveContext = {
      policy,
      now: new Date("2026-12-15T12:00:00Z"),
      people: () => ({ tier: "T2", badge: false }),
      designation: (id: string) =>
        id === "FND-000777"
          ? {
              object: "FND-000777",
              verdict: "invalid",
              severity: null,
              duplicate_of: null,
              effect: "decides",
              confirmed: false,
              at: "2026-12-14T10:00:00Z",
            }
          : undefined,
    };
    expect(deriveFinding(bundle, ctx).state).toBe("refuted");
  });

  it("SEC-CHK-M03, M05, M06 & L01: hardens auto-review output parser, rehype-sanitize, forbidden keys, duplicate URL cites, and internal HMAC v2", () => {
    const dupCit = parseAutoReviewOutput(
      JSON.stringify({
        verdict: "valid",
        severity: "low",
        confidence: 0.9,
        citations: [
          { pin: "PIN-R0-bip", path: "SHRINCS.md", check: "supports" },
          { pin: "PIN-R0-bip", path: "SHRINCS.md", check: "supports" },
        ],
        duplicate_of: null,
        reasoning: "Checked excerpt.",
      }),
      "finding",
      [{ pin: "PIN-R0-bip", path: "SHRINCS.md", repo: "SHRINCS/shrincs-bip", commit: COMMIT }],
    );
    expect(dupCit.ok).toBe(false);

    const nonDupWithId = parseAutoReviewOutput(
      JSON.stringify({
        verdict: "valid",
        severity: "low",
        confidence: 0.9,
        citations: [],
        duplicate_of: "FND-000001",
        reasoning: "Checked.",
      }),
      "finding",
      [],
    );
    expect(nonDupWithId.ok).toBe(false);

    expect(renderMarkdown("[click](javascript:alert(1))")).not.toContain("javascript:");

    const protoObj = Object.create(null) as Record<string, unknown>;
    Object.assign(protoObj, common("CON-x", "concept"));
    Object.defineProperty(protoObj, "constructor", { value: "polluted", enumerable: true });
    expect(validateRecord("concept", rec("graph/concepts/CON-x.md", protoObj)).some((i) => i.rule === "schema.unknown-field")).toBe(true);

    const dupUrlNode = conRec("dupurl", {
      links: [
        { type: "cites", target: "https://eprint.iacr.org/2024/001" },
        { type: "cites", target: "https://eprint.iacr.org/2024/001" },
      ],
    });
    const repo = emptyRepo({ pins: [pinRec()], nodes: [dupUrlNode] });
    expect(checkLinks(indexRepo(repo), policy).issues.map((i: { rule: string }) => i.rule)).toContain("link.duplicate");

    const now = new Date("2026-12-15T00:00:00Z");
    const ts = String(Math.floor(now.getTime() / 1000));
    const hdrs = signInternal("secret", ts, "deliv-1", "", { method: "GET", pathWithQuery: "/internal/people" });
    expect(
      verifyInternal(
        "secret",
        { timestamp: hdrs["x-shrincs-timestamp"], delivery: hdrs["x-shrincs-delivery"], signature: hdrs["x-shrincs-signature-256"], signatureV2: hdrs["x-shrincs-signature-v2-256"] },
        "",
        now,
        { method: "GET", pathWithQuery: "/internal/people" },
      ).ok,
    ).toBe(true);
    expect(
      verifyInternal(
        "secret",
        { timestamp: hdrs["x-shrincs-timestamp"], delivery: hdrs["x-shrincs-delivery"], signature: hdrs["x-shrincs-signature-256"], signatureV2: hdrs["x-shrincs-signature-v2-256"] },
        "",
        now,
        { method: "GET", pathWithQuery: "/internal/leases/reassignable" },
      ),
    ).toEqual({ ok: false, reason: "bad-signature" });
  });
});
