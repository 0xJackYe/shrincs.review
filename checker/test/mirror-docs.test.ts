import { describe, expect, it } from "vitest";
import {
  MIRROR_LABELS,
  extractMirrorFindingIds,
  lintMirrorText,
  mirrorLabelsForFinding,
  renderFeedbackAckComment,
  renderMirrorFindingPost,
  renderMirrorWelcomeIssue,
  sanitizeMirrorOutbound,
} from "../src/mirror-docs.ts";

describe("mirror-docs plain-English renderer & F5/jargon linter", () => {
  it("sanitizes @mentions, external owner/repo#N, and external GitHub issue/PR URLs without touching shrincsnet links", () => {
    const raw =
      "See @alice on SHRINCS/libshrincs#42 and https://github.com/SHRINCS/libshrincs/issues/42 or [PR 1](https://github.com/SHRINCS/libshrincs/pull/1). Keep https://github.com/shrincsnet/review-libshrincs/issues/5 clickable.";
    const clean = sanitizeMirrorOutbound(raw);
    expect(clean).toContain("`@alice`");
    expect(clean).toContain("`SHRINCS/libshrincs#42`");
    expect(clean).toContain("`https://github.com/SHRINCS/libshrincs/issues/42`");
    expect(clean).toContain("PR 1 (`https://github.com/SHRINCS/libshrincs/pull/1`)");
    expect(clean).toContain("https://github.com/shrincsnet/review-libshrincs/issues/5");
    expect(lintMirrorText(clean)).toEqual([]);
  });

  it("flags internal jargon and unsanitized F5 links", () => {
    const issues = lintMirrorText(
      "Per REQ-1301 (01 §5.11), @bob earns 500 centipoints via LSE-000123 and shrincs-gate on bitcoin/bitcoin#1.",
    );
    const rules = new Set(issues.map((i) => i.rule));
    expect(rules.has("f5.mention")).toBe(true);
    expect(rules.has("f5.cross-ref")).toBe(true);
    expect(rules.has("docs.jargon")).toBe(true);
  });

  it("renders a clean, jargon-free Welcome Issue and Finding Post that pass lintMirrorText", () => {
    const welcome = renderMirrorWelcomeIssue({
      sourceRepo: "SHRINCS/libshrincs",
      mirrorRepo: "shrincsnet/review-libshrincs",
      pinnedCommit: "e33b4a62a686330f68b043e1c75ff70deeb8db71",
      siteOrigin: "https://shrincs.review",
      pinKey: "libshrincs",
    });
    expect(lintMirrorText(welcome.title)).toEqual([]);
    expect(lintMirrorText(welcome.body)).toEqual([]);
    expect(welcome.body).toContain("Zero disruption to your working repository");

    const post = renderMirrorFindingPost({
      findingId: "FND-024664",
      title: "Buffer length mismatch when parsing signature header",
      severity: "high",
      findingType: "impl-bug",
      sourceRepo: "SHRINCS/libshrincs",
      pinnedCommit: "e33b4a62a686330f68b043e1c75ff70deeb8db71",
      siteOrigin: "https://shrincs.review",
      summary: "Parsing rejects valid 32-byte roots when trailing bytes are present (see @upstream and https://github.com/SHRINCS/libshrincs/issues/9).",
      theIssue: "The decoder checks total length instead of prefix length.",
      doesItMatter: "Valid signatures fail verification.",
      whatWouldFixIt: "Slice the exact header prefix before checking bounds.",
      supportingReviews: 3,
      kind: "issue",
    });
    expect(lintMirrorText(post.title)).toEqual([]);
    expect(lintMirrorText(post.body)).toEqual([]);
    expect(post.body).toContain("<!-- shrincs-finding-id: FND-024664 -->");
    expect(post.body).toContain("https://shrincs.review/findings/FND-024664/");
  });

  it("renders a polite feedback acknowledgement comment and defines standard labels", () => {
    const ack = renderFeedbackAckComment({
      findingId: "FND-024664",
      siteOrigin: "https://shrincs.review",
      classification: "intended-behavior",
      secondLookTask: "TASK-914001",
      authoritative: true,
    });
    expect(lintMirrorText(ack)).toEqual([]);
    expect(ack).toContain("TASK-914001");
    expect(MIRROR_LABELS.map((l) => l.name)).toContain("useful");
    expect(MIRROR_LABELS.map((l) => l.name)).toContain("not-useful");
    expect(MIRROR_LABELS.map((l) => l.name)).toContain("review-needed");
  });

  it("adds review-needed label when requested", () => {
    expect(
      mirrorLabelsForFinding({
        severity: "medium",
        findingType: "impl-bug",
        kind: "fix-pr",
        reviewNeeded: true,
      }),
    ).toEqual(["severity: medium", "type: bug", "proposal: code-fix", "review-needed"]);
  });

  it("extracts both singular and plural hyphenated finding IDs from HTML comment markers", () => {
    const body = [
      "Consolidated Draft PR covering multiple findings.",
      "<!-- shrincs-finding-id: FND-056694 -->",
      "<!-- shrincs-finding-ids: FND-056694, fnd-058254, FND-058198 -->",
    ].join("\n");
    expect(extractMirrorFindingIds(body)).toEqual(["FND-056694", "FND-058254", "FND-058198"]);
    expect(extractMirrorFindingIds("No markers here")).toEqual([]);
  });
});
