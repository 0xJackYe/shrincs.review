// What the loader makes of a whole content tree: a hash of every record, of the governance files and of the policy.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { hashRecordMarkdown } from "../../../checker/src/auto-review.ts";
import * as C from "../../../checker/src/index.ts";
import { CONTENT, finish, ROOT, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const h = (v: unknown) => createHash("sha256").update(JSON.stringify(v)).digest("hex");
/** Rust has the people of some lists as structs, with the keys in an order of their own. */
const sorted = (v: any): any => (Array.isArray(v) ? v.map(sorted) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sorted(v[k])])) : v);
const attempt = (what: string, f: () => void) => { try { f(); } catch (e: any) { write(`${what} error ${e.message.split("\n")[0].replace(/(invalid YAML): .*/, "$1")}`); } };
for (const root of [CONTENT, `${ROOT}tests/fixtures/content`]) {
  write(`tree ${root}`);
  attempt("repo", () => {
    const { findings, ...repo } = C.loadRepo(root) as any;
    // The second hash is the dispatcher's: a runner's result counts only when the API hashes the record alike.
    for (const b of findings) write(`finding ${b.dir} ${h(b)} ${hashRecordMarkdown(b.finding.path, readFileSync(`${root}/${b.finding.path}`, "utf8"))}`);
    for (const [k, v] of Object.entries(repo)) {
      if (!Array.isArray(v)) { write(`${k} ${h(k === "governance" ? sorted(v) : v)}`); continue; }
      write(`${k} ${v.length}`);
      for (const r of v as any[]) write(`${k} ${r.path} ${h(r)}`);
    }
  });
  attempt("governance", () => write(`governance ${h(sorted(C.loadGovernance(root)))}`));
  // The small tree has no policy of its own.
  if (root === CONTENT) attempt("policy", () => { for (const [k, v] of Object.entries(C.loadPolicy(root))) write(`policy ${k} ${h(v)}`); });
}
await finish();
