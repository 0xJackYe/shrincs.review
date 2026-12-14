#!/usr/bin/env bun
// Generates the knowledge-graph seed nodes under graph/ (SPC-, CON-, IMP-). Deterministic.
// Usage: bun scripts/seed/generate-graph.ts [repoRoot [--force]]
import { mkdirSync } from "node:fs";
import { seedTarget, writeSeedFile } from "./guard.ts";
import { join } from "node:path";
import { CONCEPTS, IMPLEMENTATIONS, PRIOR_ART, SPC_SECTIONS } from "./graph-data.ts";
import { BIP_COMMIT, blobUrl, CSM_COMMIT, pin, R0_DATE, SHRINCS_MD_BLOB } from "./pins.ts";
import { record, type Val } from "./yaml.ts";

export const AGENT = { tool: "claude-code", model: "claude-opus-5-5", autonomy: "supervised", operator_reviewed: false, protocol_version: "0.1.0" };
export const AUTHORS = [6456095];

type Node = { dir: string; id: string; front: { [k: string]: Val }; body: string };

function common(id: string, type: string, title: string, summary: string): { [k: string]: Val } {
  if (summary.length > 300) throw new Error(`${id}: summary over 300 chars`);
  return { id, type, title, summary, authors: AUTHORS, agent: AGENT, created: R0_DATE, updated: R0_DATE };
}

const BIP_REPO = "SHRINCS/shrincs-bip";
const CSM_REPO = "pqc-workgroup/CHECKSIGMUX";

function spcNodes(): Node[] {
  const out: Node[] = [];
  out.push({
    dir: "graph/spec",
    id: "SPC-shrincs-md",
    front: {
      ...common("SPC-shrincs-md", "spec-section", "SHRINCS.md (the BIP draft, whole document)", "Root node of the SHRINCS specification at baseline R0: the draft BIP text in SHRINCS/shrincs-bip, 3,310 lines. Every SHRINCS.md section node is part of it."),
      baseline: "R0",
      pins: [{ pin: "PIN-R0-bip", path: "SHRINCS.md", blob: SHRINCS_MD_BLOB, lines: "1-3310", permalink: blobUrl(BIP_REPO, BIP_COMMIT, "SHRINCS.md") }],
      links: [{ type: "part-of", target: "PIN-R0-bip", note: "spec root of this pin (01 §11.4)" }],
      license: "MIT",
    },
    body: "# SHRINCS.md at R0\n\nRoot of the specification part of the knowledge graph. Section nodes link here with `part-of`. Line numbers on section nodes refer to this blob. For the authoritative wording, read the pinned file; this node only describes its structure, in our own words.\n\nCompanion document of the same pin: `SPC-docs-state-md`.",
  });
  for (const s of SPC_SECTIONS) {
    const id = `SPC-${s.slug}`;
    const single = !s.lines.includes("-");
    out.push({
      dir: "graph/spec",
      id,
      front: {
        ...common(id, "spec-section", `SHRINCS.md: ${s.title}`, s.summary),
        baseline: "R0",
        pins: [{ pin: "PIN-R0-bip", path: "SHRINCS.md", blob: SHRINCS_MD_BLOB, lines: s.lines, permalink: blobUrl(BIP_REPO, BIP_COMMIT, "SHRINCS.md", s.lines) }],
        links: [{ type: "part-of", target: "SPC-shrincs-md" }],
        license: "MIT",
      },
      body: `# ${s.title}\n\n${s.summary}\n\n- Location: \`SHRINCS.md\` ${single ? `heading at line ${s.lines} (the extent of the section is not recorded in docs/02 and is unverified)` : `lines ${s.lines}`} at R0.\n- Review track: ${s.track}.\n\nThis description is our own summary and makes no judgement about correctness. Read the pinned text before relying on it.`,
    });
  }
  out.push({
    dir: "graph/spec",
    id: "SPC-docs-state-md",
    front: {
      ...common("SPC-docs-state-md", "spec-section", "docs/state.md: caller state-management guidance", "Companion note in the BIP repository on how callers should manage signer state. Bitcoin operational state reuse (RBF, PSBT retries, backup split-brain) is in launch review scope."),
      baseline: "R0",
      pins: [{ pin: "PIN-R0-bip", path: "docs/state.md", permalink: blobUrl(BIP_REPO, BIP_COMMIT, "docs/state.md") }],
      links: [{ type: "part-of", target: "SPC-shrincs-md", note: "same pin (PIN-R0-bip); companion document, see ADR 3003" }],
      license: "MIT",
    },
    body: "# docs/state.md\n\nState-management guidance for callers, pinned with the BIP draft. Its blob ID is not recorded in docs/02 (unverified). The file carries no license statement of its own, so quotations are limited to 50 words each and 150 per node.\n\nIn launch scope (01 §3.5): Replace-By-Fee bumps, PSBT multi-round signing retries, hardware-wallet disconnects and watchtower or backup split-brain, and missing HD derivation or `pk_seed` reuse across outputs.",
  });
  out.push({
    dir: "graph/spec",
    id: "SPC-checksigmux",
    front: {
      ...common("SPC-checksigmux", "spec-section", "CHECKSIGMUX drafts (whole repository)", "Root node for the CHECKSIGMUX Bitcoin integration drafts at baseline R0 (SHA-256 object format repository)."),
      baseline: "R0",
      pins: [
        { pin: "PIN-R0-csm", path: "leaf-version-0xc2.mediawiki", permalink: blobUrl(CSM_REPO, CSM_COMMIT, "leaf-version-0xc2.mediawiki") },
        { pin: "PIN-R0-csm", path: "schnorr-bip340.mediawiki", permalink: blobUrl(CSM_REPO, CSM_COMMIT, "schnorr-bip340.mediawiki") },
      ],
      links: [{ type: "part-of", target: "PIN-R0-csm", note: "spec root of this pin (01 §11.4)" }],
      license: "MIT",
    },
    body: "# CHECKSIGMUX\n\nRoot of the Bitcoin-integration part of the specification graph. The drafts are BSD-3-Clause in text; quotations follow the 300/800-word limits with Template A.",
  });
  out.push({
    dir: "graph/spec",
    id: "SPC-checksigmux-0xc2",
    front: {
      ...common("SPC-checksigmux-0xc2", "spec-section", "CHECKSIGMUX: tapscript leaf version 0xc2", "Draft tapscript leaf version 0xc2 that dispatches on a scheme flag byte. No SHRINCS flag is assigned yet. DoS cost, ctx binding and key-path exposure are in launch scope."),
      baseline: "R0",
      pins: [{ pin: "PIN-R0-csm", path: "leaf-version-0xc2.mediawiki", permalink: blobUrl(CSM_REPO, CSM_COMMIT, "leaf-version-0xc2.mediawiki") }],
      links: [{ type: "part-of", target: "SPC-checksigmux" }],
      license: "MIT",
    },
    body: "# Leaf version 0xc2\n\nIn launch review scope (01 §3.5, Q-B2): worst-case SHA-256 work per witness unit when invalid 548 to 5,778 byte witnesses are charged only after verification, whether the signature context is normatively bound to the sighash, and the quantum exposure of a P2TR key path compared with script-only outputs. Blob ID not recorded in docs/02 (unverified).",
  });
  out.push({
    dir: "graph/spec",
    id: "SPC-checksigmux-bip340",
    front: {
      ...common("SPC-checksigmux-bip340", "spec-section", "CHECKSIGMUX: BIP 340 Schnorr scheme entry", "The CHECKSIGMUX draft document describing the BIP 340 Schnorr entry of the flag-byte dispatch."),
      baseline: "R0",
      pins: [{ pin: "PIN-R0-csm", path: "schnorr-bip340.mediawiki", permalink: blobUrl(CSM_REPO, CSM_COMMIT, "schnorr-bip340.mediawiki") }],
      links: [{ type: "part-of", target: "SPC-checksigmux" }],
      license: "MIT",
    },
    body: "# Schnorr (BIP 340) entry\n\nThe existing-scheme entry of the dispatch, useful as the model a SHRINCS flag entry would follow. Blob ID not recorded in docs/02 (unverified).",
  });
  return out;
}

function conNodes(): Node[] {
  const out: Node[] = [];
  for (const c of CONCEPTS) {
    const id = `CON-${c.slug}`;
    const links: Val[] = [
      ...(c.instanceOf ?? []).map((t) => ({ type: "instance-of", target: t })),
      ...(c.explains ?? []).map((t) => ({ type: "explains", target: t })),
      ...(c.pinsCited ?? []).map((t) => ({ type: "cites", target: t })),
    ];
    out.push({
      dir: "graph/concepts",
      id,
      front: { ...common(id, "concept", c.title, c.summary), links, license: "MIT" },
      body: `# ${c.title}\n\n${c.summary}\n\nA seed concept node, written in our own words. Corrections and richer explanations are welcome as \`graph-curation\` PRs.`,
    });
  }
  for (const c of PRIOR_ART) {
    const id = `CON-${c.slug}`;
    const links: Val[] = [...(c.explains ?? []), ...(c.pinsCited ?? [])].map((t) => ({ type: "cites", target: t }));
    out.push({
      dir: "graph/concepts",
      id,
      front: { ...common(id, "concept", c.title, c.summary), links, license: "MIT" },
      body: `# ${c.title}\n\n${c.body}\n\nThis is a prior-art node (see ADR 3004): reviewers check it before claiming a finding is new. Upstream items are referenced as code spans, never as clickable links (REQ-1218).`,
    });
  }
  return out;
}

function impNodes(): Node[] {
  return IMPLEMENTATIONS.map((m) => {
    const p = pin(m.key);
    const id = `IMP-${m.key}`;
    const permalink = m.path === "." ? `https://github.com/${p.repo}/tree/${p.commit}/` : blobUrl(p.repo, p.commit, m.path);
    const pinRef: { [k: string]: Val } = { pin: `PIN-R0-${m.key}`, path: m.path, blob: m.blob, permalink };
    return {
      dir: "graph/implementations",
      id,
      front: {
        ...common(id, "implementation", m.title, m.summary),
        baseline: "R0",
        pins: [pinRef],
        links: [
          { type: "cites", target: `PIN-R0-${m.key}`, note: "the pin of this implementation (01 §11.4; see ADR 3002)" },
          { type: "implements", target: "SPC-shrincs-md", note: m.key === "libshrincs" ? "WOTS+C leaf only, at BIP commit 86cfca6" : `family ${p.family}, BIP window ${p.bip_window}` },
        ],
        license: "MIT",
      },
      body: `# ${m.title}\n\n${m.summary}\n\n- Repository: \`${p.repo}\` at \`${p.commit}\`\n- Family: ${p.family}; review tier: ${m.tier}; BIP window: ${p.bip_window}\n- Upstream license: \`${p.license}\` (see \`baseline/R0/PIN-R0-${m.key}.md\`)\n- Constant-time claim: ${p.constant_time_claim ? "yes" : "none recorded"}\n\nNothing from this implementation is copied into this repository.`,
    };
  });
}

export function allNodes(): Node[] {
  return [...spcNodes(), ...conNodes(), ...impNodes()];
}

if (import.meta.main) {
  const { root, force } = seedTarget(process.argv.slice(2));
  const nodes = allNodes();
  let written = 0;
  for (const n of nodes) {
    mkdirSync(join(root, n.dir), { recursive: true });
    const file = join(root, n.dir, `${n.id}.md`);
    if (writeSeedFile(root, file, record(n.front, n.body), force)) written++;
  }
  console.log(`wrote ${written} of ${nodes.length} graph nodes`);
}
