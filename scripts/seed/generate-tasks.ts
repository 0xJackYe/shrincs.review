#!/usr/bin/env bun
// Day-1 seed task pack (REQ-1215, OQ-19). Deterministic: same inputs, same files, same IDs.
// Usage: bun scripts/seed/generate-tasks.ts [repoRoot [--force]]
// Writes the frozen seed pack. Apply the same guard to stale seed files beyond the generated range.
import { mkdirSync, readdirSync, readFileSync, unlinkSync } from "node:fs";
import { mayWrite, seedTarget, writeSeedFile } from "./guard.ts";
import { join } from "node:path";
import { AGENT, AUTHORS, allNodes } from "./generate-graph.ts";
import { CONCEPTS, IMPLEMENTATIONS, SPC_SECTIONS } from "./graph-data.ts";
import { pin, R0_DATE } from "./pins.ts";
import { record, type Val } from "./yaml.ts";

type Kind = "area-review" | "graph-curation";
type Track = "general" | "engineering" | "cryptography" | "formal-methods" | "writing";

export interface SeedTask {
  kind: Kind;
  title: string;
  summary: string;
  inScope: string;
  outScope: string;
  targets: string[];
  track: Track;
  slots: number;
  priority: number;
  tools?: string[];
  minTier?: "T1" | "T2" | "T3";
}

// Priority bands (ADR 3001): launch-scope Bitcoin and bound items 90, Tier-1 implementations 80,
// author-side artifacts and core cryptographic sections 70, other spec sections 60, curation 50.
const P = { launch: 90, tier1: 80, core: 70, section: 60, curation: 50 } as const;

const CORE = new Set(["wots-c", "fxmss", "fxmss-shapes", "slh-dsa", "fors", "hypertree", "shrincs-composite", "shrincs-keys", "contexts", "on-managing-state", "message-digests", "adrs", "h-grind", "leaf-select", "stateless-parameters", "budget"]);

const DELIVERABLE: Record<Kind, string> = {
  "area-review": "Zero or more findings, each in its own PR as findings/FND-nnnnnn/finding.md (+ small text files in findings/FND-nnnnnn/evidence/), then one closing PR adding the coverage note findings/coverage/COV-<lease>.md that says what was checked and how.",
  "graph-curation": "One PR with up to 10 cohesive new or corrected knowledge-graph nodes and links under graph/** (summaries in own words, at most 300 characters).",
};

const STD_OUT = "Timing side channels in pins with constant_time_claim false; bugs in unrelated third-party software; any change to upstream repositories; spec text outside the listed targets except as needed context.";

export function seedTasks(): SeedTask[] {
  const t: SeedTask[] = [];

  // 1. Every reviewable SHRINCS.md section.
  for (const s of SPC_SECTIONS.filter((x) => x.review)) {
    t.push({
      kind: "area-review",
      title: `Review SHRINCS.md section: ${s.title}`,
      summary: `Independent review of the ${s.title} section of SHRINCS.md at R0 (lines ${s.lines}).`,
      inScope: `The text of SHRINCS.md at R0 covered by SPC-${s.slug} (${s.lines.includes("-") ? `lines ${s.lines}` : `the section starting at line ${s.lines}`}): correctness, internal consistency, ambiguity that could make implementations disagree, and agreement with the normative reference code where the section embeds it.`,
      outScope: STD_OUT,
      targets: [`SPC-${s.slug}`],
      track: s.track,
      slots: 3,
      priority: CORE.has(s.slug) ? P.core : P.section,
    });
  }

  // 2. Tier-1 implementations (G8; docs/02 §2.2, §6.5).
  const focus: { slug: string; label: string; spc: string[] }[] = [
    { slug: "encodings", label: "encodings, ADRS and hash wrappers", spc: ["SPC-value-types", "SPC-adrs", "SPC-hash-and-prf-functions"] },
    { slug: "stateful", label: "stateful signing (WOTS+C, FXMSS, leaf selection)", spc: ["SPC-wots-c", "SPC-fxmss", "SPC-leaf-select"] },
    { slug: "stateless", label: "stateless signing (FORS, hypertree, SLH-DSA path)", spc: ["SPC-fors", "SPC-hypertree", "SPC-slh-dsa"] },
    { slug: "verify", label: "verification, indicator byte, length and ctx handling", spc: ["SPC-shrincs-algorithms", "SPC-contexts", "SPC-derived-constants"] },
  ];
  for (const key of ["bip-impl", "impl-appliedpqc", "impl-yuvadm"]) {
    const imp = IMPLEMENTATIONS.find((m) => m.key === key);
    if (!imp) throw new Error(key);
    for (const f of focus) {
      t.push({
        kind: "area-review",
        title: `Review ${imp.title}: ${f.label}`,
        summary: `Code review of ${imp.title} against SHRINCS.md at R0, limited to ${f.label}.`,
        inScope: `The ${f.label} code of ${imp.title} at its pinned commit, compared with the matching SHRINCS.md sections at R0: spec-versus-code discrepancies, implementation bugs (crashes, wrong rejections or acceptances, misuse hazards), and behaviour no test vector exercises. Reading-based; any execution happens only in the project's isolated CI runners.`,
        outScope: key === "bip-impl" ? `Timing side channels (this pin is demonstration code with constant_time_claim false); performance; ${STD_OUT}` : `Other parts of the implementation; ${STD_OUT}`,
        targets: [`IMP-${key}`, ...f.spc],
        track: "engineering",
        slots: 2,
        priority: P.tier1,
        tools: ["none"],
      });
    }
  }
  t.push({
    kind: "area-review",
    title: "Prose versus embedded reference code in SHRINCS.md",
    summary: "Check that the prose rules of SHRINCS.md and the Python blocks templated into it from impl/shrincs.py say the same thing at R0.",
    inScope: "Places where SHRINCS.md prose and the embedded functions or constants copied from impl/shrincs.py by pydoc_insert.py could disagree, including stale templated blocks.",
    outScope: STD_OUT,
    targets: ["SPC-shrincs-md", "IMP-bip-impl", "SPC-reference-implementation"],
    track: "engineering",
    slots: 3,
    priority: P.tier1,
  });

  // 3. CHECKSIGMUX 0xc2 (launch scope, Q-B2).
  const csm: [string, string][] = [
    ["Worst-case validation cost of 0xc2 witnesses", "Worst-case SHA-256 compressions per witness unit for invalid 548 to 5,778 byte SHRINCS witnesses when sigops are charged only after verification, and whether block-validation DoS bounds hold."],
    ["Context binding to the transaction sighash under 0xc2", "Whether the signature context (ctx) is normatively bound to the sighash, and what happens if implementations bind it differently."],
    ["Quantum exposure of the P2TR key path alongside 0xc2", "Exposure of a secp256k1 P2TR key path to a quantum adversary when SHRINCS sits only in a script leaf, compared with script-only output types."],
  ];
  for (const [title, scope] of csm) {
    t.push({ kind: "area-review", title: `CHECKSIGMUX: ${title}`, summary: `Launch-scope review of the CHECKSIGMUX 0xc2 draft: ${title.toLowerCase()}.`, inScope: scope, outScope: STD_OUT, targets: ["SPC-checksigmux-0xc2", "CON-checksigmux"], track: "cryptography", slots: 3, priority: P.launch });
  }

  // 4. Bitcoin operational state reuse (docs/state.md; launch scope, C25).
  const state: [string, string][] = [
    ["Replace-By-Fee bumps", "Whether signing a fee-bumped replacement can reuse a stateful leaf, and whether SHRINCS.md or docs/state.md normatively prevents it in standard wallet flows."],
    ["PSBT multi-round signing retries", "Whether retried or parallel PSBT signing rounds can sign two messages with one stateful leaf, and what the documents require of signers."],
    ["Hardware-wallet disconnects, backups and split-brain signers", "State loss or duplication through device disconnects, backup restores, watchtowers or several signers sharing one key, and whether the stateless fallback rule covers each case."],
    ["Key derivation and pk_seed reuse across outputs", "Whether missing HD derivation guidance leads to the same keys or pk_seed being reused across UTXOs, and the consequences."],
  ];
  for (const [title, scope] of state) {
    t.push({ kind: "area-review", title: `Bitcoin state reuse: ${title}`, summary: `Launch-scope review of signer-state hazards in Bitcoin workflows: ${title}.`, inScope: scope, outScope: STD_OUT, targets: ["SPC-docs-state-md", "SPC-on-managing-state", "CON-bitcoin-state-reuse"], track: "cryptography", slots: 3, priority: P.launch });
  }

  // 5. FXMSS structure edge cases (launch scope, docs/02 §6.5).
  const fx: [string, string][] = [
    ["Shape-blind FXMSS tree grafting", "Whether a verifier that ignores the tree shape can be made to accept authentication paths grafted from a different shape or subtree."],
    ["UXMSS depth beyond 64 versus a 64-bit ADRS node index", "Whether UXMSS depths above 64 overflow or alias the 64-bit ADRS node_index field, and how implementations behave."],
    ["Non-canonical high bits in leaf_index", "Whether non-canonical high bits in a signature's leaf index are rejected, ignored or interpreted differently across implementations."],
  ];
  for (const [title, scope] of fx) {
    t.push({ kind: "area-review", title: `FXMSS edge case: ${title}`, summary: `Launch-scope review: ${title}.`, inScope: scope, outScope: STD_OUT, targets: ["SPC-fxmss", "SPC-adrs", "CON-fxmss"], track: "cryptography", slots: 3, priority: P.launch });
  }

  // 6. QROM and BUFF bounds (launch scope, C25).
  t.push({ kind: "area-review", title: "QROM gap in the classical-ROM stateless analysis", summary: "Launch-scope review of whether post-quantum claims rest on classical-ROM-only reductions, including the 2^40 stateless budget.", inScope: "The ITSR-Classical analysis and the main analysis as pinned in PIN-R0-sa, read against the stateless parameters of SHRINCS.md at R0: where a classical random-oracle argument is used for a post-quantum claim and what margin remains in the quantum random-oracle model.", outScope: `Restating the papers' arguments as fact; ${STD_OUT}`, targets: ["PIN-R0-sa", "SPC-stateless-parameters", "CON-qrom"], track: "cryptography", slots: 3, priority: P.launch });
  t.push({ kind: "area-review", title: "BUFF properties with a 128-bit root and 64-bit birthday bounds", summary: "Launch-scope review of exclusive ownership, message-bound signatures and non-resignability under malicious keys.", inScope: "Whether the 128-bit roots and 64-bit birthday bounds of SHRINCS at R0 support the BUFF properties (exclusive ownership, message-bound signatures, non-resignability) under maliciously generated keys, and what the analysis documents claim about them.", outScope: STD_OUT, targets: ["SPC-shrincs-composite", "SPC-shrincs-keys", "CON-buff-security", "PIN-R0-sa"], track: "cryptography", slots: 3, priority: P.launch });
  t.push({ kind: "area-review", title: "Revision skew between the analysis papers and R0", summary: "Map where the analysis PDFs, which state they read the spec on 2026-11-03, may no longer match SHRINCS.md at R0.", inScope: "Differences between the spec state the analysis documents describe and SHRINCS.md at R0 that could invalidate a stated bound.", outScope: STD_OUT, targets: ["PIN-R0-sa", "SPC-rationale", "CON-security-analysis-map"], track: "cryptography", slots: 2, priority: P.core });

  // 7. Author-side artifacts as review targets (Q-B8).
  t.push({ kind: "area-review", title: "libshrincs: theorem statements versus the spec at 86cfca6 and drift to R0", summary: "Compare what the libshrincs WOTS+C theorems state with the spec text they model, and list what changed by R0.", inScope: "The main statements in proof/theorem.v of libshrincs, read as statements (no build), against SHRINCS.md at BIP commit 86cfca6, plus which modelled functions changed between that commit and R0.", outScope: `Building or running the proofs locally; CompCert/VST parts; ${STD_OUT}`, targets: ["IMP-libshrincs", "SPC-wots-c", "CON-formal-verification-map"], track: "formal-methods", slots: 2, priority: P.core });
  t.push({ kind: "area-review", title: "libshrincs: scope of the one-time security bound", summary: "Check whether the libshrincs security statement is limited to a non-adaptive one-time setting and whether that limit is stated where it is used.", inScope: "The security model of the libshrincs WOTS+C bound and whether claims built on it stay within that model.", outScope: `Full FXMSS, which libshrincs does not claim to cover; ${STD_OUT}`, targets: ["IMP-libshrincs", "PIN-R0-libshrincs", "CON-wots-c"], track: "formal-methods", slots: 2, priority: P.core });
  t.push({ kind: "area-review", title: "Lean draft PR 1: assumption ledger versus the papers", summary: "Review the Lean 4 formalisation of the analysis papers (draft, unmerged) for hypotheses that weaken headline results.", inScope: "Statements and explicit hypotheses of the headline theorems in PIN-R0-sa-lean-1, referenced by identifier, compared with the results of the papers they formalise.", outScope: `Pasting or adapting its CC BY 4.0 Lean code; ${STD_OUT}`, targets: ["PIN-R0-sa-lean-1", "CON-formal-verification-map"], track: "formal-methods", slots: 2, priority: P.core });
  t.push({ kind: "area-review", title: "Lean draft PR 1: scheme model versus SHRINCS.md at R0", summary: "Compare the scheme model in the Lean draft (address, WOTS+C, FXMSS, stateless, composite) with the spec at R0.", inScope: "Whether the Lean scheme model in PIN-R0-sa-lean-1 matches SHRINCS.md at R0 or an earlier state, by imported identifier and own-words description.", outScope: `Pasting CC BY 4.0 Lean code; ${STD_OUT}`, targets: ["PIN-R0-sa-lean-1", "SPC-shrincs-composite"], track: "formal-methods", slots: 2, priority: P.core });
  t.push({ kind: "area-review", title: "Lean draft PR 2: reprogramming-note formalisation", summary: "Review the Lean 4 formalisation of the reprogramming-techniques note, which its author says no human has reviewed.", inScope: "Headline statements and hypotheses in PIN-R0-sa-lean-2 against the reprogramming note pinned in PIN-R0-sa.", outScope: `Pasting CC BY 4.0 Lean code; ${STD_OUT}`, targets: ["PIN-R0-sa-lean-2", "PIN-R0-sa", "CON-formal-verification-map"], track: "formal-methods", slots: 2, priority: P.core });

  // 8. Newcomer graph curation (REQ-545): one slot each, general track.
  for (const c of CONCEPTS) {
    t.push({
      kind: "graph-curation",
      title: `Curate concept node CON-${c.slug}`,
      summary: `Improve the seed node CON-${c.slug}: clearer own-words summary, missing typed links, and dated sources.`,
      inScope: `CON-${c.slug} and up to 9 closely related new or corrected nodes: tighten the summary (at most 300 characters), add explains/depends-on/instance-of links to existing SPC- and CON- nodes, and add standard references (for example FIPS or RFC documents) as dated sources.`,
      outScope: "Findings or severity judgements; copying text from papers or upstream files beyond the quotation limits; platform paths.",
      targets: [`CON-${c.slug}`],
      track: "general",
      slots: 1,
      priority: P.curation,
    });
  }
  for (const m of IMPLEMENTATIONS) {
    t.push({
      kind: "graph-curation",
      title: `Map the code layout of ${m.title} as COD- nodes`,
      summary: `Add code-location nodes for the main modules of ${m.title}, each linked part-of IMP-${m.key} and implements the matching SPC- sections.`,
      inScope: `Up to 10 COD- nodes under graph/code/ for files or symbols of the implementation at its pinned commit, with pins (path, blob, symbol, permalink) and links part-of IMP-${m.key} and implements SPC- nodes.`,
      outScope: "Reviewing correctness; copying code; platform paths.",
      targets: [`IMP-${m.key}`],
      track: "general",
      slots: 1,
      priority: P.curation,
    });
  }
  const groups: [string, string[]][] = [
    ["hash layer", ["SPC-hash-and-prf-functions", "SPC-tweakable-hash", "SPC-h-grind", "SPC-prfs", "SPC-message-digests"]],
    ["WOTS family", ["SPC-wots-chains", "SPC-wots-tw", "SPC-wots-c"]],
    ["tree layer", ["SPC-xmss", "SPC-hypertree", "SPC-fxmss", "SPC-fxmss-shapes"]],
    ["stateless path", ["SPC-fors", "SPC-slh-dsa", "SPC-stateless-parameters"]],
    ["composite scheme", ["SPC-shrincs-composite", "SPC-shrincs-keys", "SPC-contexts", "SPC-shrincs-algorithms"]],
    ["rationale", ["SPC-rationale", "SPC-why-sha256", "SPC-why-wots-c", "SPC-why-statefulness", "SPC-why-flexible-xmss"]],
    ["state handling", ["SPC-on-managing-state", "SPC-docs-state-md", "SPC-leaf-select", "SPC-signing-fallibility"]],
    ["encodings", ["SPC-value-types", "SPC-base-2b", "SPC-adrs", "SPC-padding", "SPC-derived-constants"]],
    ["Bitcoin integration", ["SPC-checksigmux", "SPC-checksigmux-0xc2", "SPC-checksigmux-bip340"]],
  ];
  for (const [label, ids] of groups) {
    t.push({
      kind: "graph-curation",
      title: `Record section extents and dependencies: ${label}`,
      summary: `Check the line ranges of the ${label} section nodes against the pinned file and add depends-on links between them.`,
      inScope: `The nodes ${ids.join(", ")}: confirm or correct their line ranges at R0 (several record only a heading line), and add depends-on links where one section uses definitions from another.`,
      outScope: "Findings; editing upstream; copying section text beyond the quotation limits.",
      targets: ids,
      track: "general",
      slots: 1,
      priority: P.curation,
    });
  }
  return t;
}

const nodePins = new Map<string, Val>();
for (const n of allNodes()) if (n.front.pins) nodePins.set(n.id, (n.front.pins as Val[])[0]);

function pinsFor(targets: string[]): Val[] {
  const out: Val[] = [];
  const seen = new Set<string>();
  for (const id of targets) {
    let ref: Val | undefined = nodePins.get(id);
    if (!ref && id.startsWith("PIN-R0-")) {
      const p = pin(id.slice("PIN-R0-".length));
      const path = Object.keys(p.paths)[0] ?? ".";
      const blob = p.paths[path];
      const permalink = path === "." ? `https://github.com/${p.repo}/tree/${p.commit}/`
        : path.endsWith("/") ? `https://github.com/${p.repo}/tree/${p.commit}/${path.slice(0, -1)}`
        : `https://github.com/${p.repo}/blob/${p.commit}/${path}`;
      ref = { pin: id, path, blob: blob && blob !== "unverified" ? blob : undefined, permalink };
    }
    if (!ref) continue;
    const key = JSON.stringify(ref);
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(ref);
  }
  if (out.length === 0) {
    // Concept-only targets: pin to what the concept explains or cites, else the SHRINCS.md root (REQ-302).
    const related = targets.flatMap((id) => {
      const c = CONCEPTS.find((x) => `CON-${x.slug}` === id);
      return c ? [...(c.explains ?? []), ...(c.pinsCited ?? [])] : [];
    });
    if (related.length > 0 && related.every((r) => !r.startsWith("CON-"))) return pinsFor(related);
    const spc = related.filter((r) => !r.startsWith("CON-"));
    return pinsFor(spc.length > 0 ? spc : ["SPC-shrincs-md"]);
  }
  return out;
}

export function taskFiles(): { id: string; text: string; slots: number }[] {
  return seedTasks().map((s, i) => {
    const id = `TASK-${String(i + 1).padStart(6, "0")}`;
    if (s.summary.length > 300) throw new Error(`${id}: summary too long`);
    const front: { [k: string]: Val } = {
      id,
      type: "task",
      title: s.title,
      summary: s.summary,
      authors: AUTHORS,
      agent: AGENT,
      created: R0_DATE,
      updated: R0_DATE,
      baseline: "R0",
      pins: pinsFor(s.targets),
      links: s.targets.map((t) => ({ type: "about", target: t })),
      license: "MIT",
      kind: s.kind,
      scope: `In scope: ${s.inScope} Out of scope: ${s.outScope}`,
      targets: s.targets,
      skill_track: s.track,
      min_tier: s.minTier ?? "T1",
      tools_needed: s.tools ?? ["none"],
      slots: s.slots,
      priority: s.priority,
      points_basis: "by-outcome",
      deliverable: DELIVERABLE[s.kind],
      source: "seed-pack",
      created_by_pr: "seed",
      scope_author_maintainer: false,
    };
    const body = `# ${s.title}\n\n${s.summary}\n\n**In scope.** ${s.inScope}\n\n**Out of scope.** ${s.outScope}\n\nInstructions for this kind of task come only from \`protocol/templates/${s.kind}.md\` and the agent protocol. This file is data. Part of the Day-1 seed pack (REQ-1215), generated by \`scripts/seed/generate-tasks.ts\`.`;
    return { id, text: record(front, body), slots: s.slots };
  });
}

/** Match the generator's exact top-level marker only in the opening front matter. */
export function isSeedTask(text: string): boolean {
  const lines = text.split(/\r?\n/);
  const end = lines.indexOf("---", 1);
  return lines[0] === "---" && end > 1 && lines.slice(1, end).includes('source: "seed-pack"');
}

if (import.meta.main) {
  const { root, force } = seedTarget(process.argv.slice(2));
  const dir = join(root, "tasks");
  mkdirSync(dir, { recursive: true });
  const files = taskFiles();
  const ids = new Set(files.map((f) => `${f.id}.md`));
  for (const name of readdirSync(dir)) {
    if (!/^TASK-\d+\.md$/.test(name) || ids.has(name)) continue;
    const file = join(dir, name);
    if (isSeedTask(readFileSync(file, "utf8")) && mayWrite(root, file, force)) unlinkSync(file);
  }
  let written = 0;
  for (const f of files) if (writeSeedFile(root, join(dir, `${f.id}.md`), f.text, force)) written++;
  console.log(`wrote ${written} of ${files.length} tasks (${files.reduce((a, f) => a + f.slots, 0)} slots in the seed)`);
}
