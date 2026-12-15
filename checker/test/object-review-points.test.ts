// Matched object reviews (policy/points.yaml `review_matched_object`, owner decision 2026-12-12). Pure rule tests.
import { describe, expect, it } from "vitest";
import type { Designation } from "../src/auto-review.ts";
import type { CommonFrontMatter, GraveyardFrontMatter, RecordFile, ReviewFrontMatter } from "../src/model.ts";
import { OBJECT_POINT_EVENTS, OBJECT_REVIEW_MATCHED_EVENT, matchedObjectReviews, objectPoints, type PointsPolicy } from "../src/points.ts";
import { common, conRec, ctx, emptyRepo, policy, rec, reviewRec } from "./fixtures.ts";

const realPp = policy.points as unknown as PointsPolicy;
// Mechanism fixture isolates base review_matched_object (25 cp); points-8 refute bounties are tested in points-overhaul.test.ts.
const pp: PointsPolicy = {
  ...realPp,
  mission_multipliers: undefined,
  review_matched_object_refute: undefined,
  review_matched_deliverable_refute: undefined,
  null_result_target_decay: undefined,
  pair_cap_per_30d: Number.MAX_SAFE_INTEGER,
};
const CP = 25;
const reviewsOnly = (xs: { person: number; event: string; subject: string; centipoints: number }[]) =>
  xs.filter((x) => x.event === OBJECT_REVIEW_MATCHED_EVENT).map((x) => [x.person, x.subject, x.centipoints]);

let seq = 0;
const objReview = (subject: string, reviewer: number, verdict: "valid" | "valid-narrower" | "invalid" | "not-reproducible" | "needs-info" = "valid", extra: Partial<ReviewFrontMatter> = {}): RecordFile<ReviewFrontMatter> => {
  const r = reviewRec(subject, reviewer, verdict as never).data;
  const id = `REV-8${String(++seq).padStart(5, "0")}`;
  return rec(`reviews/${id}.md`, { ...r, id, subject, created: "2026-12-01", updated: "2026-12-01", ...extra } as ReviewFrontMatter);
};
const grv = (id: string, kind: string, extra: Record<string, unknown> = {}) =>
  rec(`graveyard/${id}.md`, { ...common(id, "graveyard", extra), kind, subject: "TASK-000001", reason_code: "other", what_was_tried: "x", where_it_broke: "y" } as unknown as GraveyardFrontMatter);
const valid = (at: string): Designation => ({ object: "", verdict: "valid", severity: null, duplicate_of: null, effect: "decides", confirmed: false, at });

describe("matched object reviews (review_matched_object)", () => {
  it("the policy pays 0.25 point on routine accepted objects and 1.50 points base when refuting a rejected object", () => {
    expect(realPp.review_matched_object).toBe(CP);
    expect(realPp.review_matched_object_refute).toBe(150);
    expect(OBJECT_POINT_EVENTS).toContain(OBJECT_REVIEW_MATCHED_EVENT);
  });
  it("pays each reviewer whose verdict agrees with an accepted object, and nothing while it is undecided", () => {
    const n = conRec("a");
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [n], reviews: [objReview("CON-a", 8)] }), ctx(), pp))).toEqual([]);
    const reviews = [objReview("CON-a", 8), objReview("CON-a", 9, "valid-narrower"), objReview("CON-a", 10, "invalid"), objReview("CON-a", 11, "needs-info")];
    const out = objectPoints(emptyRepo({ nodes: [n], reviews }), ctx(), pp);
    expect(reviewsOnly(out)).toEqual([[8, "CON-a", CP], [9, "CON-a", CP]]);
    // The entry names the review record and the policy version; the author's graph points are unchanged.
    expect(out.find((e) => e.person === 8)).toMatchObject({ note: reviews[0]!.data.id, policy_version: pp.version });
    expect(out.filter((e) => e.event === "graph-accepted").map((e) => [e.person, e.centipoints])).toEqual([[1, pp.graph_node]]);
  });
  it("pays the refuting reviewers of a rejected object, not the supporting one", () => {
    const reviews = [objReview("CON-a", 8, "invalid"), objReview("CON-a", 9, "not-reproducible"), objReview("CON-a", 10)];
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [conRec("a")], reviews }), ctx(), pp))).toEqual([[8, "CON-a", CP], [9, "CON-a", CP]]);
  });
  it("pays a matching review of an object accepted by the automatic designation (ADR 0035)", () => {
    const c = ctx({}, { designation: (id) => (id === "CON-a" ? valid("2026-12-11T07:00:00.000Z") : undefined) });
    const repo = emptyRepo({ nodes: [conRec("a"), conRec("b")], reviews: [objReview("CON-a", 8), objReview("CON-b", 8)] });
    expect(reviewsOnly(objectPoints(repo, c, pp))).toEqual([[8, "CON-a", CP]]);
  });
  it("pays one entry per reviewer and object, whatever the number of matching review records", () => {
    const reviews = [objReview("CON-a", 8), objReview("CON-a", 8, "valid-narrower"), objReview("CON-a", 9), objReview("CON-b", 8), objReview("CON-b", 9)];
    const m = matchedObjectReviews(emptyRepo({ nodes: [conRec("a"), conRec("b")], reviews }), ctx());
    expect(m.map((x) => [x.reviewer, x.subject])).toEqual([[8, "CON-a"], [9, "CON-a"], [8, "CON-b"], [9, "CON-b"]]);
    expect(m[0]?.review).toBe(reviews[0]!.data.id); // the earliest record
  });
  it("never pays an author or co-author for reviewing their own object, and pays no proof statement check", () => {
    const own = conRec("a", { authors: [1, 2] });
    const proof = rec("proofs/PRF-000001.md", common("PRF-000001", "proof") as unknown as CommonFrontMatter);
    const reviews = [objReview("CON-a", 1), objReview("CON-a", 2), objReview("CON-a", 8), objReview("CON-a", 9), objReview("PRF-000001", 8), objReview("PRF-000001", 9)];
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [own, proof], reviews }), ctx(), pp))).toEqual([[8, "CON-a", CP], [9, "CON-a", CP]]);
  });
  it("pays nothing for a deprecated object, for one with both thresholds met, or when the policy has no amount", () => {
    const reviews = [objReview("CON-a", 8), objReview("CON-a", 9)];
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [conRec("a", { deprecated: true })], reviews }), ctx(), pp))).toEqual([]);
    const both = [...reviews, objReview("CON-a", 10, "invalid"), objReview("CON-a", 11, "invalid")];
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [conRec("a")], reviews: both }), ctx(), pp))).toEqual([]);
    const { review_matched_object: _, ...without } = pp;
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [conRec("a")], reviews }), ctx(), without))).toEqual([]);
    expect(reviewsOnly(objectPoints(emptyRepo({ nodes: [conRec("a")], reviews }), ctx(), { ...pp, review_matched_object: 0 }))).toEqual([]);
  });
  it("is a pure function of its inputs: record order does not change the result", () => {
    const nodes = Array.from({ length: 6 }, (_, i) => conRec(`n${i}`));
    const reviews = nodes.flatMap((n) => [objReview(n.data.id, 8), objReview(n.data.id, 9), objReview(n.data.id, 10, "invalid")]);
    const a = objectPoints(emptyRepo({ nodes, reviews }), ctx(), pp);
    const b = objectPoints(emptyRepo({ nodes: [...nodes].reverse(), reviews: [...reviews].reverse() }), ctx(), pp);
    expect(reviewsOnly(b)).toEqual(reviewsOnly(a));
    expect(reviewsOnly(a)).toHaveLength(12);
  });

  describe("graveyard records (owner decision 2026-12-12, \"Yes, pay them\")", () => {
    it("pays a matching review of an accepted null result or failed refutation, like a node", () => {
      const nul = grv("GRV-000001", "null-result");
      const fr = grv("GRV-000002", "failed-refutation", { authors: [1, 2] });
      const reviews = [objReview("GRV-000001", 8), objReview("GRV-000001", 9, "valid-narrower"), objReview("GRV-000002", 8), objReview("GRV-000002", 9), objReview("GRV-000002", 2)];
      const out = objectPoints(emptyRepo({ graveyard: [nul, fr], reviews }), ctx(), pp);
      // The co-author's own review is never paid; the records' authors keep their deliverable points.
      expect(reviewsOnly(out)).toEqual([[8, "GRV-000001", CP], [9, "GRV-000001", CP], [8, "GRV-000002", CP], [9, "GRV-000002", CP]]);
      expect(out.filter((e) => e.event === "null-result-accepted").map((e) => [e.person, e.centipoints])).toEqual([[1, pp.null_result_accepted]]);
    });
    it("pays the refuting reviewers of a rejected record, and nothing while it is undecided", () => {
      const reviews = [objReview("GRV-000001", 8, "invalid"), objReview("GRV-000001", 9, "not-reproducible"), objReview("GRV-000001", 10)];
      expect(reviewsOnly(objectPoints(emptyRepo({ graveyard: [grv("GRV-000001", "null-result")], reviews }), ctx(), pp))).toEqual([[8, "GRV-000001", CP], [9, "GRV-000001", CP]]);
      // Undecided failed-refutation (1 supporting review) or disputed null-result (1 invalid review) pays nothing.
      expect(reviewsOnly(objectPoints(emptyRepo({ graveyard: [grv("GRV-000002", "failed-refutation")], reviews: [objReview("GRV-000002", 8)] }), ctx(), pp))).toEqual([]);
      expect(reviewsOnly(objectPoints(emptyRepo({ graveyard: [grv("GRV-000001", "null-result")], reviews: [objReview("GRV-000001", 8, "invalid")] }), ctx(), pp))).toEqual([]);
      // When null_result_object_reviews_required > 0, a single supporting review leaves a null-result undecided.
      const base = ctx();
      const req2 = { ...base, policy: { ...base.policy, quorum: { ...base.policy.quorum, deliverables: { ...base.policy.quorum.deliverables, null_result_object_reviews_required: 2 } } } };
      expect(reviewsOnly(objectPoints(emptyRepo({ graveyard: [grv("GRV-000001", "null-result")], reviews: [objReview("GRV-000001", 8)] }), req2, pp))).toEqual([]);
      // When null_result_object_reviews_required is 0, an undisputed null-result is auto-accepted so a matching valid review still pays (#3786, #3980).
      expect(reviewsOnly(objectPoints(emptyRepo({ graveyard: [grv("GRV-000001", "null-result")], reviews: [objReview("GRV-000001", 8)] }), ctx(), pp))).toEqual([[8, "GRV-000001", CP]]);
    });
    it("pays a matching review of a record accepted by the automatic designation (ADR 0035)", () => {
      const c = ctx({}, { designation: (id) => (id === "GRV-000001" || id === "GRV-000002" ? valid("2026-12-11T07:00:00.000Z") : undefined) });
      expect(reviewsOnly(objectPoints(emptyRepo({ graveyard: [grv("GRV-000001", "null-result"), grv("GRV-000002", "failed-refutation")], reviews: [objReview("GRV-000001", 8), objReview("GRV-000002", 8)] }), c, pp))).toEqual([[8, "GRV-000001", CP], [8, "GRV-000002", CP]]);
    });
    it("pays nothing for other graveyard kinds or a deprecated record", () => {
      const reviews = [objReview("GRV-000003", 8), objReview("GRV-000003", 9), objReview("GRV-000004", 8), objReview("GRV-000004", 9)];
      const repo = emptyRepo({ graveyard: [grv("GRV-000003", "abandoned-approach"), grv("GRV-000004", "null-result", { deprecated: true })], reviews });
      expect(matchedObjectReviews(repo, ctx())).toEqual([]);
    });
  });
});
