#!/usr/bin/env bun
// Generates baseline/R0/PIN-R0-<key>.md, baseline/CURRENT and baseline/THIRD_PARTY.md from scripts/seed/pins.ts.
// Deterministic: same input, same bytes. Usage: bun scripts/seed/generate-baseline.ts [repoRoot [--force]]
import { mkdirSync } from "node:fs";
import { seedTarget, writeSeedFile } from "./guard.ts";
import { join } from "node:path";
import { PINS, R0_DATE, type PinData } from "./pins.ts";
import { record } from "./yaml.ts";

function permalinks(p: PinData): string[] {
  const out = [`- Repository at the pinned commit: https://github.com/${p.repo}/tree/${p.commit}`];
  for (const path of Object.keys(p.paths)) {
    if (path.includes("*") || path.endsWith("/") || path.endsWith(".csv")) continue;
    out.push(`- \`${path}\`: https://github.com/${p.repo}/blob/${p.commit}/${path}`);
  }
  for (const path of Object.keys(p.paths).filter((x) => x.endsWith("/"))) {
    out.push(`- \`${path}\`: https://github.com/${p.repo}/tree/${p.commit}/${path.slice(0, -1)}`);
  }
  return out;
}

export function pinFile(p: PinData): string {
  const id = `PIN-R0-${p.key}`;
  const front = {
    id,
    type: "baseline-pin",
    title: p.title,
    summary: p.summary,
    key: p.key,
    baseline: "R0",
    role: p.role,
    repo: p.repo,
    commit: p.commit,
    object_format: p.commit.length === 64 ? "sha256" : "sha1",
    paths: p.paths,
    license: p.license,
    family: p.family,
    tier: p.tier,
    bip_window: p.bip_window,
    adapter: null,
    constant_time_claim: p.constant_time_claim,
    date_pinned: R0_DATE,
    citation: p.citation,
    unverified: p.unverified,
  };
  const pathRows = Object.entries(p.paths).map(([k, v]) => `| \`${k}\` | ${v === "unverified" ? "unverified (docs/02 gives no hash)" : `\`${v}\``} |`);
  const body = [
    `# ${id}: ${p.title}`,
    "",
    p.description,
    "",
    "## Pin",
    "",
    `- Repository: \`${p.repo}\`${p.branch ? ` (branch \`${p.branch}\`)` : ""}`,
    `- Commit: \`${p.commit}\` (${p.commit.length === 64 ? "SHA-256 object format, 64 hex digits" : "SHA-1 object format, 40 hex digits"})`,
    `- Role in this review: ${p.role}`,
    `- Family: ${p.family === "-" ? "not an implementation family" : p.family}${p.tier ? `; tier ${p.tier}` : ""}`,
    `- BIP window: ${p.bip_window}`,
    `- Constant-time claim: ${p.constant_time_claim ? "yes" : "no (timing side-channel claims are out of scope while this is false, 01 §3.5)"}`,
    p.never_run ? "- **Never run** anything prebuilt from this repository." : "",
    "",
    ...(pathRows.length
      ? ["## Paths", "", "| Path | Blob or SHA-256 |", "|---|---|", ...pathRows, ""]
      : ["## Paths", "", "docs/02 lists no individual paths for this pin; the whole tree at the commit is the reference.", ""]),
    "## Permalinks",
    "",
    ...permalinks(p),
    "",
    "## License",
    "",
    `Upstream license as stated: \`${p.license}\`. ${p.licenseNote}`,
    "",
    "Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).",
    "",
    `## Attribution (Template ${p.template}, docs/02 §3.3)`,
    "",
    `> ${p.attribution}`,
    "",
    ...(p.citation
      ? [
          "## External citation: the academic paper",
          "",
          "The paper this BIP derives from is recorded here as citation metadata, not as a pin, because an ePrint revision has no commit ID (REQ-1104). Its revision, archive URL and PDF hash are not yet verified and must be filled in by the Phase 1 bootstrap.",
          "",
        ]
      : []),
    p.unverified.length ? `Fields marked unverified: ${p.unverified.map((u) => `\`${u}\``).join(", ")}. They need checking against upstream before any finding relies on them.` : "All front-matter values are restated from docs/02.",
  ]
    .filter((l, i, a) => !(l === "" && a[i - 1] === ""))
    .join("\n");
  // A public SHA-256 fingerprint keyed "keygen.csv" trips gitleaks' generic-api-key rule; mark it as reviewed.
  return record(front, body).replace(/^(\s*"keygen\.csv": "[0-9a-f]{64}")$/m, "$1 # gitleaks:allow (public fingerprint)");
}

function thirdParty(): string {
  const byTemplate = (t: string) => PINS.filter((p) => p.template === t);
  const line = (p: PinData) => `- **PIN-R0-${p.key}** (\`${p.license}\`): ${p.attribution}`;
  return `# Third-party material: attribution and license record

Everything in this repository is MIT-licensed project work (C2, C10, REQ-1319). **Nothing upstream is vendored.**
Every SHRINCS-related artifact below is *linked and pinned* by full commit hash in \`baseline/R0/\`. No upstream
files, generated \`V-up\` test-vector rows, PDFs, proofs or images are committed to git (C17, REQ-314, REQ-334).
Upstream code runs only inside isolated, no-network CI runners at build time.

Attribution lines use the templates of docs/02 §3.3 (our own wording, MIT).

## Recognised in-document grant: \`CC0-1.0 OR MIT\`

\`SHRINCS.md\` in \`SHRINCS/shrincs-bip\` at \`5a6878a03bb9e7be713b310f3d7ca31d8a05ec14\` declares the licence
\`CC0-1.0 OR MIT\` in its header (line 13). Its Copyright section (line 3269) applies that grant to the document
and to "the SHRINCS reference code", which covers \`impl/shrincs.py\` (PIN-R0-bip-impl). The repository has no
LICENSE file and the GitHub API reports no licence. This project formally recognises the grant (Q-B3) while keeping
strict no-vendoring hygiene (C17). Practical effect:

- attributed quotations from \`SHRINCS.md\` and \`impl/shrincs.py\` of at most 300 words each and 800 words per
  finding or node, in a blockquote or fenced quote followed by Template A (REQ-314);
- our clean executable model may follow the spec text without copyright taint (REQ-337).

\`CHECKSIGMUX\` (PIN-R0-csm) carries an in-document BSD-3-Clause notice and is quoted under the same 300/800 limits
with Template A, naming BSD-3-Clause and implying no endorsement.

Files in \`SHRINCS/shrincs-bip\` without their own statement (\`docs/state.md\`, \`gen_test_vectors.py\`, \`tests/**\`,
scripts) are treated as unlicensed: at most 50 words per quotation and 150 per node, Template A.
CC BY 4.0 sources (\`sa\`, \`sa-lean-1\`, \`sa-lean-2\`) are limited to 50/150 words and always use Template B; their
Lean code is referenced by imported identifier only and never pasted or adapted.

## Template A: link-and-pin, in-document licence or no licence

${byTemplate("A").map(line).join("\n")}

## Template B: CC BY 4.0

${byTemplate("B").map(line).join("\n")}

## Template C: MIT and CC0 dependencies

${byTemplate("C").map(line).join("\n")}

## Template D: Apache-2.0 (and copyleft courtesy credit)

${byTemplate("D").map(line).join("\n")}

\`famC-quip\` is AGPL-3.0: it is listed for inventory only and is never vendored, built or run.

## External citation (not a pin)

- ePrint 2025/2203, https://eprint.iacr.org/2025/2203. Revision, archive URL and PDF SHA-256: unverified, to be
  recorded at bootstrap (metadata block on PIN-R0-bip).

## Toolchains (installed at build time, never vendored)

| Tool | Licence | Use |
|---|---|---|
| Rocq 9.2 | LGPL-2.1 | \`rocq-build\` / \`rocq-check\` (LATER) |
| SSProve | MIT | Rocq libraries for game-based proofs (LATER) |
| MathComp | CeCILL-B (unverified) | Rocq libraries (LATER) |
| Lean 4, Mathlib, VCVio | Apache-2.0 | \`lean-build\` / \`lean-check\` (LATER) |
| CompCert (\`clightgen\`), VST | INRIA non-commercial | **Excluded from CI by default** (Q-L3) |

Standards and papers (FIPS 180-4, FIPS 205, RFC 2104, RFC 8017, RFC 8391, RFC 8554, ePrint papers) are cited by
link only.

## Platform dependencies

npm packages used by the platform code keep their own licences inside \`node_modules\` (installed, not committed);
\`bun.lock\` pins them.
`;
}

if (import.meta.main) {
  const { root, force } = seedTarget(process.argv.slice(2));
  const dir = join(root, "baseline", "R0");
  mkdirSync(dir, { recursive: true });
  let written = 0;
  for (const p of PINS) if (writeSeedFile(root, join(dir, `PIN-R0-${p.key}.md`), pinFile(p), force)) written++;
  writeSeedFile(root, join(root, "baseline", "CURRENT"), "R0\n", force);
  writeSeedFile(root, join(root, "baseline", "THIRD_PARTY.md"), thirdParty(), force);
  console.log(`wrote ${written} of ${PINS.length} pins`);
}
