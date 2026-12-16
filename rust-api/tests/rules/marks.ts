// Records in which numbers that JSON does not have (`.nan`, `.inf`, `1e999`) and nulls take the place of values: the schema must tell
// them apart.
import * as C from "../../../checker/src/index.ts";
import * as S from "../../../checker/src/schema.ts";
import { readFileSync } from "node:fs";
import { CONTENT, COUNT, finish, pick, rnd, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const repo = C.loadRepo(CONTENT) as any, few = (a: any[], n: number) => (a.length ? Array.from({ length: n }, () => pick(a)) : []);
const by: [any, any][] = [
  ...few(repo.findings, 300).map((b: any) => ["finding", b.finding]), ...few(repo.findings.flatMap((b: any) => b.reviews), 300).map((r: any) => ["review", r]), ...few(repo.graveyard, 200).map((r: any) => ["graveyard", r]),
  ...few(repo.tasks, 200).map((r: any) => ["task", r]), ...repo.pins.map((r: any) => ["baseline-pin", r]), ...few(repo.coverage, 100).map((r: any) => ["coverage", r]), ...few(repo.nodes, 400).map((r: any) => [S.nodeKindOf(r.path), r]),
];
const VAL = [".nan", ".NaN", ".inf", "-.inf", "+.INF", "1e999", "-1e999", "!!float .nan", "~", "", "null", "\".nan\"", "0.5", "[.nan]", "[1, .inf]", "{a: .inf}", "{\"1\": .nan, \"2\": 1}", "{.nan: 1}", "{\"1\": .inf}"];
for (let i = 0; i < COUNT; i++) {
  const [kind, rec] = pick(by), raw = readFileSync(`${CONTENT}/${rec.path}`, "utf8"), lines = raw.slice(0, raw.indexOf("\n---", 4)).split("\n");
  for (let n = 1 + Math.floor(rnd() * 3); n > 0; n--) {
    const at = 1 + Math.floor(rnd() * (lines.length - 1));
    if (rnd() < .6) lines[at] = lines[at]!.replace(/^(\s*(?:- )?[A-Za-z_]+:)(.*)$/, (_, a: string) => `${a} ${pick(VAL)}`);
    else { const known = Object.keys(S.schemaFor(kind)).filter((k) => !lines.some((l) => l.startsWith(`${k}:`))); if (known.length) lines.push(`${pick(known)}: ${pick(VAL)}`); }
  }
  const text = `${lines.join("\n")}\n---\nb\n`; let got: unknown;
  try { const { data } = C.parseFrontMatter(text, rec.path); got = C.validateRecord(kind, { path: rec.path, data, body: "" }); } catch { got = "refused"; }
  write([kind, rec.path, text, got]);
}
await finish();
