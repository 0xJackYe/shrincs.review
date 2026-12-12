// Maintainers' reading notes on findings (site/reading-notes/ under the content root, ADR 0038): a plain account of a finding for a
// reader who knows SHRINCS and nothing about this project, shown above the finder's record. Not part of the record.
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { parseFrontMatter } from "@shrincs/checker";
import { CONTENT_ROOT } from "./config.ts";

export const NOTE_SECTIONS = [
  { key: "says", heading: "What the text says" },
  { key: "issue", heading: "The issue" },
  { key: "matters", heading: "Does it matter" },
  { key: "fix", heading: "What would fix it" },
  { key: "words", heading: "Words the finder uses" },
] as const;
export type NoteKey = (typeof NOTE_SECTIONS)[number]["key"];

export interface ReadingNote {
  finding: string;
  plainTitle: string;
  sections: Record<NoteKey, string>;
  path: string;
}

/** The sections of a note body, or the first problem found. Exactly the five headings, in order, none empty. */
export function parseNoteBody(body: string): Record<NoteKey, string> | string {
  const parts = body.replace(/\r\n?/g, "\n").split(/^## /m);
  if (parts[0]!.trim() !== "") return "text before the first section";
  const rest = parts.slice(1);
  if (rest.length !== NOTE_SECTIONS.length) return `${rest.length} sections, expected ${NOTE_SECTIONS.length}`;
  const out = {} as Record<NoteKey, string>;
  for (const [i, s] of NOTE_SECTIONS.entries()) {
    const nl = rest[i]!.indexOf("\n");
    const heading = (nl < 0 ? rest[i]! : rest[i]!.slice(0, nl)).trim();
    if (heading !== s.heading) return `section ${i + 1} is "${heading}", expected "${s.heading}"`;
    const text = nl < 0 ? "" : rest[i]!.slice(nl + 1).trim();
    if (!text) return `section "${s.heading}" is empty`;
    out[s.key] = text;
  }
  return out;
}

export function parseReadingNote(text: string, path: string): ReadingNote {
  const { data, body } = parseFrontMatter(text, path) as { data: Record<string, unknown>; body: string };
  const finding = data.finding, plainTitle = data.plain_title;
  if (typeof finding !== "string" || !/^FND-\d{6}$/.test(finding)) throw new Error(`${path}: front matter "finding" must be an FND- identifier`);
  if (typeof plainTitle !== "string" || plainTitle.trim() === "") throw new Error(`${path}: front matter "plain_title" is missing`);
  const sections = parseNoteBody(body);
  if (typeof sections === "string") throw new Error(`${path}: ${sections}`);
  return { finding, plainTitle: plainTitle.trim(), sections, path };
}

/** Every note, by finding identifier. A malformed note fails the build: it would show a broken account of a finding. */
export function loadReadingNotes(root = CONTENT_ROOT): Map<string, ReadingNote> {
  const dir = join(root, "site", "reading-notes");
  const out = new Map<string, ReadingNote>();
  if (!existsSync(dir)) return out;
  for (const name of readdirSync(dir).filter((n) => /^FND-\d{6}\.md$/.test(n)).sort()) {
    const path = `site/reading-notes/${name}`;
    const note = parseReadingNote(readFileSync(join(dir, name), "utf8"), path);
    if (`${note.finding}.md` !== name) throw new Error(`${path}: front matter names ${note.finding}`);
    out.set(note.finding, note);
  }
  return out;
}

export const readingNotes = loadReadingNotes();
