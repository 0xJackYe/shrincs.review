// Safe in-memory unpacking of site.tgz (ADR 5051). Regular files and directories only: links, devices and
// FIFOs are rejected, as is any path that is absolute, climbs with `..`, holds a backslash or control
// character, repeats, or lands in the deployer's own `_deploy/` namespace. Size and file-count caps bound a
// decompression bomb before it can exhaust Lambda memory.
// Memory: peak is one compressed buffer (≤ maxCompressedBytes) plus one decompressed tar (≤ maxTotalBytes + 1 MiB).
// Returned file bodies are subarray views into the tar, never copies; the caller drops the compressed bytes after.
import { gunzipSync } from "node:zlib";

export interface UntarLimits {
  maxCompressedBytes: number;
  maxTotalBytes: number;
  maxFileBytes: number;
  maxFiles: number;
  maxPathLength: number;
}

// Sized for growth: on 2026-12-13 the site reached 69 MB compressed, 505 MiB unpacked, 20,963 files and one
// 107 MiB data export, past the first caps (100 MiB, 512 MiB, 64 MiB per file, 20,000 files), and every deploy
// was refused. The Lambda's memory (infra/modules/web-host, deployer memory_size) must hold the compressed
// archive plus the whole tar with room to spare; site-deployer.test.ts checks the two stay in step.
export const DEFAULT_LIMITS: UntarLimits = {
  maxCompressedBytes: 1024 * 1024 * 1024,
  maxTotalBytes: 3072 * 1024 * 1024, // gunzip's maxOutputLength (this + 1 MiB) may not exceed 2^32 bytes
  maxFileBytes: 1024 * 1024 * 1024,
  maxFiles: 250_000,
  maxPathLength: 512,
};

/** Paths reserved for the deployer's state inside the site prefix. */
export const RESERVED_TOP = "_deploy";

export class UnpackError extends Error {
  constructor(message: string) {
    super(`unpack: ${message}`);
  }
}

export interface SiteFile {
  path: string;
  body: Uint8Array;
}

/** Normalise and validate one archive path; returns undefined for the archive root (`.`/`./`). */
export function safePath(raw: string, maxLen = DEFAULT_LIMITS.maxPathLength): string | undefined {
  let p = raw;
  while (p.startsWith("./")) p = p.slice(2);
  if (p === "" || p === ".") return undefined;
  if (p.endsWith("/")) p = p.slice(0, -1);
  if (p.length > maxLen) throw new UnpackError(`path too long: ${p.slice(0, 80)}…`);
  // eslint-disable-next-line no-control-regex
  if (/[\u0000-\u001f\u007f\\]/.test(p)) throw new UnpackError(`unsafe character in path ${JSON.stringify(p)}`);
  if (p.startsWith("/")) throw new UnpackError(`absolute path ${p}`);
  const segs = p.split("/");
  for (const s of segs) if (s === "" || s === "." || s === "..") throw new UnpackError(`unsafe path ${p}`);
  if (segs[0] === RESERVED_TOP) throw new UnpackError(`reserved path ${p}`);
  return p;
}

function field(h: Uint8Array, off: number, len: number): string {
  const b = h.subarray(off, off + len);
  const z = b.indexOf(0);
  return new TextDecoder("utf-8", { fatal: true }).decode(z === -1 ? b : b.subarray(0, z));
}

function octal(h: Uint8Array, off: number, len: number): number {
  if (h[off]! & 0x80) throw new UnpackError("base-256 sizes are not supported");
  const s = field(h, off, len).trim();
  if (s === "") return 0;
  if (!/^[0-7]+$/.test(s)) throw new UnpackError(`bad octal field ${JSON.stringify(s)}`);
  return parseInt(s, 8);
}

function checksumOk(h: Uint8Array): boolean {
  let sum = 0;
  for (let i = 0; i < 512; i++) sum += i >= 148 && i < 156 ? 0x20 : h[i]!;
  return sum === octal(h, 148, 8);
}

function parsePax(data: Uint8Array): Record<string, string> {
  const out: Record<string, string> = Object.create(null) as Record<string, string>;
  const dec = new TextDecoder("utf-8", { fatal: true });
  let i = 0;
  while (i < data.length) {
    const sp = data.indexOf(0x20, i);
    if (sp === -1) throw new UnpackError("bad pax record");
    const lenStr = dec.decode(data.subarray(i, sp));
    if (!/^[1-9]\d*$/.test(lenStr)) throw new UnpackError("bad pax length");
    const len = Number(lenStr);
    const end = i + len;
    if (!Number.isSafeInteger(len) || end > data.length || end <= sp + 1 || data[end - 1] !== 0x0a) {
      throw new UnpackError("bad pax length");
    }
    const rec = dec.decode(data.subarray(sp + 1, end - 1)); // drop the trailing newline
    const eq = rec.indexOf("=");
    if (eq <= 0) throw new UnpackError("bad pax record");
    out[rec.slice(0, eq)] = rec.slice(eq + 1);
    i = end;
  }
  return out;
}

export function untarGz(tgz: Uint8Array, limits: UntarLimits = DEFAULT_LIMITS): SiteFile[] {
  if (tgz.length > limits.maxCompressedBytes) throw new UnpackError("archive too large");
  let tar: Uint8Array;
  try {
    // One block of slack for the end-of-archive marker; anything longer is a bomb.
    tar = gunzipSync(tgz, { maxOutputLength: limits.maxTotalBytes + 1024 * 1024 });
  } catch (e) {
    throw new UnpackError(`gunzip failed (${(e as Error).message})`);
  }
  const files: SiteFile[] = [];
  const seen = new Set<string>();
  let total = 0;
  let pax: Record<string, string> = {};
  let longName: string | undefined;
  let off = 0;
  for (;;) {
    if (off + 512 > tar.length) throw new UnpackError("truncated archive");
    const h = tar.subarray(off, off + 512);
    if (h.every((b) => b === 0)) break; // end of archive
    if (!checksumOk(h)) throw new UnpackError("bad header checksum");
    const type = String.fromCharCode(h[156]!);
    let size = octal(h, 124, 12);
    if (type !== "x" && type !== "g" && type !== "L" && pax.size !== undefined) {
      if (!/^\d+$/.test(pax.size)) throw new UnpackError("bad pax size");
      size = Number(pax.size);
      if (!Number.isSafeInteger(size)) throw new UnpackError("bad pax size");
    }
    const dataStart = off + 512;
    const dataEnd = dataStart + size;
    if (dataEnd > tar.length) throw new UnpackError("truncated entry");
    const data = tar.subarray(dataStart, dataEnd);
    off = dataStart + Math.ceil(size / 512) * 512;

    if (type === "x") {
      pax = parsePax(data);
      continue;
    }
    if (type === "g") continue; // global pax header: nothing we use
    if (type === "L") {
      longName = field(data, 0, data.length);
      continue;
    }
    const magic = field(h, 257, 6);
    const prefix = magic.startsWith("ustar") && !longName && !pax.path ? field(h, 345, 155) : "";
    const name = pax.path ?? longName ?? (prefix ? `${prefix}/${field(h, 0, 100)}` : field(h, 0, 100));
    pax = {};
    longName = undefined;

    if (type === "5") {
      safePath(name, limits.maxPathLength);
      continue;
    }
    if (type !== "0" && type !== "\0" && type !== "7") throw new UnpackError(`entry type ${JSON.stringify(type)} not allowed (${name})`);
    const path = safePath(name, limits.maxPathLength);
    if (!path) throw new UnpackError("file entry without a name");
    if (seen.has(path)) throw new UnpackError(`duplicate entry ${path}`);
    seen.add(path);
    if (size > limits.maxFileBytes) throw new UnpackError(`file too large: ${path}`);
    total += size;
    if (total > limits.maxTotalBytes) throw new UnpackError("archive expands past the size cap");
    if (files.length + 1 > limits.maxFiles) throw new UnpackError("too many files");
    files.push({ path, body: data }); // a view into the tar buffer: no per-file copy
  }
  if (files.length === 0) throw new UnpackError("archive holds no files");
  return files;
}

// ---------------------------------------------------------------- writer (tests and tooling)

function header(name: string, size: number, type: string): Uint8Array {
  const h = new Uint8Array(512);
  const put = (off: number, len: number, s: string) => h.set(new TextEncoder().encode(s).subarray(0, len), off);
  put(0, 100, name);
  put(100, 8, "0000644\0");
  put(108, 8, "0000000\0");
  put(116, 8, "0000000\0");
  put(124, 12, `${size.toString(8).padStart(11, "0")}\0`);
  put(136, 12, "00000000000\0");
  h[156] = type.charCodeAt(0);
  put(257, 6, "ustar\0");
  put(263, 2, "00");
  for (let i = 148; i < 156; i++) h[i] = 0x20;
  let sum = 0;
  for (const b of h) sum += b;
  put(148, 8, `${sum.toString(8).padStart(6, "0")}\0 `);
  return h;
}

/** Build an uncompressed tar (ustar) from entries; `type` defaults to a regular file. */
export function makeTar(entries: { name: string; body?: Uint8Array | string; type?: string }[]): Uint8Array {
  const parts: Uint8Array[] = [];
  for (const e of entries) {
    const body = typeof e.body === "string" ? new TextEncoder().encode(e.body) : (e.body ?? new Uint8Array());
    const h = header(e.name, body.length, e.type ?? "0");
    parts.push(h, body, new Uint8Array((512 - (body.length % 512)) % 512));
  }
  parts.push(new Uint8Array(1024));
  const out = new Uint8Array(parts.reduce((a, p) => a + p.length, 0));
  let off = 0;
  for (const p of parts) {
    out.set(p, off);
    off += p.length;
  }
  return out;
}
