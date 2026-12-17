// Safe unpacking of site.tgz (ADR 5051). Regular files and directories only: links, devices and
// FIFOs are rejected, as is any path that is absolute, climbs with `..`, holds a backslash or control
// character, repeats, or lands in the deployer's own `_deploy/` namespace. Size and file-count caps bound a
// decompression bomb before it can exhaust Lambda memory.
// Streaming unpack (`scanTarGz`, `streamSelectedTarGz`, `readTarGzEntry`) uses `zlib.createGunzip()` and never
// buffers the full decompressed tar in memory, lifting Node's 4 GiB `gunzipSync` / `Buffer` ceiling.
import { createHash } from "node:crypto";
import { Readable } from "node:stream";
import { createGunzip, gunzipSync } from "node:zlib";

export interface UntarLimits {
  maxCompressedBytes: number;
  maxTotalBytes: number;
  maxFileBytes: number;
  maxFiles: number;
  maxPathLength: number;
}

// Sized for growth: on 2026-12-13 the site reached 69 MB compressed / 505 MiB unpacked; by 2026-12-17 it
// crossed 597 MB compressed / >4.13 GiB unpacked, breaking both the old 3 GiB cap and Node's 4 GiB gunzipSync
// limit. Streaming gunzip + tar parsing bounds peak RAM to the compressed archive plus bounded in-flight file
// buffers rather than the full uncompressed tar; site-deployer.test.ts checks Lambda memory_size stays in step.
export const DEFAULT_LIMITS: UntarLimits = {
  maxCompressedBytes: 2 * 1024 * 1024 * 1024,
  maxTotalBytes: 16 * 1024 * 1024 * 1024,
  maxFileBytes: 1024 * 1024 * 1024,
  maxFiles: 250_000,
  maxPathLength: 512,
};

/** Max bytes allowed for a single PAX/GNU metadata entry so a malformed header cannot exhaust memory. */
const MAX_META_BYTES = 1024 * 1024;
/** Max trailing bytes permitted after the 512-byte all-zero end-of-archive block (guards against post-EOF bombs). */
const MAX_TRAILING_BYTES = 1024 * 1024;
/** Legacy sync `gunzipSync` ceiling (strictly under Node's 2^32 Buffer cap). */
const SYNC_GUNZIP_MAX_OUTPUT = 3072 * 1024 * 1024 + 1024 * 1024;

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
    const maxOutputLength = Math.min(limits.maxTotalBytes + 1024 * 1024, SYNC_GUNZIP_MAX_OUTPUT);
    tar = gunzipSync(tgz, { maxOutputLength });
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

// ---------------------------------------------------------------- streaming unpack (no 4 GiB gunzipSync cap)

type StreamEntryState =
  | { kind: "header" }
  | { kind: "meta"; type: "x" | "g" | "L"; remaining: number; pad: number; chunks: Buffer[] | null }
  | { kind: "dir"; remaining: number; pad: number }
  | { kind: "file"; path: string; size: number; remaining: number; pad: number; hash?: ReturnType<typeof createHash>; chunks?: Buffer[] };

interface StreamingTarOptions {
  /** Hash every regular file incrementally without buffering bodies. */
  hashAll?: boolean;
  /** Materialize and yield only regular files whose validated path is in this set. */
  selected?: ReadonlySet<string>;
}

function* sliceBytes(buf: Uint8Array, chunkSize = 256 * 1024): Generator<Uint8Array> {
  for (let off = 0; off < buf.length; off += chunkSize) {
    yield buf.subarray(off, Math.min(off + chunkSize, buf.length));
  }
}

/**
 * Stream an uncompressed tar byte stream, enforcing every `UntarLimits` and `safePath` invariant while
 * hashing and/or yielding selected files. Works past Node's 2^32 (4 GiB) single-Buffer limit with O(chunk)
 * baseline memory.
 */
export async function* streamRawTar(
  chunks: AsyncIterable<Uint8Array>,
  limits: UntarLimits = DEFAULT_LIMITS,
  opts: StreamingTarOptions = {},
): AsyncGenerator<{ path: string; sha256?: string; body?: Uint8Array }, void, void> {
  const seen = new Set<string>();
  const maxHeaders = limits.maxFiles * 4 + 1024;
  // Framing overhead covers 512-byte headers + padding across up to maxFiles entries while still
  // killing non-tar or directory-flood decompression bombs promptly.
  const maxStreamBytes = limits.maxTotalBytes + Math.min(limits.maxTotalBytes, limits.maxFiles * 1024) + MAX_TRAILING_BYTES;

  let streamBytes = 0;
  let trailingBytes = 0;
  let totalFileBytes = 0;
  let fileCount = 0;
  let headerCount = 0;
  let pax: Record<string, string> = {};
  let longName: string | undefined;
  let eof = false;
  let buf: Uint8Array = new Uint8Array(0);
  let state: StreamEntryState = { kind: "header" };

  for await (const rawChunk of chunks) {
    const chunk = rawChunk.byteLength ? rawChunk : undefined;
    if (!chunk) continue;
    streamBytes += chunk.byteLength;
    if (streamBytes > maxStreamBytes) throw new UnpackError("archive expands past the size cap");
    if (eof) {
      trailingBytes += chunk.byteLength;
      if (trailingBytes > MAX_TRAILING_BYTES) throw new UnpackError("archive expands past the size cap");
      continue;
    }
    if (buf.byteLength === 0) {
      buf = chunk;
    } else {
      const merged = new Uint8Array(buf.byteLength + chunk.byteLength);
      merged.set(buf, 0);
      merged.set(chunk, buf.byteLength);
      buf = merged;
    }

    for (;;) {
      if (state.kind === "header") {
        if (buf.byteLength < 512) break;
        const h = buf.subarray(0, 512);
        buf = buf.subarray(512);
        if (h.every((b) => b === 0)) {
          eof = true;
          trailingBytes = buf.byteLength;
          buf = new Uint8Array(0);
          if (trailingBytes > MAX_TRAILING_BYTES) throw new UnpackError("archive expands past the size cap");
          break;
        }
        if (++headerCount > maxHeaders) throw new UnpackError("too many archive headers");
        if (!checksumOk(h)) throw new UnpackError("bad header checksum");
        const type = String.fromCharCode(h[156]!);
        let size = octal(h, 124, 12);
        if (type !== "x" && type !== "g" && type !== "L" && pax.size !== undefined) {
          if (!/^\d+$/.test(pax.size)) throw new UnpackError("bad pax size");
          size = Number(pax.size);
          if (!Number.isSafeInteger(size)) throw new UnpackError("bad pax size");
        }
        const pad = (512 - (size % 512)) % 512;

        if (type === "x" || type === "g" || type === "L") {
          if (size > MAX_META_BYTES) throw new UnpackError("metadata entry too large");
          state = { kind: "meta", type, remaining: size, pad, chunks: type === "g" ? null : [] };
          continue;
        }

        const magic = field(h, 257, 6);
        const prefix = magic.startsWith("ustar") && !longName && !pax.path ? field(h, 345, 155) : "";
        const name = pax.path ?? longName ?? (prefix ? `${prefix}/${field(h, 0, 100)}` : field(h, 0, 100));
        pax = {};
        longName = undefined;

        if (type === "5") {
          safePath(name, limits.maxPathLength);
          if (size > limits.maxFileBytes) throw new UnpackError(`directory entry too large: ${name}`);
          state = { kind: "dir", remaining: size, pad };
          continue;
        }
        if (type !== "0" && type !== "\0" && type !== "7") {
          throw new UnpackError(`entry type ${JSON.stringify(type)} not allowed (${name})`);
        }
        const path = safePath(name, limits.maxPathLength);
        if (!path) throw new UnpackError("file entry without a name");
        if (seen.has(path)) throw new UnpackError(`duplicate entry ${path}`);
        seen.add(path);
        if (size > limits.maxFileBytes) throw new UnpackError(`file too large: ${path}`);
        totalFileBytes += size;
        if (totalFileBytes > limits.maxTotalBytes) throw new UnpackError("archive expands past the size cap");
        if (++fileCount > limits.maxFiles) throw new UnpackError("too many files");

        const wantBody = opts.selected ? opts.selected.has(path) : false;
        state = {
          kind: "file",
          path,
          size,
          remaining: size,
          pad,
          hash: opts.hashAll ? createHash("sha256") : undefined,
          chunks: wantBody ? [] : undefined,
        };
        continue;
      }

      if (state.remaining > 0) {
        if (buf.byteLength === 0) break;
        const take = Math.min(state.remaining, buf.byteLength);
        const slice = buf.subarray(0, take);
        buf = buf.subarray(take);
        state.remaining -= take;
        if (state.kind === "meta") {
          state.chunks?.push(Buffer.from(slice));
        } else if (state.kind === "file") {
          state.hash?.update(slice);
          state.chunks?.push(Buffer.from(slice));
        }
        if (state.remaining > 0) break;
      }

      if (buf.byteLength < state.pad) break;
      buf = buf.subarray(state.pad);

      if (state.kind === "meta") {
        if (state.type === "x") {
          const data = state.chunks ? Buffer.concat(state.chunks) : Buffer.alloc(0);
          pax = parsePax(data);
        } else if (state.type === "L") {
          const data = state.chunks ? Buffer.concat(state.chunks) : Buffer.alloc(0);
          longName = field(data, 0, data.length);
        }
      } else if (state.kind === "file") {
        const out: { path: string; sha256?: string; body?: Uint8Array } = { path: state.path };
        if (state.hash) out.sha256 = state.hash.digest("hex");
        if (state.chunks) out.body = state.chunks.length === 1 ? state.chunks[0]! : Buffer.concat(state.chunks, state.size);
        if (out.sha256 !== undefined || out.body !== undefined) {
          state = { kind: "header" };
          yield out;
          continue;
        }
      }
      state = { kind: "header" };
    }
  }

  if (state.kind !== "header") throw new UnpackError("truncated entry");
  if (!eof) throw new UnpackError("truncated archive");
  if (fileCount === 0) throw new UnpackError("archive holds no files");
}

async function* gunzipStream(tgz: Uint8Array, limits: UntarLimits): AsyncGenerator<Uint8Array, void, void> {
  if (tgz.length > limits.maxCompressedBytes) throw new UnpackError("archive too large");
  const input = Readable.from(sliceBytes(tgz));
  const gunzip = createGunzip({ chunkSize: 128 * 1024 });
  input.on("error", (err) => {
    if (!gunzip.destroyed) gunzip.destroy(err);
  });
  gunzip.on("close", () => {
    if (!input.destroyed) input.destroy();
  });
  input.pipe(gunzip);
  try {
    for await (const chunk of gunzip as AsyncIterable<Buffer>) {
      yield chunk;
    }
  } catch (err) {
    if (err instanceof UnpackError) throw err;
    throw new UnpackError(`gunzip failed (${(err as Error).message})`);
  } finally {
    input.unpipe(gunzip);
    if (!gunzip.destroyed) gunzip.destroy();
    if (!input.destroyed) input.destroy();
  }
}

/**
 * Pass 1 streaming scan: decompresses and validates every entry in `tgz` against `limits` and `safePath`,
 * hashing each regular file incrementally without retaining file bodies in RAM.
 */
export async function scanTarGz(tgz: Uint8Array, limits: UntarLimits = DEFAULT_LIMITS): Promise<Record<string, string>> {
  const hashes: Record<string, string> = Object.create(null) as Record<string, string>;
  for await (const entry of streamRawTar(gunzipStream(tgz, limits), limits, { hashAll: true })) {
    hashes[entry.path] = entry.sha256!;
  }
  return hashes;
}

/**
 * Pass 2/3 streaming extraction: yields only regular files whose validated path is in `selected`, skipping
 * all other file bodies without buffering them.
 */
export async function* streamSelectedTarGz(
  tgz: Uint8Array,
  selected: ReadonlySet<string>,
  limits: UntarLimits = DEFAULT_LIMITS,
): AsyncGenerator<SiteFile, void, void> {
  if (selected.size === 0) return;
  for await (const entry of streamRawTar(gunzipStream(tgz, limits), limits, { selected })) {
    if (entry.body !== undefined) yield { path: entry.path, body: entry.body };
  }
}

/** Stream a single validated file entry out of `tgz` without buffering unrelated files. */
export async function readTarGzEntry(
  tgz: Uint8Array,
  targetPath: string,
  limits: UntarLimits = DEFAULT_LIMITS,
): Promise<Uint8Array | undefined> {
  const target = new Set([targetPath]);
  for await (const file of streamSelectedTarGz(tgz, target, limits)) {
    return file.body;
  }
  return undefined;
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
