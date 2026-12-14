// Batch worktrees and dependencies (ADR 5098). A batch tree is extracted with `git archive` (no `.git`: the checker
// can never reach the mirror) and gets `node_modules` links into a cache keyed by main's lockfile and workspace
// manifests, installed once per change with `bun install --frozen-lockfile --ignore-scripts`, as ci.yml installs.
import { spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readdirSync, rmSync, symlinkSync, writeFileSync, renameSync } from "node:fs";
import { dirname, join } from "node:path";
import type { Git } from "./git.ts";

function run(argv: string[], cwd: string, env: Record<string, string | undefined>, input?: Buffer): Promise<void> {
  return new Promise((resolve, reject) => {
    const child = spawn(argv[0]!, argv.slice(1), { cwd, env: env as Record<string, string>, stdio: [input ? "pipe" : "ignore", "ignore", "pipe"] });
    let err = "";
    child.stderr!.on("data", (b: Buffer) => { err = (err + b.toString()).slice(-4000); });
    child.on("error", reject);
    child.on("close", (code) => (code === 0 ? resolve() : reject(new Error(`${argv[0]} exited ${code}: ${err.trim().slice(-500)}`))));
    if (input) child.stdin!.end(input);
  });
}

/** The manifests `bun install` reads: root package.json and bun.lock, plus each workspace's package.json. */
export async function manifestPaths(git: Git, tip: string): Promise<string[]> {
  const root = JSON.parse((await git(["show", `${tip}:package.json`])).stdout) as { workspaces?: string[] };
  const ws = (root.workspaces ?? []).filter((w) => /^[A-Za-z0-9._/-]+$/.test(w) && !w.includes(".."));
  return ["package.json", "bun.lock", ...ws.map((w) => `${w}/package.json`)];
}

export async function depsKey(git: Git, tip: string): Promise<{ key: string; files: Map<string, string> }> {
  const h = createHash("sha256");
  const files = new Map<string, string>();
  for (const p of await manifestPaths(git, tip)) {
    const text = (await git(["show", `${tip}:${p}`])).stdout;
    files.set(p, text);
    h.update(`${p}\0${text.length}\0${text}\0`);
  }
  return { key: h.digest("hex").slice(0, 32), files };
}

/** `<depsRoot>/<key>` with node_modules installed (once per key). Network: the npm registry through the proxy. */
export async function ensureDeps(git: Git, tip: string, depsRoot: string, env: Record<string, string | undefined>): Promise<{ dir: string; key: string; installed: boolean }> {
  const { key, files } = await depsKey(git, tip);
  const dir = join(depsRoot, key);
  if (existsSync(join(dir, ".complete"))) return { dir, key, installed: false };
  const tmp = `${dir}.tmp-${process.pid}`;
  rmSync(tmp, { recursive: true, force: true });
  for (const [p, text] of files) {
    mkdirSync(dirname(join(tmp, p)), { recursive: true });
    writeFileSync(join(tmp, p), text);
  }
  await run(["bun", "install", "--frozen-lockfile", "--ignore-scripts"], tmp, env);
  writeFileSync(join(tmp, ".complete"), new Date().toISOString());
  rmSync(dir, { recursive: true, force: true });
  renameSync(tmp, dir);
  return { dir, key, installed: true };
}

/** Extract `tip` into `dir` and link every node_modules the deps install produced. */
export async function materialize(mirrorDir: string, tip: string, dir: string, deps: { dir: string }, manifests: readonly string[], env: Record<string, string | undefined>): Promise<void> {
  rmSync(dir, { recursive: true, force: true });
  mkdirSync(dir, { recursive: true });
  const archive = await new Promise<Buffer>((resolve, reject) => {
    const chunks: Buffer[] = [];
    const child = spawn("git", ["-C", mirrorDir, "archive", "--format=tar", tip], { env: env as Record<string, string>, stdio: ["ignore", "pipe", "pipe"] });
    child.stdout.on("data", (b: Buffer) => chunks.push(b));
    child.on("error", reject);
    child.on("close", (code) => (code === 0 ? resolve(Buffer.concat(chunks)) : reject(new Error(`git archive exited ${code}`))));
  });
  await run(["tar", "-x", "-f", "-", "--no-same-owner", "--no-same-permissions"], dir, env, archive);
  for (const m of manifests.filter((p) => p.endsWith("package.json"))) {
    const sub = dirname(m) === "." ? "" : dirname(m);
    const target = join(deps.dir, sub, "node_modules");
    if (!existsSync(target)) continue;
    if (sub === "") {
      // A real root node_modules of links: tools that write caches there (Vitest's .vite) write into the batch tree,
      // never into the shared, read-only install.
      mkdirSync(join(dir, "node_modules"));
      for (const entry of readdirSync(target)) symlinkSync(join(target, entry), join(dir, "node_modules", entry));
    } else symlinkSync(target, join(dir, sub, "node_modules"));
  }
}
