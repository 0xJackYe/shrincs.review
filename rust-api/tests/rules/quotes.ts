// The limits on quotations, with random quotes, attributions and pins. The first line is the policy.
import * as C from "../../../checker/src/index.ts";
import { lintQuotes } from "../../../checker/src/lint-quotes.ts";
import { COUNT, finish, p, pick, rnd, ROOT, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const policy = C.loadPolicy(ROOT).quotes as any, SHA = ["a".repeat(40), "b".repeat(40), "a".repeat(39) + "c", "0123456789abcdef".repeat(2) + "01234567"], FILES = ["src/a.cpp", "LICENSE", "doc/b c.md", "x.(y).md", "toString", "é.md", "a%zz"];
const LICENSES = ["MIT", "CC0-1.0 OR MIT", "BSD-3-Clause", "none", "No license stated", "CC-BY-4.0", "GPL-3.0", "Apache-2.0", "CC0-1.0"];
write(policy);
const rules: Record<string, number> = {};
for (let i = 0; i < COUNT; i++) {
  const pins = Array.from({ length: Math.floor(rnd() * 4) }, (_, k) => ({ id: `PIN-R1-${k}`, commit: pick(SHA), license: pick(LICENSES), paths: Object.fromEntries(FILES.filter(() => p(.5)).map((f) => [f, "unverified"])), ...(p(.5) ? { license_paths: FILES.filter(() => p(.4)) } : {}) }));
  const one = () => {
    const sha = pick(SHA).slice(0, pick([7, 12, 40, 40, 6])), f = pick(FILES), g = p(.8) ? f : pick(FILES), tail = pick(["", ".", ",", ";:", ")", ">", "#L1-L2", "?x"]);
    const stated = p(.7) ? ` Licensed as stated in that document: ${pick(["", "`"])}${pick(LICENSES)}${pick(["", "`", ".", "`.", " .", ". More text.", ".x", "  "])}` : "";
    const a = pick([`Quoted from \`o/r\` at commit \`${sha}\`, \`${f}\`, \`1-2\`.`, `Quoted from \`o/r\` \`${sha}\` \` ${f} \` (https://github.com/o/r/blob/${sha}/${p(.5) ? encodeURI(g) : g}${tail})`, `quoted from https://github.com/o/r/blob/${sha}/${encodeURIComponent(g)}${tail} and`, `Quoted from ${sha}`, "Quoted from a page", "Text, licensed under CC BY 4.0.", "not an attribution"]) + stated;
    const words = "word ".repeat(pick([3, 20, 30, 60, 90, 160, 320])).trim();
    return p(.8) ? `> ${words}\n${pick(["", ">\n> ", "\n"])}${a}\n` : `\`\`\`\n${words}\n\`\`\`\n${a}\n`;
  };
  const body = Array.from({ length: 1 + Math.floor(rnd() * 3) }, one).join(pick(["\n", "\ntext\n\n"])), issues = lintQuotes(body, "x.md", pins as any, policy);
  for (const x of issues) rules[x.rule + (x.message.includes("no pin record") ? " unpinned" : "")] = (rules[x.rule + (x.message.includes("no pin record") ? " unpinned" : "")] ?? 0) + 1;
  write([body, pins, issues]);
}
await finish();
