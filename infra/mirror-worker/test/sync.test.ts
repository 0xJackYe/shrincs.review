import { describe, expect, it } from "vitest";
import type { MirrorsConfig } from "../../../checker/src/mirrors.ts";
import { runMirrorSyncCycle, type MirrorGitHubAdapter } from "../src/sync.ts";

const CFG: MirrorsConfig = {
  version: 1,
  mirror_org: "shrincsnet",
  defaults: {
    sync_mode: "pin",
    publish_states: ["accepted"],
    issue_fallback: true,
    draft_repro_prs: true,
    auto_second_look_on: ["invalid", "intended-behavior"],
    patch_writer: { enabled: true, max_files: 12, max_changed_lines: 400 },
  },
  mirrors: [
    {
      key: "libshrincs",
      pin_key: "libshrincs",
      source_repo: "SHRINCS/libshrincs",
      mirror_repo: "shrincsnet/review-libshrincs",
      enabled: true,
      upstream_maintainers: [],
      trusted_reviewers: [],
    },
  ],
};

describe("mirror-worker clean sync & F5/jargon-gated publisher", () => {
  it("syncs pinned base branch, ensures labels + welcome issue, publishes Issue and Fix PR, skips duplicates, and blocks jargon", async () => {
    const openedIssues: Array<{ title: string; body: string }> = [];
    const openedPrs: Array<{ title: string; branch: string; draft: boolean }> = [];
    const apiEvents: unknown[] = [];

    const github: MirrorGitHubAdapter = {
      syncCleanBaseBranch: async ({ targetCommit }) => ({ syncedCommit: targetCommit, updated: true }),
      ensureLabels: async () => {},
      ensureWelcomeIssue: async () => ({ number: 1, created: true }),
      listPublishedFindingIds: async () =>
        new Map([["FND-000001", { number: 2, url: "https://github.com/shrincsnet/review-libshrincs/issues/2", kind: "issue" }]]),
      openIssue: async (_repo, title, body) => {
        openedIssues.push({ title, body });
        return { number: 3, url: "https://github.com/shrincsnet/review-libshrincs/issues/3" };
      },
      openPullRequest: async ({ title, headBranch, draft }) => {
        openedPrs.push({ title, branch: headBranch, draft });
        return { number: 4, url: "https://github.com/shrincsnet/review-libshrincs/pull/4" };
      },
    };

    const res = await runMirrorSyncCycle(
      {
        config: CFG,
        pinsByKey: new Map([
          [
            "libshrincs",
            {
              pinKey: "libshrincs",
              sourceRepo: "SHRINCS/libshrincs",
              branch: "main",
              commit: "e33b4a62a686330f68b043e1c75ff70deeb8db71",
            },
          ],
        ]),
        acceptedFindings: [
          {
            findingId: "FND-000001",
            pinKey: "libshrincs",
            title: "Already published finding",
            severity: "low",
            findingType: "docs",
            summary: "Already mirrored",
            supportingReviews: 2,
          },
          {
            findingId: "FND-000002",
            pinKey: "libshrincs",
            title: "Header length mismatch",
            severity: "high",
            findingType: "impl-bug",
            summary: "Rejects valid roots (see @upstream and https://github.com/SHRINCS/libshrincs/issues/5).",
            supportingReviews: 3,
          },
          {
            findingId: "FND-000003",
            pinKey: "libshrincs",
            title: "Off-by-one padding check",
            severity: "medium",
            findingType: "impl-bug",
            summary: "Allows one extra zero byte in padding verification.",
            supportingReviews: 2,
            fixBranch: "shrincs/fix-fnd-000003",
          },
          {
            findingId: "FND-000004",
            pinKey: "libshrincs",
            title: "Blocked by internal jargon",
            severity: "low",
            findingType: "docs",
            summary: "Mentions REQ-1301 and 500 centipoints directly.",
            supportingReviews: 2,
          },
        ],
        siteOrigin: "https://shrincs.review",
        apiBase: "http://10.42.1.10:8080",
        internalHmacSecret: "test-secret",
      },
      {
        github,
        fetch: (async (_url, init) => {
          apiEvents.push(JSON.parse(String(init?.body ?? "{}")));
          return new Response(JSON.stringify({ ok: true }), { status: 200 });
        }) as typeof fetch,
      },
    );

    expect(res.mirrorsProcessed).toBe(1);
    expect(res.baseBranchesUpdated).toBe(1);
    expect(res.skippedExisting).toBe(1);
    expect(res.published).toHaveLength(2);
    expect(openedIssues).toHaveLength(1);
    expect(openedIssues[0]!.body).toContain("`@upstream`");
    expect(openedPrs).toEqual([{ title: "Fix: Off-by-one padding check", branch: "shrincs/fix-fnd-000003", draft: false }]);
    expect(res.blockedByLint).toEqual([{ findingId: "FND-000004", rules: ["docs.jargon"] }]);
    expect(apiEvents).toHaveLength(2);
  });
});
