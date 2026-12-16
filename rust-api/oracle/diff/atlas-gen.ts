// Random small content trees, with the atlas, knowledge contexts, digest shards, finding webs and lineage trees that
// TypeScript makes of them. atlas-gen.rs makes the same in Rust and compares.
//
//   bun atlas-gen.ts WORKTREE OUT.jsonl CASES SEED
const [root, out, cases, seedText] = process.argv.slice(2) as [string, string, string, string];
const K = await import(`${root}/checker/src/index.ts`);
if (!process.versions.bun) throw new Error("run this with Bun");
let seed = Number(seedText);
const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const int = (n: number) => Math.floor(rnd() * n);
const pick = <T>(a: readonly T[]): T => a[int(a.length)]!;
const maybe = <T>(p: number, v: () => T): T | undefined => (rnd() < p ? v() : undefined);
const some = <T>(a: readonly T[], max: number): T[] => Array.from({ length: int(max + 1) }, () => pick(a));
const clean = (o: Record<string, unknown>) => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined));
const num = (p: string, n: number) => `${p}-${String(1 + int(n)).padStart(6, "0")}`;

const KEYS = ["net-node", "bip-impl", "bip", "net-wallet", "net-miniscript", "net-explorer", "impl-gsr", "csm", "sa-lean-1", "famB-rs", "odd"];
const PINS = KEYS.flatMap((k) => [`PIN-R1-${k}`, `PIN-R0-${k}`]).concat("PIN-EXT-rel-golf", "PIN-EXT-odd");
const NODES = ["SPC-a", "SPC-net-node-signet", "SPC-checksigmux-x", "CON-p2mr", "CON-x", "COD-net-node-wallet-a", "COD-net-node-p2mr-b", "COD-net-node-qt-c", "COD-bip-a", "COD-net-wallet-a", "COD-impl-x", "IMP-net-node", "IMP-net-wallet", "IMP-bip-impl", "PRF-a", "TVS-a", "ADP-net-node", "EXP-a"];
const QSTS = ["QST-a", "QST-b"], DIGS = ["DIG-core-protocol-0001", "DIG-core-node-0001", "DIG-auxiliary-apps-0001"], TOPS = ["TOP-x", "TOP-y", "TOP-auto-core-protocol-spc-a"];
const ticket = () => pick([num("TASK", 5), num("FND", 6), num("GRV", 6), num("LEAD", 3), num("REV", 8), num("DEC", 4), pick(QSTS), `LEAD-auto-${num("FND", 6)}-1`, "COV-LSE-1", "TASK-x", "FND-999999"]);
const target = () => pick([pick(NODES), pick(NODES), pick(NODES), pick(PINS), ticket(), "", "general-x", "SPC-a|SPC-b"]);
const WORDS = ["counter", "overflow", "wots_chain", "_under_score_", "12345", "SHRINCS", "sighash", "İstanbul", "naïve", "exploit", "Attacker", "DoS", "witness", "😀", "state", "wallet", "src/qt/x.cpp", "between", "a", "TASK-000001", "TASK-000002.", "xTASK-000003", "TASK-000009", "\"quoted\"", "b0unda4y", "counter-mode", "merkle", "-"];
const words = (n: number) => Array.from({ length: 1 + int(n) }, () => pick(WORDS)).join(pick([" ", " ", ", ", "\n"]));
const DATES = ["2026-12-01", "2026-12-02", "2026-12-10", "2026-01-31", ""];
const SEV = ["informational", "low", "medium", "high", "critical"];
const PATHS = [".", "", "src/script/interpreter.cpp", "./src/wallet/wallet.cpp", ".//src/qt/a.cpp", " impl/shrincs.py ", "src/net.cpp", "src/crypto/shrincs/x.cpp", "./"];
const pins = () => some([0], 3).map(() => clean({ pin: pick(PINS), path: maybe(0.95, () => pick(PATHS)), lines: maybe(0.4, () => pick(["1-2", "7", ""])), symbol: maybe(0.2, () => pick(["MemPoolAccept", "f"])) }));
const links = () => some([0], 3).map(() => ({ type: pick(["about", "cites", "supersedes", "duplicates", "refines", "depends-on", "contradicts", "refutes", "derived-from", "answers", "asks-about", "part-of", "reviews"]), target: rnd() < 0.5 ? ticket() : target() }));
const common = (id: string, type: string, x: Record<string, unknown> = {}) => clean({
  id, type, title: maybe(0.95, () => words(6)) ?? "t", summary: maybe(0.9, () => words(80)) ?? "", baseline: "R1", targets: maybe(0.8, () => some([0], 3).map(target)), pins: maybe(0.6, pins), links: maybe(0.7, links),
  authors: maybe(0.95, () => some([1, 2, 3], 3)), created: pick(DATES), follow_ups: maybe(0.25, () => some([0], 2).map(() => clean({ title: words(5), question: words(8), why: maybe(0.5, () => "w"), targets: maybe(0.7, () => some([0], 2).map(target)), severity_guess: maybe(0.5, () => pick(SEV)), suggested_kind: maybe(0.5, () => "reproduce") }))), ...x,
});
const file = (path: string, data: Record<string, unknown>) => ({ path, data, body: maybe(0.8, () => words(12)) ?? "" });
const uniq = <T extends { data: any }>(a: T[]): T[] => [...new Map(a.map((r) => [r.data.id, r])).values()];
const review = (subject: string | undefined, dir: string) => { const id = num("REV", 8); return file(`${dir}/${id}.md`, common(id, "review", clean({ subject, verdict: pick(["valid", "invalid", "duplicate-of", "valid-narrower"]), reproduction: pick(["reproduced", "reading-only"]), severity_assessment: maybe(0.7, () => ({ level: pick(SEV) })), duplicate_of: maybe(0.2, () => num("FND", 6)), title: maybe(0.6, () => words(4)) ?? "", summary: maybe(0.6, () => words(9)) ?? "", review_round: 1, agent: { autonomy: "supervised" } }))); };
const decision = (subject: string | undefined, dir: string) => { const id = num("DEC", 4); return file(`${dir}/${id}.md`, common(id, "decision", clean({ subject, kind: pick(["severity", "override"]), outcome: pick(["accepted", "refuted"]), verified_severity: maybe(0.5, () => pick(SEV)), reason: maybe(0.5, () => words(5)) ?? "", title: maybe(0.6, () => words(4)) ?? "" }))); };

function makeRepo() {
  const r: any = { root: "/none", baselineCurrent: "R1", governance: { maintainers: [], badges: [{ id: 1, login: "a" }], exceptions: [], conflicts: [{ id: 3 }], implementers: [] }, people: [], campaigns: [] };
  r.pins = uniq(some(PINS, 10).map((id) => file(`baseline/${id}.md`, { id, type: "baseline-pin", key: id.replace(/^PIN-(?:R\d+|EXT)-/, ""), baseline: id.split("-")[1], title: words(4), summary: maybe(0.8, () => words(9)) ?? "", ...clean({ repo: maybe(0.6, () => "o/r") }), date_pinned: pick(DATES) })));
  r.nodes = uniq([
    ...some(NODES, 16).map((id) => file(`graph/${id}.md`, common(id, pick(["concept", "spec-section", "code-location"])))),
    ...some(QSTS, 2).map((id) => file(`graph/${id}.md`, common(id, "open-question", clean({ answer_state: maybe(0.5, () => "answered") })))),
  ]);
  r.tasks = uniq(some([0], 6).map(() => { const id = num("TASK", 5); return file(`tasks/${id}.md`, common(id, "task", clean({ kind: "lead-research", parent: maybe(0.4, () => pick([num("TASK", 5), num("FND", 6), ""])), retired: maybe(0.2, () => true), paused: maybe(0.2, () => rnd() < 0.5) }))); }));
  r.findings = uniq(some([0], 7).map(() => file("", common(num("FND", 6), "finding", clean({ task: maybe(0.7, () => pick([num("TASK", 6), "unsolicited-finding"])), finding_type: pick(["impl-bug", "ambiguity", "sec", ""]), claimed_severity: pick(SEV), assumptions: maybe(0.4, () => some(["", " ", "holds", words(60)], 4)) }))))).map((f) => {
    const dir = `findings/${f.data.id}`;
    return clean({ dir, finding: { ...f, path: `${dir}/finding.md` }, reviews: uniq(some([0], 3).map(() => review(rnd() < 0.8 ? String(f.data.id) : pick([undefined, "", ticket()]), dir))), decisions: rnd() < 0.2 ? [decision(String(f.data.id), dir)] : [], withdrawal: maybe(0.15, () => file(`${dir}/withdrawal.md`, common("WDR-1", "withdrawal", { created: "2026-12-03", reason_code: "other" }))), evidence: [] });
  });
  r.graveyard = uniq(some([0], 9).map(() => { const id = num("GRV", 6); return file(`graveyard/${id}.md`, common(id, "graveyard", clean({ kind: "null-result", subject: pick([num("TASK", 5), ticket(), target(), undefined, ""]), reason_code: pick(["other", "claim-survived"]), what_was_tried: maybe(0.6, () => words(50)), where_it_broke: maybe(0.5, () => pick(["", " ", words(40)])), promoted_to_finding: maybe(0.2, () => pick([num("FND", 6), "x"])) }))); }));
  r.leads = uniq(some([0], 3).map(() => { const id = num("LEAD", 3); return file(`leads/${id}.md`, common(id, "lead", clean({ state: pick(["open", "proposed", "dropped", "investigating"]), source_questions: maybe(0.5, () => some(QSTS, 2)), resulting_tasks: maybe(0.5, () => [num("TASK", 5)]), from_follow_ups: maybe(0.6, () => some([0], 2).map(() => `LEAD-auto-${num("FND", 6)}-1`)) }))); }));
  r.coverage = uniq(some([0], 2).map((_, i) => file("c", common(`COV-LSE-${i}`, "coverage", clean({ task: maybe(0.7, () => num("TASK", 5)) })))));
  r.reviews = uniq(some([0], 4).map(() => review(pick([ticket(), target()]), "reviews")));
  r.decisions = uniq(some([0], 2).map(() => decision(pick([ticket(), target()]), "decisions")));
  // Web nodes: written from what the atlas holds now, then made stale in one field or not.
  const before = K.buildKnowledgeAtlas(r, { policy, computeAllShas: true });
  const facts = [...before.records.values()].filter((x: any) => ["finding", "graveyard", "task", "coverage", "lead"].includes(x.kind));
  const inputs = (from: any[], fresh: boolean) => [...new Map(from.filter(Boolean).map((x) => [x.id, clean({ id: x.id, sha256: !fresh && rnd() < 0.2 ? "0" : x.sha256, state: !fresh && rnd() < 0.2 ? "intake" : x.state, severity: !fresh && rnd() < 0.2 ? "low" : x.severity ?? undefined })])).values()];
  const web = (id: string, type: string, records: any[], x: object) => {
    const all = [...records, ...((x as any).digests ?? [])];
    return file(`web/${id}.md`, common(id, type, { stratum: pick([...K.STRATA, "consensus", "accessory-apps"]), records, inputs_merkle_root: rnd() < 0.85 ? K.computeInputsMerkleRoot(all) : "0", ...x }));
  };
  const digs = uniq(some(DIGS, 3).map((id) => { const fresh = rnd() < 0.5; return web(id, "web-digest", [...inputs(some(facts, 6), fresh), ...(rnd() < 0.15 ? [{ id: "FND-999999", sha256: "", state: "x" }] : [])], {}); }));
  const with1 = K.buildKnowledgeAtlas({ ...r, nodes: [...r.nodes, ...digs] }, { policy, computeAllShas: true });
  const tops = uniq(some(TOPS, 3).map((id) => { const fresh = rnd() < 0.5; return web(id, "web-topic", inputs(some(facts, 8), fresh), clean({ digests: maybe(0.5, () => inputs(digs.map((d: any) => with1.records.get(d.data.id)), fresh)), themes: maybe(0.5, () => some(["alpha", "beta"], 2)) })); }));
  r.nodes.push(...digs, ...tops);
  return r;
}

const policy = K.loadPolicy(root);
const sorted = (o: object) => Object.fromEntries(Object.entries(o).filter(([, v]) => v !== undefined).sort(([a], [b]) => (a < b ? -1 : 1)));
const lines = [JSON.stringify({ policy })];
for (let n = 0; n < Number(cases); n++) {
  const repo = JSON.parse(JSON.stringify(makeRepo()));
  const given = rnd() < 0.5;
  const ids = [...repo.findings.map((b: any) => b.finding), ...repo.tasks, ...repo.graveyard, ...repo.nodes].map((r: any) => String(r.data.id));
  const outcomes = given ? repo.findings.map((b: any) => clean({ id: b.finding.data.id, state: pick(["accepted", "accepted", "in-review", "refuted", "escalated-review", "duplicate", "reopened"]), verified_severity: pick([null, ...SEV]), duplicate_of: maybe(0.2, () => num("FND", 6)) })) : undefined;
  const nodeStatuses = given ? Object.fromEntries(ids.filter(() => rnd() < 0.8).map((id) => [id, pick(["accepted", "rejected", "draft", "deprecated"])])) : undefined;
  const live = rnd() < 0.5 ? repo.tasks.map((t: any) => [t.data.id, pick(["open", "full", "done", "proposed", "awaiting-outcome"])]) : undefined;
  const computeAllShas = rnd() < 0.2;
  const perDigest = pick([0, 1, 2, 40]);
  policy.strata.synthesis.target_records_per_digest = perDigest;
  const a = K.buildKnowledgeAtlas(repo, { policy, outcomes, nodeStatuses, computeAllShas, ...(live ? { liveTaskStates: new Map(live) } : {}) });
  const m = (x: Map<string, unknown>) => [...x];
  const leases = Array.from({ length: 5 }, () => ({ taskId: rnd() < 0.7 ? num("TASK", 5) : "TASK-000999", targets: some([0], 3).map(target), pins: some(PINS, 2), subject: pick([null, "", `${pick(DIGS)}#digest`, target(), ticket()]), siteOrigin: "https://x" }));
  const all = [...a.records.keys()];
  const webs = Array.from({ length: 8 }, () => clean({
    target: maybe(0.5, () => pick([...all, "nope"])), topic: maybe(0.3, () => { const t: any = pick([...a.topics.values()]); return t ? pick([t.id, t.slug]) : "nope"; }), sublayer: maybe(0.15, () => pick(K.ALL_SUBLAYER_IDS)), stratum: maybe(0.3, () => pick(K.STRATA)),
    depth: maybe(0.6, () => int(3)), min_severity: maybe(0.2, () => pick(SEV)), include_in_review: maybe(0.6, () => rnd() < 0.8), max_findings: maybe(0.3, () => 1 + int(4)), max_invariants: maybe(0.3, () => int(3)), max_open_questions: maybe(0.3, () => int(3)), siteOrigin: "https://x",
  }));
  const trees = Array.from({ length: 6 }, () => ({ id: pick([...all, "nope"]), depth: 1 + int(5) }));
  lines.push(JSON.stringify({
    repo, outcomes, nodeStatuses, live, computeAllShas, perDigest, leases, webs, trees,
    expect: {
      strata: a.strata, records: m(a.records).map(([id, x]) => [id, sorted(x as object)]), curated: [...a.curatedNodeIds], neighbors: m(a.curatedNeighbors), topics: m(a.topics), by_target: m(a.topicsByTarget), fresh: m(a.webFreshness), out: m(a.edgesOut), in: m(a.edgesIn),
      shards: K.planDigestShards(a), leases: leases.map((l) => K.buildLeaseKnowledgeContext(a, l, "b0unda4z")),
      webs: webs.map((o: any) => { try { return K.buildFindingWeb(a, o, "b0unda4z"); } catch (e: any) { return { error: e.message }; } }),
      trees: trees.map((t) => { const x = K.lineageTree(a, t.id, t.depth); return x && { ...x, root: x.root.id }; }),
    },
  }));
}
await Bun.write(out, lines.join("\n") + "\n");
console.log(`${cases} cases from seed ${seedText}, Bun ${process.versions.bun}`);
process.exit(0);
