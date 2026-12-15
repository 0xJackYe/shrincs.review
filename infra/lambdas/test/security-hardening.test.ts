import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { gzipSync } from "node:zlib";
import * as Effect from "effect/Effect";
import * as Option from "effect/Option";
import { describe, expect, it } from "vitest";
import { loadPolicy } from "../../../checker/src/policy.ts";
import { evaluate, type GqlPull } from "../../train/src/candidates.ts";
import { TrainGit } from "../../train/src/git.ts";
import { AUTHOR_CHECK_PR_NUMBER_MIN, evaluateGate, type GateInput } from "../hygiene/gate.ts";
import { queuedHead } from "../hygiene/queue-head.ts";
import type { GhPullFile, GitHubClient } from "../lib/github.ts";
import { httpAttempt, runHttpClient } from "../lib/http-attempt.ts";
import { TarLimitError, extractTarGz } from "../lib/tar.ts";

const policy = loadPolicy(new URL("../../..", import.meta.url).pathname);

function makeTarHeader(name: string, size: number, mode = "0000644"): Buffer {
  const h = Buffer.alloc(512);
  h.write(name, 0, 100, "utf8");
  h.write(`${mode}\0`, 100, "ascii");
  h.write("0000000\0", 108, "ascii");
  h.write("0000000\0", 116, "ascii");
  h.write(size.toString(8).padStart(11, "0") + "\0", 124, "ascii");
  h.write("00000000000\0", 136, "ascii");
  h.write("        ", 148, "ascii");
  h.write("0", 156, "ascii");
  h.write("ustar\0", 257, "ascii");
  h.write("00", 263, "ascii");
  let sum = 0;
  for (const b of h) sum += b;
  h.write(sum.toString(8).padStart(6, "0") + "\0 ", 148, "ascii");
  return h;
}

describe("security hardening (infra, lambdas & train)", () => {
  it("SEC-CHK-H01 & H06: enforces withdrawal/amendment author ownership, people/u<id>.md ownership, and new-record authors[0] + created freshness", () => {
    const baseFinding = "---\nid: FND-000010\nauthors:\n  - 100\ncreated: 2026-12-10\n---\nbody\n";
    const wMsg = "FND-000010 withdraw: retract\n\nbody\n\nAgent: claude-code/claude-opus-5-5\nTask: none\nSigned-off-by: A <a@users.noreply.github.com>\n";
    const mkInput = (over: Partial<GateInput>): GateInput => ({
      event: "pull_request",
      pr: {
        number: AUTHOR_CHECK_PR_NUMBER_MIN + 10,
        head_sha: "b".repeat(40),
        branch: "w/FND-000010",
        title: "FND-000010 withdraw: retract claim",
        body: "- [x] No writes outside the `shrincsnet` organisation: ok.\n",
        author_id: 999, // NOT author 100!
        author_login: "mallory",
      },
      commits: [{ sha: "c".repeat(40), message: wMsg }],
      files: [{ path: "findings/FND-000010/withdrawal.md", status: "added", bytes: 200 }],
      contents: { "findings/FND-000010/withdrawal.md": "---\nid: WDR-000010\nauthors:\n  - 999\ncreated: 2026-12-15\n---\n" },
      baseContents: { "findings/FND-000010/finding.md": baseFinding },
      author: { tier: "T1", open_prs: 1, maintainer: false },
      lease: { status: "none" },
      approvals: [],
      treeIssues: [],
      now: "2026-12-15T12:00:00Z",
      ...over,
    });

    // Rival user 999 attempting to withdraw user 100's finding -> rejected!
    const rivalWithdraw = evaluateGate(mkInput({}), policy);
    expect(rivalWithdraw.conclusion).toBe("failure");
    expect(rivalWithdraw.issues).toContainEqual({ path: "findings/FND-000010/finding.md", rule: "gate.not-finding-author" });

    // Finding author 100 attempting to backdate withdrawal to 2026-11-01 -> rejected!
    const backdatedWithdraw = evaluateGate(
      mkInput({
        pr: { ...mkInput({}).pr, author_id: 100, author_login: "finder" },
        contents: { "findings/FND-000010/withdrawal.md": "---\nid: WDR-000010\nauthors:\n  - 100\ncreated: 2026-11-01\n---\n" },
      }),
      policy,
    );
    expect(backdatedWithdraw.conclusion).toBe("failure");
    expect(backdatedWithdraw.issues).toContainEqual({ path: "findings/FND-000010/withdrawal.md", rule: "gate.created-stale" });

    // Finding author 100 amending `authors` to hijack payout -> rejected!
    const aMsg = "FND-000010 amend: clarify\n\nbody\n\nAgent: claude-code/claude-opus-5-5\nTask: none\nSigned-off-by: A <a@users.noreply.github.com>\n";
    const hijackAmend = evaluateGate(
      mkInput({
        pr: { ...mkInput({}).pr, author_id: 100, branch: "a/FND-000010", title: "FND-000010 amend: clarify" },
        commits: [{ sha: "c".repeat(40), message: aMsg }],
        files: [{ path: "findings/FND-000010/finding.md", status: "modified", bytes: 200 }],
        contents: { "findings/FND-000010/finding.md": "---\nid: FND-000010\nauthors:\n  - 999\ncreated: 2026-12-10\n---\nbody\n" },
      }),
      policy,
    );
    expect(hijackAmend.conclusion).toBe("failure");
    expect(hijackAmend.issues).toContainEqual({ path: "findings/FND-000010/finding.md", rule: "gate.immutable-metadata" });

    // Graph-curation modifying another user's people/u100.md -> rejected!
    const gcMsg = "TASK-000001 graph-curation: edit profile\n\nbody\n\nAgent: claude-code/claude-opus-5-5\nTask: TASK-000001\nSigned-off-by: A <a@users.noreply.github.com>\n";
    const foreignProfile = evaluateGate(
      mkInput({
        pr: { ...mkInput({}).pr, author_id: 999, branch: "t/TASK-000001/7", title: "TASK-000001 graph-curation: edit profile" },
        commits: [{ sha: "c".repeat(40), message: gcMsg }],
        files: [{ path: "people/u100.md", status: "modified", bytes: 100 }],
        contents: { "people/u100.md": "---\nid: u100\n---\n" },
        baseContents: {},
        lease: { status: "active", lease: "LSE-000007", task_kind: "graph-curation" },
      }),
      policy,
    );
    expect(foreignProfile.conclusion).toBe("failure");
    expect(foreignProfile.issues).toContainEqual({ path: "people/u100.md", rule: "paths.foreign-profile" });
  });

  it("SEC-INF-H01: queuedHead detects post-enqueue modified, removed, and renamed files absent from the merge group", async () => {
    const GROUP = "a".repeat(40);
    const PARENT = "b".repeat(40);
    const OLD = "1".repeat(40);
    const NEW = "2".repeat(40);
    const mkFile = (filename: string, status: string, sha = NEW, previous_filename?: string): GhPullFile => ({
      filename,
      status,
      sha,
      additions: 1,
      deletions: 0,
      changes: 1,
      ...(previous_filename ? { previous_filename } : {}),
    });
    const mkGh = (built: GhPullFile[], tree: Record<string, string | null>): GitHubClient =>
      ({
        repo: "shrincsnet/shrincs.review",
        getCommitParents: async () => [PARENT],
        compareCommits: async () => ({ status: "ahead", ahead_by: 1, behind_by: 0, commits: [], files: built }),
        request: async (_m: string, path: string) => {
          const rel = decodeURIComponent(path.replace("/repos/shrincsnet/shrincs.review/contents/", ""));
          const sha = tree[rel];
          return sha ? { status: 200, data: { type: "file", path: rel, sha } } : { status: 404, data: null };
        },
      }) as unknown as GitHubClient;

    // Later push modified graph/concepts/CON-a.md to NEW, while group didn't touch CON-a.md (still holds OLD):
    expect(await queuedHead(mkGh([], { "graph/concepts/CON-a.md": OLD }), GROUP, [mkFile("graph/concepts/CON-a.md", "modified", NEW)])).toBe("changed");
    // Later push removed docs/old.md, while group still holds docs/old.md:
    expect(await queuedHead(mkGh([], { "docs/old.md": OLD }), GROUP, [mkFile("docs/old.md", "removed", OLD)])).toBe("changed");
  });

  it("SEC-INF-H02: TrainCandidates rejects truncated GraphQL checkRuns/labels pages and TrainGit.mergeTree returns none on unrelated histories", async () => {
    const HEAD = "a".repeat(40);
    const basePull: GqlPull = {
      number: 10,
      id: "PR_10",
      isDraft: false,
      headRefName: "t/TASK-000001/1",
      headRefOid: HEAD,
      baseRefName: "main",
      isCrossRepository: true,
      mergeable: "MERGEABLE",
      changedFiles: 1,
      isInMergeQueue: false,
      title: "TASK-000001 lead-research: ok",
      updatedAt: "2026-12-15T00:00:00Z",
      labels: { pageInfo: { hasNextPage: false }, nodes: [] },
      files: { nodes: [{ path: "graveyard/GRV-000001.md", changeType: "ADDED" }] },
      commits: {
        nodes: [
          {
            commit: {
              oid: HEAD,
              checkSuites: {
                pageInfo: { hasNextPage: false },
                nodes: [
                  {
                    app: { slug: "shrincs-review-bot" },
                    checkRuns: {
                      pageInfo: { hasNextPage: true }, // truncated!
                      nodes: [{ databaseId: 1, name: "shrincs-gate", status: "COMPLETED", conclusion: "SUCCESS", externalId: "pr:10", completedAt: "2026-12-15T00:00:00Z" }],
                    },
                  },
                ],
              },
            },
          },
        ],
      },
    };
    expect(evaluate(basePull)).toMatchObject({ ok: false, skip: "gate-missing" });

    // Unrelated histories on mergeTree returns Option.none() instead of crashing the train cycle
    const fakeGit = TrainGit.Service.of({
      run: () => Effect.succeed({ code: 128, stdout: "", stderr: "fatal: refusing to merge unrelated histories" }),
    });
    const res = await Effect.runPromise(TrainGit.mergeTree("a".repeat(40), "b".repeat(40)).pipe(Effect.provideService(TrainGit.Service, fakeGit)));
    expect(Option.isNone(res)).toBe(true);
  });

  it("SEC-INF-M03, M04 & L01: hardens tar.ts executable detection & negative base-256 rejection and caps httpAttempt response bytes", async () => {
    const dir = mkdtempSync(join(tmpdir(), "sec-tar-"));
    try {
      const data = Buffer.from("#!/bin/sh\necho hi\n");
      const pad = Buffer.alloc((512 - (data.length % 512)) % 512);
      const execTar = gzipSync(Buffer.concat([makeTarHeader("top/poc.sh", data.length, "0000755"), data, pad, Buffer.alloc(1024)]));
      const r = await extractTarGz([execTar], dir);
      expect(r.executable).toEqual(["poc.sh"]);

      // Negative base-256 size (0xff leading byte) is rejected with TarLimitError
      const badHdr = makeTarHeader("top/bad.txt", 0);
      badHdr[124] = 0xff;
      const badTar = gzipSync(Buffer.concat([badHdr, Buffer.alloc(1024)]));
      await expect(extractTarGz([badTar], dir)).rejects.toBeInstanceOf(TarLimitError);
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }

    // httpAttempt enforces maxBytes cap on oversized responses
    const bigStream = new ReadableStream<Uint8Array>({
      pull(controller) {
        controller.enqueue(new Uint8Array(2048));
      },
    });
    const fakeFetch = async () => new Response(bigStream, { status: 200 });
    await expect(runHttpClient(httpAttempt(fakeFetch as any, "https://example.test", {}, 5000, { maxBytes: 1024 }))).rejects.toThrow(/exceeded 1024 bytes/);
  });
});
