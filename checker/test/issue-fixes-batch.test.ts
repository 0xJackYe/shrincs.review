import { describe, expect, it } from "vitest";
import type { DeriveContext } from "../src/derive.ts";
import { indexRepo } from "../src/graph.ts";
import { checkPinCitations } from "../src/pins.ts";
import { matchedObjectReviews, mismatchedObjectReviews, objectPoints } from "../src/points.ts";
import { validateRecord } from "../src/schema.ts";
import type { CommonFrontMatter, PinFrontMatter, PointsPolicy, RecordFile, ReviewFrontMatter } from "../src/model.ts";
import { BLOB, COMMIT, common, conRec, emptyRepo, pinRec, policy, rec, reviewRec, spcRec } from "./fixtures.ts";

describe("issue fixes batch (checker)", () => {
  it("#28806: verifies R1 pin path blobs from an R4 pin of the exact same (key, repo, commit)", () => {
    const r1Pin = rec<PinFrontMatter>("baseline/R1/PIN-R1-libshrincs.md", {
      id: "PIN-R1-libshrincs",
      type: "baseline-pin",
      title: "libshrincs R1",
      summary: "summary",
      key: "libshrincs",
      baseline: "R1",
      role: "component",
      repo: "SHRINCS/libshrincs",
      commit: COMMIT,
      object_format: "sha1",
      paths: { "proof/theorem.v": BLOB },
      license: "MIT",
      family: "A",
      tier: "component",
      bip_window: COMMIT,
      adapter: null,
      constant_time_claim: false,
      date_pinned: "2026-12-11",
    });
    const cBlob = "1111111111111111111111111111111111111111";
    const r4Pin = rec<PinFrontMatter>("baseline/R4/PIN-R4-libshrincs.md", {
      ...r1Pin.data,
      id: "PIN-R4-libshrincs",
      baseline: "R4",
      tier: "Tier-1",
      paths: { "proof/theorem.v": BLOB, "src/wots.c": cBlob },
    });
    const r1Node = spcRec("wots", {
      baseline: "R1",
      pins: [{ pin: "PIN-R1-libshrincs", path: "src/wots.c", blob: cBlob }],
      links: [{ type: "part-of", target: "PIN-R1-libshrincs" }],
    });
    const repo = emptyRepo({ baselineCurrent: "R4", pins: [r1Pin, r4Pin, pinRec()], nodes: [r1Node] });
    const issues = checkPinCitations(repo, indexRepo(repo));
    expect(issues).toEqual([]);
  });

  it("#18504: accepts optional task field on graveyard records", () => {
    const grv = common("GRV-000100", "graveyard", {
      kind: "null-result",
      subject: "SPC-root",
      reason_code: "claim-survived",
      what_was_tried: "Checked invariants",
      where_it_broke: "Holds everywhere",
      lease: "LSE-000010",
      task: "TASK-901768",
      links: [{ type: "about", target: "SPC-root" }],
    });
    const issues = validateRecord("graveyard", rec("graveyard/GRV-000100.md", grv));
    expect(issues).toEqual([]);
  });

  it("#29941: filters conflicted, ring-disqualified, and stale-round reviewers out of object review payouts and penalties", () => {
    const target = conRec("target", { authors: [100] });
    const mkRev = (id: string, author: number, verdict: ReviewFrontMatter["verdict"], round = 2): RecordFile<ReviewFrontMatter> =>
      reviewRec("CON-target", author, verdict, "medium", {
        id,
        review_round: round,
        created: "2026-12-15",
      });
    const reviews = [
      mkRev("REV-000001", 201, "valid", 2), // honest supporting 1
      mkRev("REV-000002", 202, "valid", 2), // honest supporting 2 -> accepted
      mkRev("REV-000003", 203, "valid", 2), // conflicted -> excluded
      mkRev("REV-000004", 204, "invalid", 2), // ring notCounted -> excluded from penalty
      mkRev("REV-000005", 205, "invalid", 1), // stale round 1 -> excluded from penalty
      mkRev("REV-000006", 206, "invalid", 2), // honest round-2 dissenter -> penalized
    ];
    const ctx: DeriveContext = {
      policy,
      now: new Date("2026-12-15T00:00:00Z"),
      people: (id: number) => ({ tier: "T2", badge: false, conflicted: id === 203 }),
      notCounted: (revId: string) => (revId === "REV-000004" ? "ring" : undefined),
    };
    const repo = emptyRepo({ pins: [pinRec()], nodes: [target], reviews });
    expect(matchedObjectReviews(repo, ctx).map((r) => r.reviewer)).toEqual([201, 202]);
    expect(mismatchedObjectReviews(repo, ctx).map((r) => r.reviewer)).toEqual([206]);
  });

  it("#29120: credits accepted PRF-* proofs toward cross-stratum breadth bonuses", () => {
    const spcProto = spcRec("proto", { links: [{ type: "part-of", target: "PIN-R0-bip" }] });
    const pinNode = rec<PinFrontMatter>("baseline/R0/PIN-R0-net-node.md", {
      ...pinRec().data,
      id: "PIN-R0-net-node",
      key: "net-node",
      repo: "shrincsnet/bitcoin-dev",
    });
    const tvsConsensus = rec<CommonFrontMatter>(
      "crosstest/vectors/TVS-000001.md",
      common("TVS-000001", "test-vector-set", {
        authors: [501],
        pins: [{ pin: "PIN-R0-net-node" }],
        links: [{ type: "about", target: "PIN-R0-net-node" }],
      }) as unknown as CommonFrontMatter,
    );
    const prfProtocol = rec<CommonFrontMatter>(
      "proofs/registry/PRF-000001.md",
      common("PRF-000001", "proof", {
        authors: [501],
        pins: [{ pin: "PIN-R0-bip" }],
        links: [{ type: "proved-by", target: "SPC-proto" }],
      }) as unknown as CommonFrontMatter,
    );
    const revs = [
      reviewRec("TVS-000001", 601, "valid", "medium", { review_round: 1 }),
      reviewRec("TVS-000001", 602, "valid", "medium", { review_round: 1 }),
    ];
    const ctx: DeriveContext = {
      policy,
      now: new Date("2026-12-15T00:00:00Z"),
      people: () => ({ tier: "T2", badge: false }),
    };
    const pp = policy.points as unknown as PointsPolicy;
    const repo = emptyRepo({ pins: [pinRec(), pinNode], nodes: [spcProto, tvsConsensus, prfProtocol], reviews: revs });
    const withoutProof = objectPoints(repo, ctx, pp, {});
    expect(withoutProof.filter((d) => d.event === "breadth-bonus")).toEqual([]);
    const withProof = objectPoints(repo, ctx, pp, { acceptedProofSubjects: new Set(["PRF-000001"]) });
    expect(withProof.some((d) => d.person === 501 && d.event === "breadth-bonus" && d.subject === "BREADTH-2-STRATA")).toBe(true);
  });
});
