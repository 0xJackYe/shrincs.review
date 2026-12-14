import { describe, expect, it } from "vitest";
import {
  BREADTH_BONUS_EVENT,
  OBJECT_REJECTED_EVENT,
  OBJECT_REVIEW_MATCHED_EVENT,
  OBJECT_REVIEW_MISMATCHED_EVENT,
  SUBLAYERS_BY_STRATUM,
  classifyRecordMission,
  classifySublayer,
  deriveFinding,
  findingPoints,
  objectPoints,
  pickArea,
  pickPromotions,
  rankAreas,
  validatePointsPolicy,
  type CommonFrontMatter,
  type GraveyardFrontMatter,
  type PointsPolicy,
  type RecordFile,
  type ReviewFrontMatter,
} from "../src/index.ts";
import { BLOB, bundle, common, conRec, ctx, emptyRepo, findingData, pinRec, policy, rec, reviewRec, spcRec } from "./fixtures.ts";

const pp = policy.points as unknown as PointsPolicy;

let rSeq = 0;
const objReview = (
  subject: string,
  reviewer: number,
  verdict: "valid" | "valid-narrower" | "invalid" | "not-reproducible" = "valid",
  created = "2026-12-05",
): RecordFile<ReviewFrontMatter> => {
  const base = reviewRec(subject, reviewer, verdict as never).data;
  const id = `REV-7${String(++rSeq).padStart(5, "0")}`;
  return rec(`reviews/${id}.md`, { ...base, id, subject, created, updated: created } as ReviewFrontMatter);
};

const grv = (id: string, extra: Record<string, unknown> = {}): RecordFile<GraveyardFrontMatter> =>
  rec(`graveyard/${id}.md`, {
    ...common(id, "graveyard", extra),
    kind: "null-result",
    subject: "SPC-fxmss",
    reason_code: "claim-survived",
    what_was_tried: "checked",
    where_it_broke: "held",
    ...extra,
  } as unknown as GraveyardFrontMatter);

describe("mission-aligned points overhaul & fact-checking engine (points-8, strata-3, dispatch-11)", () => {
  it("validates points-8 policy and rejects malformed mission/fact-check fields", () => {
    expect(validatePointsPolicy(policy)).toEqual([]);
    const bad = validatePointsPolicy({
      ...policy,
      points: {
        ...policy.points,
        mission_multipliers: { "unknown-tier": 2 } as never,
        review_mismatched_object: 10,
        overclaim_haircut: 1.5,
      },
    });
    expect(bad.map((i) => i.rule)).toEqual([
      "points.mission-multipliers",
      "points.policy-shape",
      "points.policy-shape",
    ]);
  });

  it("classifies Core Node P2P/propagation, resource monitoring, and Core reference wallet sublayers and Core Libraries vs Inventory-only tiers", () => {
    expect(SUBLAYERS_BY_STRATUM["core-node"].map((s) => s.id)).toEqual([
      "node-p2p-propagation",
      "node-resource-monitoring",
      "node-reference-wallet",
      "node-mempool-policy",
      "node-tests-vectors",
    ]);
    expect(classifySublayer("core-node", { pins: [{ pin: "PIN-R1-net-node", path: "src/net_processing.cpp", blob: BLOB }] })).toBe("node-p2p-propagation");
    expect(classifySublayer("core-node", { pins: [{ pin: "PIN-R1-net-node", path: "src/script/sigcache.cpp", blob: BLOB }] })).toBe("node-resource-monitoring");
    expect(classifySublayer("core-node", { pins: [{ pin: "PIN-R1-net-node", path: "src/wallet/spend.cpp", blob: BLOB }] })).toBe("node-reference-wallet");

    expect(classifyRecordMission({ targets: ["COD-net-wallet-state"] }, undefined, policy.strata, pp).missionTier).toBe("core-libraries");
    expect(classifyRecordMission({ targets: ["COD-net-miniscript-mr-tree"] }, undefined, policy.strata, pp).missionTier).toBe("core-libraries");
    expect(classifyRecordMission({ targets: ["PIN-R1-net-explorer"] }, undefined, policy.strata, pp).missionTier).toBe("inventory-only");
    expect(classifyRecordMission({ targets: ["COD-flockroot-signer"] }, undefined, policy.strata, pp).missionTier).toBe("auxiliary-apps");
  });

  it("scales accepted findings & matching reviews across mission tiers and awards +20% on medium+ Bitcoin upgrade blockers", () => {
    const mkAccepted = (extra: Record<string, unknown>) => {
      const f = findingData("FND-000100", { claimed_severity: "medium", finding_type: "impl-bug", ...extra });
      const b = bundle(f, [reviewRec("FND-000100", 2, "valid"), reviewRec("FND-000100", 3, "valid")]);
      return findingPoints(b, deriveFinding(b, ctx()), pp, { ctx: ctx() });
    };

    // Core Spec (1.50x): 1600 * 1.5 = 2400; discrepancy upgrade hazard (+20%): 2400 * 1.2 = 2880
    const specPlain = mkAccepted({ targets: ["SPC-wots-c"], finding_type: "math" });
    expect(specPlain.find((e) => e.event === "finding-accepted")?.centipoints).toBe(2400);
    expect(specPlain.find((e) => e.event === "review-matched")?.centipoints).toBe(450);

    const specDiscrepancy = mkAccepted({ targets: ["SPC-wots-c"], finding_type: "discrepancy" });
    expect(specDiscrepancy.find((e) => e.event === "finding-accepted")?.centipoints).toBe(2880);

    // Core Node P2P/propagation (1.35x * 1.20 upgrade hazard = 1.62x -> 1600 * 1.62 = 2592)
    const coreP2p = mkAccepted({
      targets: ["COD-net-node-p2p-relay"],
      links: [],
      pins: [{ pin: "PIN-R1-net-node", path: "src/net_processing.cpp", blob: BLOB }],
    });
    expect(coreP2p.find((e) => e.event === "finding-accepted")?.centipoints).toBe(2592);
    expect(coreP2p.find((e) => e.event === "review-matched")?.centipoints).toBe(405);

    // Core Libraries (1.10x): impl-bug on non-state file -> 1600 * 1.1 = 1760; state-counter file (+20%) -> 2112
    const coreLibPlain = mkAccepted({ targets: ["COD-net-wallet-verify"], links: [] });
    expect(coreLibPlain.find((e) => e.event === "finding-accepted")?.centipoints).toBe(1760);
    const coreLibState = mkAccepted({ targets: ["COD-net-wallet-state"], links: [] });
    expect(coreLibState.find((e) => e.event === "finding-accepted")?.centipoints).toBe(2112);

    // External Ecosystem (0.75x): 1600 * 0.75 = 1200; Inventory-only (0.35x): 1600 * 0.35 = 560
    const aux = mkAccepted({ targets: ["COD-flockroot-verify"], links: [] });
    expect(aux.find((e) => e.event === "finding-accepted")?.centipoints).toBe(1200);
    const inv = mkAccepted({ targets: ["PIN-R1-net-explorer"], links: [] });
    expect(inv.find((e) => e.event === "finding-accepted")?.centipoints).toBe(560);
  });

  it("penalizes wrong finding reviews, boosts fact-checkers overturning false approvals (zero-sum bounded), and haircuts gross severity inflation", () => {
    // Contested refutation on Core Spec medium claim: 1 false "valid" rubber-stamp (reviewer 2), 3 refuters (3, 4, 5)
    // Designated invalid by auto-review (decides refuted) so we test contested refutation with a rubber-stamper present.
    const fRef = findingData("FND-000201", { claimed_severity: "medium", targets: ["SPC-fxmss"] });
    const bRef = bundle(fRef, [
      reviewRec("FND-000201", 2, "valid", "medium"),
      reviewRec("FND-000201", 3, "invalid", "medium"),
      reviewRec("FND-000201", 4, "invalid", "medium"),
    ]);
    const cRef = ctx({}, {
      designation: () => ({ object: "FND-000201", verdict: "invalid", severity: null, duplicate_of: null, effect: "decides", confirmed: true, at: "2026-12-06T00:00:00Z" }),
    });
    const outRef = findingPoints(bRef, deriveFinding(bRef, cRef), pp, { ctx: cRef });
    // Finder loses -1000; rubber-stamper 2 loses -250; total penalty = -1250.
    // Core 1.5x perRefuter = 675 (2 * 675 = 1350) + overturnBonus (375) = 1725 -> bounded strictly to 1250 (625 each to refuters 3 & 4)!
    expect(outRef.find((e) => e.person === 1 && e.event === "finding-refuted")?.centipoints).toBe(-1000);
    expect(outRef.find((e) => e.person === 2 && e.event === "review-mismatched")?.centipoints).toBe(-250);
    expect(outRef.filter((e) => e.event === "refutation-correct").map((e) => [e.person, e.centipoints])).toEqual([
      [3, 625],
      [4, 625],
    ]);
    expect(outRef.reduce((s, e) => s + e.centipoints, 0)).toBeLessThanOrEqual(0);

    // Accepted finding wherefinder overclaimed `high` on an `informational` nit, reviewer 2 calibrated to `informational` (`valid-narrower`), and reviewer 5 falsely voted `invalid`
    const fOver = findingData("FND-000202", { claimed_severity: "high", finding_type: "docs", targets: ["SPC-fxmss"] });
    const bOver = bundle(fOver, [
      reviewRec("FND-000202", 2, "valid-narrower", "informational"),
      reviewRec("FND-000202", 3, "valid", "informational"),
      reviewRec("FND-000202", 5, "invalid", "informational"),
    ]);
    const cAcc = ctx({}, {
      designation: () => ({ object: "FND-000202", verdict: "valid", severity: "informational", duplicate_of: null, effect: "decides", confirmed: true, at: "2026-12-06T00:00:00Z" }),
    });
    const outOver = findingPoints(bOver, deriveFinding(bOver, cAcc), pp, { ctx: cAcc });
    // Base informational on Core 1.5x = 75; with 0.75 overclaim haircut = roundHalfEven(50 * 1.5 * 0.75) = roundHalfEven(56.25) = 56
    expect(outOver.find((e) => e.person === 1 && e.event === "finding-accepted")?.centipoints).toBe(56);
    // Calibrated reviewer 2 gets base review (roundHalfEven(75 * 1.5) = 112) + calibration bonus (roundHalfEven(75 * 1.5) = 112) = 224!
    expect(outOver.find((e) => e.person === 2 && e.event === "review-matched")?.centipoints).toBe(224);
    // Wrong refuter 5 gets review_mismatched_refute.informational = -40
    expect(outOver.find((e) => e.person === 5 && e.event === "review-mismatched")?.centipoints).toBe(-40);
  });

  it("decays repeated null results on the same target, enforces null_result_daily_cap, penalizes rejected claims, and boosts fact-checkers", () => {
    // 10 null results on the same Core target SPC-fxmss (1.5x) on one UTC day by author 1:
    // #1..3: 40 * 1.5 = 60 each (180)
    // #4..8: 25 * 1.5 = 38 each (190; cumulative 370)
    // #9..10: 10 * 1.5 = 15 each (30; cumulative 400 < 600 daily cap)
    const sameTarget = Array.from({ length: 10 }, (_, i) =>
      grv(`GRV-0001${String(i).padStart(2, "0")}`, { authors: [1], targets: ["SPC-fxmss"], created: "2026-12-10" }),
    );
    // Plus 6 frontier null results on distinct Core targets on the same day (6 * 60 = 360 -> hits 600 daily cap at 600!)
    const freshTargets = Array.from({ length: 6 }, (_, i) =>
      grv(`GRV-0002${String(i).padStart(2, "0")}`, { authors: [1], targets: [`SPC-fresh-${i}`], created: "2026-12-10" }),
    );
    // Plus 1 false null result by author 7 that fact-checkers 8 & 9 refute (while rubber-stamper 10 voted valid)!
    const badGrv = grv("GRV-000999", { authors: [7], targets: ["SPC-fxmss"], created: "2026-12-10" });
    const repo = emptyRepo({
      graveyard: [...sameTarget, ...freshTargets, badGrv],
      reviews: [
        objReview("GRV-000999", 8, "invalid"),
        objReview("GRV-000999", 9, "not-reproducible"),
        objReview("GRV-000999", 10, "valid"),
      ],
    });
    const drafts = objectPoints(repo, ctx(), pp);

    const a1Nulls = drafts.filter((d) => d.person === 1 && d.event === "null-result-accepted");
    expect(a1Nulls.slice(0, 3).map((d) => d.centipoints)).toEqual([60, 60, 60]);
    expect(a1Nulls.slice(3, 8).map((d) => d.centipoints)).toEqual([38, 38, 38, 38, 38]);
    expect(a1Nulls.slice(8, 10).map((d) => d.centipoints)).toEqual([15, 15]);
    expect(a1Nulls.reduce((s, d) => s + d.centipoints, 0)).toBe(600); // capped at null_result_daily_cap

    // Rejected GRV-000999: author 7 gets -150 object-rejected; rubber-stamper 10 gets -50 object-review-mismatched;
    // fact-checkers 8 & 9 each get 150 * 1.5 = 225 object-review-matched!
    expect(drafts.find((d) => d.person === 7 && d.event === OBJECT_REJECTED_EVENT)?.centipoints).toBe(-150);
    expect(drafts.find((d) => d.person === 10 && d.event === OBJECT_REVIEW_MISMATCHED_EVENT)?.centipoints).toBe(-50);
    expect(
      drafts
        .filter((d) => d.subject === "GRV-000999" && d.event === OBJECT_REVIEW_MATCHED_EVENT)
        .map((d) => [d.person, d.centipoints]),
    ).toEqual([
      [8, 225],
      [9, 225],
    ]);
  });

  it("awards cross-stratum breadth milestones only on substantive accepted outputs across multiple strata", () => {
    const nProto = spcRec("s1", { authors: [1] });
    const nCons = rec("graph/code/COD-net-node-p2mr-a.md", common("COD-net-node-p2mr-a", "code-location", { authors: [1] }) as unknown as CommonFrontMatter);
    const nNode = rec("graph/code/COD-net-node-p2p-a.md", common("COD-net-node-p2p-a", "code-location", { authors: [1] }) as unknown as CommonFrontMatter);
    const nAux = rec("graph/code/COD-flockroot-a.md", common("COD-flockroot-a", "code-location", { authors: [1] }) as unknown as CommonFrontMatter);
    const nodes = [nProto, nCons, nNode, nAux];
    const reviews = nodes.flatMap((n) => [objReview(String(n.data.id), 8), objReview(String(n.data.id), 9)]);
    const drafts = objectPoints(emptyRepo({ nodes, reviews }), ctx(), pp);
    const breadth = drafts.filter((d) => d.event === BREADTH_BONUS_EVENT);
    expect(breadth.map((d) => [d.subject, d.centipoints])).toEqual([
      ["BREADTH-2-STRATA", 300],
      ["BREADTH-3-STRATA", 600],
      ["BREADTH-4-STRATA", 900],
    ]);
  });

  it("weights replenishment area selection and active-window promotions toward Core strata", () => {
    const r = emptyRepo({
      pins: [
        pinRec("bip", { id: "PIN-R1-bip", key: "bip", baseline: "R1" }),
        pinRec("net-node", { id: "PIN-R1-net-node", key: "net-node", baseline: "R1" }),
        pinRec("impl-flockroot", { id: "PIN-R1-impl-flockroot", key: "impl-flockroot", baseline: "R1" }),
      ],
      nodes: [
        spcRec("proto", { pins: [{ pin: "PIN-R1-bip", path: "SHRINCS.md", blob: BLOB, lines: "1-50" }] }),
        rec("graph/code/COD-net-node-p2p-a.md", common("COD-net-node-p2p-a", "code-location", {
          pins: [{ pin: "PIN-R1-net-node", path: "src/net_processing.cpp", blob: BLOB, lines: "1-50" }],
        }) as unknown as CommonFrontMatter),
        ...Array.from({ length: 10 }, (_, i) =>
          rec(`graph/code/COD-flockroot-f${i}.md`, common(`COD-flockroot-f${i}`, "code-location", {
            pins: [{ pin: "PIN-R1-impl-flockroot", path: `src/f${i}.rs`, blob: BLOB, lines: "1-50" }],
          }) as unknown as CommonFrontMatter),
        ),
      ],
    });
    const ranked = rankAreas(r, [], { policy });
    // With random = 0.60, cumulative weights (25 proto, 30 node, 20 aux -> total 75; 0.60 * 75 = 45 falls in core-node [25, 55))!
    const picked = pickArea(ranked, new Set(), 12, () => 0.6, { "core-protocol": 25, "core-consensus": 25, "core-node": 30, "auxiliary-apps": 20 });
    expect(picked?.id).toBe("COD-net-node-p2p-a");

    // Window promotion: despite 10 auxiliary areas vs 1 core-protocol & 1 core-node area, promoting 4 tasks picks Core tasks in proportion instead of 3 auxiliary tasks.
    const cands = [
      { id: "T-proto-1", priority: 50, since: "2026-12-01T00:00:00Z", area: "SPC-proto" },
      { id: "T-proto-2", priority: 50, since: "2026-12-01T00:01:00Z", area: "SPC-proto" },
      { id: "T-node-1", priority: 50, since: "2026-12-01T00:00:00Z", area: "COD-net-node-p2p-a" },
      { id: "T-node-2", priority: 50, since: "2026-12-01T00:01:00Z", area: "COD-net-node-p2p-a" },
      ...Array.from({ length: 10 }, (_, i) => ({
        id: `T-aux-${i}`,
        priority: 50,
        since: "2026-12-01T00:00:00Z",
        area: `COD-flockroot-f${i}`,
      })),
    ];
    const promoted = pickPromotions(cands, 5, new Map(), {
      stratumWeights: { "core-protocol": 25, "core-consensus": 25, "core-node": 30, "auxiliary-apps": 20 },
      strataPolicy: policy.strata,
    });
    expect(promoted.filter((id) => id.startsWith("T-proto-") || id.startsWith("T-node-")).length).toBe(4);
    expect(promoted.filter((id) => id.startsWith("T-aux-")).length).toBe(1);
  });
});
