// The answer of the automatic reviewer, whole and damaged.
import * as C from "../../../checker/src/index.ts";
import { COUNT, finish, p, pick, rnd, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const PIN = ["PIN-R1-a", "PIN-R1-b"], PATH = ["x.cpp", "y.cpp", ""], counts: Record<string, number> = {};
const JUNK = [null, undefined, 5, "", "x", true, [], {}, [1]];
for (let i = 0; i < COUNT; i++) {
  const input: any[] = Array.from({ length: Math.floor(rnd() * 4) }, () => ({ pin: pick(PIN), path: pick(PATH), lines: "1-2" }));
  if (p(.04) && input[0]) input[0] = pick([{ path: "x.cpp" }, { pin: 5, path: "x.cpp" }, { pin: null, path: ["a", null, 1] }, {}, 7, "s", null, true]);
  const judged: any[] = [...input.map((c: any) => ({ pin: c?.pin, path: c?.path })), ...(p(.4) ? [{ pin: pick(PIN), path: pick(PATH) }, { pin: pick(PIN), path: pick(PATH) }] : [])].map((c) => ({ ...c, ...(p(.3) ? { lines: pick(["L1", 4]) } : {}), check: pick(["supports", "contradicts", "not-found"]), ...(p(.4) ? { panel_counts: pick([{ supports: pick([0, 1, 2, 20]), contradicts: pick([0, 1, 2.0, 20]), "not-found": pick([0, 0, 1]) }, { supports: 1, contradicts: 1.5, "not-found": 0 }, { supports: 2, contradicts: 1 }, { supports: -1, contradicts: 3, "not-found": 1 }, [1, 1, 1], null, "x", { supports: "1", contradicts: 1, "not-found": 1 }, { x: 1, "not-found": 1, contradicts: 1, supports: 1 }]) } : {}), ...(p(.3) ? { note: pick(["n", "é😀".repeat(300), 4, "a".repeat(600)]) } : {}) })).sort(() => rnd() - .5);
  if (p(.1)) judged.pop(); if (p(.03)) judged.push(pick([null, 4, [], {}, { pin: "PIN-R1-a", path: "x.cpp", check: "maybe" }]));
  const verdict = pick(["valid", "valid", "invalid", "duplicate", "needs-info", "out-of-scope", "trivial"]);
  const o: any = { verdict, severity: pick(["low", "high", "critical", null]), confidence: pick([0, 1, .5, .123456789]), citations: judged, duplicate_of: verdict === "duplicate" ? pick(["FND-000001", "FND-1234567"]) : null, reasoning: pick(["ok", " ok fine ", "w ".repeat(300), "w ".repeat(301), "w ﻿".repeat(300), "w\u0085".repeat(400), "x" + "😀".repeat(400), "😀".repeat(400), "\ud83d", "\ude00 \u{10ffff}"]), proof_related: p(.5) };
  if (p(.2)) { const k = pick(Object.keys(o)); const v = pick(JUNK); if (v === undefined) delete o[k]; else o[k] = v; }
  if (p(.05)) o[pick(["model", "3", "é"])] = 1; if (p(.04)) o.confidence = pick([1.01, -0.1, "1"]); if (p(.04)) o.duplicate_of = pick(["FND-1", "FND-000001\n", "FND-000009"]);
  let t = JSON.stringify(o); if (p(.3)) t = pick(["```json\n" + t + "\n```", "```\n \n" + t + "\n\n```", "```json" + t + "\n```", " ```json  \n" + t + "\n``` \n", "```js\n" + t + "\n```", t + "x", "﻿" + t, "```json\n```", "[" + t + "]", "null", "", "```\n\n```"]);
  const kind = pick(["finding", "object"]), panel = pick([0, 1, 2, 3, 5, 40, 50]); let out: any; try { out = C.parseAutoReviewOutput(t, kind as any, input as any, panel); } catch { out = "throws"; }
  const key = out === "throws" ? out : out.ok ? "ok" : out.error.replace(/citation .* not judged/s, "not judged"); counts[key] = (counts[key] ?? 0) + 1;
  write([t, kind, input, out, panel]);
}
await finish();
