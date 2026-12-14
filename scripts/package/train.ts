// The merge-train release tarball (ADR 5098): bin/bun (infra/host/pins.json), bin/node (infra/train-host/pins.json),
// app/train.js and app/checker.js (bun build --target bun), host/ (infra/train-host), release.json and SHA256SUMS.
// Reproducible like the API host's (sorted entries, mtime 0, uid/gid 0). Refuses a binary that fails its pin.
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, join } from "node:path";
import { bunFromNpmTarball, HEX64, type HostPins } from "./host.ts";
import { createTarGz, type TarEntry } from "./tar.ts";
import { bunBuild, run, sha256Hex } from "./util.ts";

export interface NodePin {
  version: string;
  url: string;
  tarball_sha256: string;
  binary_path: string;
  binary_sha256: string;
}

export function loadNodePin(path: string): NodePin {
  const p = (JSON.parse(readFileSync(path, "utf8")) as { node: NodePin }).node;
  if (!HEX64.test(p.tarball_sha256) || !HEX64.test(p.binary_sha256) || !/^https:\/\/nodejs\.org\/dist\//.test(p.url)) throw new Error("bad node pin");
  return p;
}

/** The node binary out of the official .tar.xz, after both pinned hashes match. */
export function nodeFromTarball(txz: Uint8Array, pin: NodePin): Buffer {
  const got = sha256Hex(txz);
  if (got !== pin.tarball_sha256) throw new Error(`REFUSING: node tarball sha256 ${got} != pin ${pin.tarball_sha256}`);
  const work = mkdtempSync(join(tmpdir(), "shrincs-node-"));
  try {
    writeFileSync(join(work, "node.tar.xz"), txz);
    execFileSync("tar", ["-xJf", "node.tar.xz", pin.binary_path], { cwd: work });
    const bin = readFileSync(join(work, pin.binary_path));
    const b = sha256Hex(bin);
    if (b !== pin.binary_sha256) throw new Error(`REFUSING: node binary sha256 ${b} != pin ${pin.binary_sha256}`);
    return bin;
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
}

async function download(url: string, cacheDir: string): Promise<Buffer> {
  const cached = join(cacheDir, basename(new URL(url).pathname));
  if (existsSync(cached)) return readFileSync(cached);
  const res = await fetch(url, { redirect: "follow" });
  if (!res.ok) throw new Error(`download ${url}: HTTP ${res.status}`);
  const buf = Buffer.from(await res.arrayBuffer());
  mkdirSync(cacheDir, { recursive: true });
  writeFileSync(cached, buf);
  return buf;
}

function walkFiles(dir: string, prefix = ""): string[] {
  const out: string[] = [];
  for (const n of readdirSync(dir).sort()) {
    const abs = join(dir, n);
    if (statSync(abs).isDirectory()) out.push(...walkFiles(abs, `${prefix}${n}/`));
    else out.push(`${prefix}${n}`);
  }
  return out;
}

export interface TrainManifest {
  schema: "shrincs-merge-train-manifest/1";
  version: string;
  git_commit: string;
  artifact: string;
  sha256: string;
  bytes: number;
  bun_version: string;
  node_version: string;
  files: number;
}

export async function packageTrain(o: { repoRoot: string; outDir: string; version: string; bunPins: HostPins["bun"]; nodePin: NodePin; bunTgz?: string; nodeTxz?: string; cacheDir?: string; log?: (s: string) => void }): Promise<TrainManifest> {
  const log = o.log ?? ((s: string) => console.log(s));
  const cacheDir = o.cacheDir ?? join(o.repoRoot, "dist", "cache");
  const top = `merge-train-${o.version}`;
  const entries: TarEntry[] = [];
  const add = (path: string, data: Uint8Array, mode = 0o644) => entries.push({ name: `${top}/${path}`, data, mode });

  add("bin/bun", bunFromNpmTarball(o.bunTgz ? readFileSync(o.bunTgz) : await download(o.bunPins.tarball, cacheDir), o.bunPins), 0o755);
  add("bin/node", nodeFromTarball(o.nodeTxz ? readFileSync(o.nodeTxz) : await download(o.nodePin.url, cacheDir), o.nodePin), 0o755);

  const work = mkdtempSync(join(tmpdir(), "shrincs-train-"));
  try {
    bunBuild("infra/train/src/host.ts", join(work, "train.js"), o.repoRoot, { target: "bun" });
    bunBuild("infra/train/src/checker-main.ts", join(work, "checker.js"), o.repoRoot, { target: "bun" });
    add("app/train.js", readFileSync(join(work, "train.js")));
    add("app/checker.js", readFileSync(join(work, "checker.js")));
  } finally {
    rmSync(work, { recursive: true, force: true });
  }

  const hostDir = join(o.repoRoot, "infra", "train-host");
  for (const rel of walkFiles(hostDir)) add(`host/${rel}`, readFileSync(join(hostDir, rel)), rel.endsWith(".sh") ? 0o755 : 0o644);

  const commit = run("git", ["rev-parse", "HEAD"], o.repoRoot).trim();
  const release = { schema: "shrincs-merge-train-release/1", version: o.version, git_commit: commit, bun: o.bunPins.version, node: o.nodePin.version };
  add("release.json", Buffer.from(`${JSON.stringify(release, null, 2)}\n`));
  const sums = [...entries].sort((a, b) => (a.name < b.name ? -1 : 1)).map((e) => `${sha256Hex(e.data ?? new Uint8Array())}  ${e.name.slice(top.length + 1)}`).join("\n");
  add("SHA256SUMS", Buffer.from(`${sums}\n`));
  const dirs = new Set<string>();
  for (const e of entries) {
    const parts = e.name.split("/");
    for (let i = 1; i < parts.length; i++) dirs.add(`${parts.slice(0, i).join("/")}/`);
  }
  for (const d of dirs) entries.push({ name: d, mode: 0o755 });

  const tar = createTarGz(entries);
  mkdirSync(o.outDir, { recursive: true });
  const artifact = `${top}.tar.gz`;
  writeFileSync(join(o.outDir, artifact), tar);
  const sha = sha256Hex(tar);
  writeFileSync(join(o.outDir, `${artifact}.sha256`), `${sha}  ${artifact}\n`);
  const manifest: TrainManifest = {
    schema: "shrincs-merge-train-manifest/1", version: o.version, git_commit: commit, artifact, sha256: sha, bytes: tar.length,
    bun_version: o.bunPins.version, node_version: o.nodePin.version, files: entries.length - dirs.size,
  };
  writeFileSync(join(o.outDir, "manifest.json"), `${JSON.stringify(manifest, null, 2)}\n`);
  log(`merge-train ${artifact}  sha256=${sha}  bytes=${tar.length}`);
  return manifest;
}
