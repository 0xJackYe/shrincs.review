// The repo content the site build (scripts/site/build.ts) parses once under Bun and hands to every Astro worker.
// It is written one record per line, so neither side ever holds the whole repo as one string: V8 caps a string at
// 0x1fffffe8 characters (about 512 MiB), and the repo as one JSON text passed that on 2026-12-16, failing every build
// with "Cannot create a string longer than 0x1fffffe8 characters".
import { closeSync, openSync, readFileSync, writeSync } from "node:fs";

export const PRELOAD_FORMAT = "shrincs-preloaded-repo/2";
const NEWLINE = 0x0a;
const FLUSH_CHARS = 8 * 1024 * 1024;

interface Header {
  format: string;
  /** Fields of the repo object that are arrays; each element follows as its own `[field, element]` line. */
  arrays: string[];
  /** Every other field, as is. */
  scalars: Record<string, unknown>;
}

/** Writes `repo` to `path`: a header line, then one `[field, element]` line per array element. */
export function writePreloadedRepo(path: string, repo: object): void {
  const arrays: string[] = [];
  const scalars: Record<string, unknown> = {};
  for (const [k, v] of Object.entries(repo)) {
    if (Array.isArray(v)) arrays.push(k);
    else scalars[k] = v;
  }
  const fd = openSync(path, "w");
  try {
    const header: Header = { format: PRELOAD_FORMAT, arrays, scalars };
    writeSync(fd, `${JSON.stringify(header)}\n`);
    let pending: string[] = [];
    let size = 0;
    const flush = (): void => {
      if (pending.length === 0) return;
      writeSync(fd, pending.join(""));
      pending = [];
      size = 0;
    };
    for (const k of arrays) {
      for (const item of (repo as Record<string, unknown[]>)[k]!) {
        // JSON.stringify escapes every newline inside strings, so each record stays on one line.
        const line = `${JSON.stringify([k, item])}\n`;
        pending.push(line);
        size += line.length;
        if (size >= FLUSH_CHARS) flush();
      }
    }
    flush();
  } finally {
    closeSync(fd);
  }
}

/** Reads a file written by writePreloadedRepo, decoding one line at a time from the raw bytes. */
export function readPreloadedRepo<T>(path: string): T {
  const buf = readFileSync(path);
  let start = 0;
  const nextLine = (): string | null => {
    if (start >= buf.length) return null;
    let end = buf.indexOf(NEWLINE, start);
    if (end === -1) end = buf.length;
    const line = buf.toString("utf8", start, end);
    start = end + 1;
    return line;
  };
  const first = nextLine();
  const header = first === null ? null : (JSON.parse(first) as Partial<Header>);
  if (!header || header.format !== PRELOAD_FORMAT || !Array.isArray(header.arrays)) {
    throw new Error(`${path}: not a ${PRELOAD_FORMAT} file`);
  }
  const out: Record<string, unknown> = { ...header.scalars };
  const lists = new Map<string, unknown[]>();
  for (const k of header.arrays) {
    const list: unknown[] = [];
    lists.set(k, list);
    out[k] = list;
  }
  for (let line = nextLine(); line !== null; line = nextLine()) {
    if (line === "") continue;
    const [k, item] = JSON.parse(line) as [string, unknown];
    const list = lists.get(k);
    if (!list) throw new Error(`${path}: record for undeclared field ${JSON.stringify(k)}`);
    list.push(item);
  }
  return out as T;
}
