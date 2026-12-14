// Was a merge group built from the pull request's current head? (hygiene/queue-head.ts; issues 13838 and 13912:
// two pull requests were pushed to while queued and the queue merged the commits from before the pushes.)
import { describe, expect, it } from "vitest";
import type { GhPullFile, GitHubClient } from "../lib/github.ts";
import { MAX_BLOB_READS, queuedHead } from "../hygiene/queue-head.ts";

const GROUP = "a".repeat(40), PARENT = "b".repeat(40);
const OLD = "1".repeat(40), NEW = "2".repeat(40), OTHER = "3".repeat(40);
const file = (filename: string, status: string, sha: string | null = NEW, previous_filename?: string): GhPullFile =>
  ({ filename, status, sha, additions: 1, deletions: 0, changes: 1, ...(previous_filename ? { previous_filename } : {}) });

/** A client that answers the three reads the check makes. `tree` is what the group commit holds, by path. */
function client(built: GhPullFile[] | undefined, o: { parents?: string[]; tree?: Record<string, unknown> } = {}) {
  const reads: string[] = [];
  const gh = {
    repo: "example/repo",
    getCommitParents: async (sha: string) => (sha === GROUP ? o.parents ?? [PARENT] : []),
    compareCommits: async (base: string, head: string) => {
      expect([base, head]).toEqual([PARENT, GROUP]);
      return { status: "ahead", ahead_by: 1, behind_by: 0, commits: [], files: built };
    },
    request: async (_method: string, path: string, opt: { query?: { ref?: string } }) => {
      const p = decodeURIComponent(path.replace("/repos/example/repo/contents/", ""));
      reads.push(p);
      expect(opt.query?.ref).toBe(GROUP);
      const data = o.tree?.[p];
      return data === undefined ? { status: 404, data: null } : { status: 200, data };
    },
  } as unknown as GitHubClient;
  return { gh, reads };
}

describe("queuedHead", () => {
  const record = "graveyard/GRV-010772.md";

  it("is current when the group adds exactly the file the pull request adds", async () => {
    const { gh, reads } = client([file(record, "added")]);
    expect(await queuedHead(gh, GROUP, [file(record, "added")])).toBe("current");
    expect(reads).toEqual([]);
  });

  it("is changed when the group holds an older version of a file the pull request adds (PR 13174)", async () => {
    const { gh } = client([file(record, "added", OLD)]);
    expect(await queuedHead(gh, GROUP, [file(record, "added", NEW)])).toBe("changed");
  });

  it("is changed when the group changes a path the pull request no longer changes", async () => {
    const { gh } = client([file(record, "added"), file("graveyard/GRV-000001.md", "added", OLD)]);
    expect(await queuedHead(gh, GROUP, [file(record, "added")])).toBe("changed");
  });

  it("is changed when the group lacks a file a later push added", async () => {
    const extra = "findings/FND-000010/evidence/run.txt";
    const { gh, reads } = client([file(record, "added")]);
    expect(await queuedHead(gh, GROUP, [file(record, "added"), file(extra, "added", OTHER)])).toBe("changed");
    expect(reads).toEqual([extra]);
  });

  it("is current when main already holds the same file, and changed when it holds another one", async () => {
    const pr = [file(record, "added")];
    const same = client([], { tree: { [record]: { type: "file", path: record, sha: NEW } } });
    expect(await queuedHead(same.gh, GROUP, pr)).toBe("current");
    const other = client([], { tree: { [record]: { type: "file", path: record, sha: OLD } } });
    expect(await queuedHead(other.gh, GROUP, pr)).toBe("changed");
  });

  it("does not judge a file both sides modify: main may have changed it too", async () => {
    const { gh, reads } = client([file("docs/a.md", "modified", OTHER)]);
    expect(await queuedHead(gh, GROUP, [file("docs/a.md", "modified", NEW)])).toBe("current");
    expect(reads).toEqual([]);
  });

  it("knows a renamed file by both of its names", async () => {
    const { gh } = client([file("docs/old.md", "removed", OLD), file("docs/new.md", "added", NEW)]);
    expect(await queuedHead(gh, GROUP, [file("docs/new.md", "renamed", NEW, "docs/old.md")])).toBe("current");
  });

  it("is unknown, never changed, when it cannot tell", async () => {
    const pr = [file(record, "added")];
    expect(await queuedHead(client([file(record, "added", OLD)], { parents: [PARENT, OTHER] }).gh, GROUP, pr)).toBe("unknown");
    expect(await queuedHead(client(undefined).gh, GROUP, pr)).toBe("unknown");
    expect(await queuedHead(client(Array.from({ length: 300 }, (_, i) => file(`x/${i}.md`, "added"))).gh, GROUP, pr)).toBe("unknown");
    expect(await queuedHead(client([]).gh, "main", pr)).toBe("unknown");
    // A directory where the file should be, and more unlisted added files than it reads.
    expect(await queuedHead(client([], { tree: { [record]: [{ name: "x" }] } }).gh, GROUP, pr)).toBe("unknown");
    const many = Array.from({ length: MAX_BLOB_READS + 1 }, (_, i) => file(`graveyard/GRV-00000${i}.md`, "added"));
    const all = client([], { tree: Object.fromEntries(many.map((f) => [f.filename, { type: "file", path: f.filename, sha: NEW }])) });
    expect(await queuedHead(all.gh, GROUP, many)).toBe("unknown");
    expect(all.reads).toHaveLength(MAX_BLOB_READS);
  });
});
