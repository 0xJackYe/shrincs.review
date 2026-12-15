// Git plumbing on the bare mirror (ADR 5098). No working tree: merge commits are built with `merge-tree --write-tree`
// and `commit-tree`, so what is pushed is fixed before any check reads PR content.
import { execFile } from "node:child_process";

export interface GitResult {
  code: number;
  stdout: string;
  stderr: string;
}

export type Git = (args: readonly string[], opts?: { env?: Record<string, string>; input?: string; allowFail?: boolean }) => Promise<GitResult>;

/** `git -C <dir>` with a clean, prompt-free environment. Fails on a non-zero exit unless `allowFail`. */
export function gitIn(dir: string, baseEnv: Record<string, string | undefined> = process.env): Git {
  return (args, opts = {}) =>
    new Promise((resolve, reject) => {
      const env = { ...baseEnv, GIT_TERMINAL_PROMPT: "0", GIT_CONFIG_NOSYSTEM: "1", LC_ALL: "C", ...opts.env } as Record<string, string>;
      const child = execFile("git", ["-C", dir, ...args], { env, maxBuffer: 256 * 1024 * 1024, encoding: "utf8" }, (err, stdout, stderr) => {
        const code = err ? (typeof (err as { code?: unknown }).code === "number" ? (err as { code: number }).code : 1) : 0;
        if (code !== 0 && !opts.allowFail) reject(new Error(`git ${args[0]} failed (${code}): ${stderr.trim().slice(0, 500)}`));
        else resolve({ code, stdout, stderr });
      });
      if (opts.input !== undefined) child.stdin?.end(opts.input);
    });
}

export const OID = /^[0-9a-f]{40}$/;

export async function revParse(git: Git, rev: string): Promise<string> {
  const oid = (await git(["rev-parse", "--verify", "--quiet", `${rev}^{commit}`])).stdout.trim();
  if (!OID.test(oid)) throw new Error(`not a commit: ${rev}`);
  return oid;
}

/** Merged tree of `ours` and `theirs`, or null on a conflict (exit 1). */
export async function mergeTree(git: Git, ours: string, theirs: string): Promise<string | null> {
  const r = await git(["merge-tree", "--write-tree", "--no-messages", ours, theirs], { allowFail: true });
  if (r.code === 1) return null;
  if (r.code !== 0) throw new Error(`git merge-tree failed (${r.code}): ${r.stderr.trim().slice(0, 500)}`);
  const tree = r.stdout.split("\n")[0]?.trim() ?? "";
  if (!OID.test(tree)) throw new Error("git merge-tree: no tree");
  return tree;
}

export interface Identity {
  name: string;
  email: string;
  /** Fixed commit time (seconds since epoch), so a rebuilt batch has the same IDs. */
  when: number;
}

/** `who` commits; `author` (default: `who`) is credited as the author. Both carry `who.when` so rebuilds are identical. */
export async function commitTree(git: Git, tree: string, parents: readonly string[], message: string, who: Identity, author?: { name: string; email: string }): Promise<string> {
  const date = `${who.when} +0000`;
  const a = author ?? who;
  const env = { GIT_AUTHOR_NAME: a.name, GIT_AUTHOR_EMAIL: a.email, GIT_AUTHOR_DATE: date, GIT_COMMITTER_NAME: who.name, GIT_COMMITTER_EMAIL: who.email, GIT_COMMITTER_DATE: date };
  const r = await git(["commit-tree", tree, ...parents.flatMap((p) => ["-p", p]), "-F", "-"], { env, input: message });
  const oid = r.stdout.trim();
  if (!OID.test(oid)) throw new Error("git commit-tree: no commit");
  return oid;
}

export async function diffRaw(git: Git, from: string, to: string): Promise<string> {
  return (await git(["diff", "--raw", "-z", "--no-renames", from, to])).stdout;
}

export async function isAncestor(git: Git, a: string, b: string): Promise<boolean> {
  return (await git(["merge-base", "--is-ancestor", a, b], { allowFail: true })).code === 0;
}
