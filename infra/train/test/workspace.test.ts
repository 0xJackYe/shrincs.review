import { execFileSync } from "node:child_process";
import { existsSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import * as Effect from "effect/Effect";
import { afterAll, describe, expect, it } from "vitest";
import { materialize } from "../src/workspace.ts";

const root = mkdtempSync(join(tmpdir(), "train-workspace-"));
afterAll(() => rmSync(root, { recursive: true, force: true }));
const repo = join(root, "repo");
const deps = join(root, "deps");
mkdirSync(repo);
mkdirSync(join(deps, "node_modules/left"), { recursive: true });
const env = { ...process.env, GIT_AUTHOR_NAME: "t", GIT_AUTHOR_EMAIL: "t@e", GIT_COMMITTER_NAME: "t", GIT_COMMITTER_EMAIL: "t@e", GIT_CONFIG_NOSYSTEM: "1", HOME: root };
const sh = (...args: string[]) => execFileSync("git", ["-C", repo, ...args], { encoding: "utf8", env }).trim();

sh("init", "-q", "-b", "main");
// Larger than the pipe buffers, so both processes run at the same time.
const big = Buffer.alloc(8 * 1024 * 1024, "0123456789abcde\n");
writeFileSync(join(repo, "package.json"), "{}\n");
writeFileSync(join(repo, "big.txt"), big);
sh("add", "-A");
sh("commit", "-qm", "init");
const tip = sh("rev-parse", "HEAD");

const run = (commit: string, dir: string, childEnv: Record<string, string | undefined> = env) =>
  Effect.runPromise(materialize(repo, commit, dir, { dir: deps }, ["package.json"], childEnv).pipe(Effect.flip, Effect.catch(() => Effect.succeed(undefined))));

describe("materialize", () => {
  it("extracts the whole tree without .git and links node_modules", async () => {
    const dir = join(root, "ok");
    expect(await run(tip, dir)).toBeUndefined();
    expect(readFileSync(join(dir, "big.txt")).equals(big)).toBe(true);
    expect(existsSync(join(dir, ".git"))).toBe(false);
    expect(lstatSync(join(dir, "node_modules/left")).isSymbolicLink()).toBe(true);
  });

  it("fails with git's own error when the commit does not exist", async () => {
    const err = await run("0".repeat(40), join(root, "missing"));
    expect(err).toMatchObject({ operation: "git-archive" });
    expect(err?.detail).toContain("git archive exited 128");
  });

  /** A PATH with the real git and a tar replaced by `script`. */
  const withTar = (name: string, script: string) => {
    const bin = join(root, name);
    mkdirSync(bin);
    writeFileSync(join(bin, "tar"), `#!/bin/sh\n${script}\n`, { mode: 0o755 });
    return { ...env, PATH: `${bin}:${process.env.PATH}` };
  };

  it("reports tar, not git, when tar stops early", async () => {
    const err = await run(tip, join(root, "tar-fails"), withTar("bin-fail", "echo 'No space left on device' >&2; exit 2"));
    expect(err).toMatchObject({ operation: "tar" });
    expect(err?.detail).toContain("tar exited 2: No space left on device");
  });

  it("fails when git is cut off even though tar exits 0", async () => {
    const err = await run(tip, join(root, "cut-off"), withTar("bin-cut", "exit 0"));
    expect(err).toMatchObject({ operation: "git-archive" });
  });
});
