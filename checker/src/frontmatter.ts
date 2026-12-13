import { parse as parseYaml } from "yaml";

export interface Parsed {
  data: Record<string, unknown>;
  body: string;
}

/** Control characters other than tab/newline/CR, plus bidi and zero-width characters (REQ-576). */
// eslint-disable-next-line no-control-regex
export const FORBIDDEN_CHARS = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u2069\uFEFF]/;

export class FrontMatterError extends Error {
  constructor(public readonly path: string, message: string) {
    super(`${path}: ${message}`);
  }
}

/** Parse a Markdown file with a leading `---` YAML block. Throws FrontMatterError when malformed. */
export function parseFrontMatter(text: string, path = "<input>"): Parsed {
  const normalized = text.replace(/\r\n/g, "\n");
  if (!normalized.startsWith("---\n")) throw new FrontMatterError(path, "missing front matter");
  const end = normalized.indexOf("\n---", 4);
  if (end < 0) throw new FrontMatterError(path, "unterminated front matter");
  const yamlText = normalized.slice(4, end);
  if (FORBIDDEN_CHARS.test(yamlText)) throw new FrontMatterError(path, "control or bidirectional characters in front matter");
  let data: unknown;
  try {
    // YAML 1.2 core schema: no custom tags, dates stay strings.
    data = parseYaml(yamlText, { schema: "core", uniqueKeys: true, maxAliasCount: 0 });
  } catch (e) {
    throw new FrontMatterError(path, `invalid YAML: ${(e as Error).message}`);
  }
  if (data === null || typeof data !== "object" || Array.isArray(data)) throw new FrontMatterError(path, "front matter is not a mapping");
  flattenStrings(data);
  const afterFence = normalized.indexOf("\n", end + 1);
  const body = afterFence < 0 ? "" : normalized.slice(afterFence + 1);
  return { data: data as Record<string, unknown>, body };
}

const NEVER = /\uFFFF\uFFFF\uFFFF/;

/**
 * The YAML parser builds a quoted or folded value piece by piece, and the engine keeps such a string as a tree of its
 * pieces until something reads it as a whole. With every record loaded (21,290 on 2026-12-13, 47 million characters
 * of front matter) those trees held 1.1 GB of the 1.46 GB the loaded tree took; the same strings stored flat take
 * 0.34 GB. A regular-expression search makes the engine store the string flat. The value does not change.
 */
function flattenStrings(v: unknown): void {
  if (typeof v === "string") NEVER.test(v);
  else if (Array.isArray(v)) for (const x of v) flattenStrings(x);
  else if (v && typeof v === "object") for (const x of Object.values(v)) flattenStrings(x);
}
