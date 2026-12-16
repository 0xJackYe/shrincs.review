// Follow-up leads of the content, then the words and the similarity of random pairs of titles.
import * as C from "../../../checker/src/index.ts";
import { CONTENT, COUNT, finish, pick, rnd, ROOT, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const T = CONTENT, repo = C.loadRepo(T), leads = C.deriveFollowUps(repo), pol = C.followUpPolicy(C.loadPolicy(ROOT));
const texts = [...leads.flatMap((l: any) => [l.title, l.question]), ...repo.findings.map((b: any) => b.finding.data.title), ...repo.tasks.map((t: any) => t.data.title)] as string[];
const ODD = ["", "a b", "ab cd", "ab cd ef", "ﬁeld naïve ﬀ", "Ⅳ½ ①②③", "ΑΣ ΣΑΣ", "İstanbul x yz", "ﬃ 𝔘nicode 😀😀😀", "日本語 テスト", "áb́c", "ǅ ß ẞ", "x­yz", "१२३ abc"];
const pairs = Array.from({ length: COUNT }, () => { let a = rnd() < .1 ? pick(ODD) : pick(texts), b = rnd() < .1 ? pick(ODD) : pick(texts); if (rnd() < .5) { const w = a.split(" "); if (rnd() < .7) w.splice(Math.floor(rnd() * w.length), 1); if (rnd() < .4) w.push(pick(ODD)); b = w.join(pick([" ", ", ", " "])); if (rnd() < .2) b = b.toUpperCase(); } return [a, b]; });
write({ root: T, leads });
for (const [a, b] of pairs) write([a, b, C.normaliseText(a!), [...C.tokens(a!)], C.jaccard(C.tokens(a!), C.tokens(b!)), C.similar(a!, b!, pol)]);
await finish();
