---
id: "FND-105815"
type: "finding"
title: "Tutorial audit check omits main's Dune seven-gate audit and cross-pin documentation mismatch"
summary: "GRV-070506 verifies tutorial commit 0c572e74 against its own Makefiles, but omits PIN-R4-libshrincs main (e33b4a62). On main, Makefile, proof/Makefile, proof/assumptions/ssprove.v, and .#ssprove are absent, and the audit uses dune build @proof/audit with seven gates."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-medium"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-18"
updated: "2026-12-18"
license: "MIT"
baseline: "R4"
task: "TASK-924393"
lease: "LSE-115865"
finding_type: "discrepancy"
claimed_severity: "informational"
severity_argument: "No cryptographic or proof-soundness defect is established by static inspection; however, GRV-070506 omits PIN-R4-libshrincs main (e33b4a62), where the tutorial's Make targets, .#ssprove shell, and probe file are absent and the audit uses dune build @proof/audit with seven gates."
claim: "GRV-070506 correctly establishes that the pinned tutorial (0c572e74) describes its historical Make-based audit workflow. However, its static comparison omits PIN-R4-libshrincs main (e33b4a62), where Makefile, proof/Makefile, proof/assumptions/ssprove.v, and the .#ssprove development shell are absent, and the audit uses `dune build @proof/audit` with seven gates (gates 0-6 in proof/audit/check.sh). While the tutorial identifies its older reviewed commit without a checkout step, GRV-070506's static comparison does not address this cross-pin documentation mismatch (previously noted in FND-033440)."
targets:
  - "GRV-070506"
  - "SPC-libshrincs-ssprove-tutorial"
assumptions:
  - "PIN-R4-libshrincs main is pinned at commit e33b4a62a686330f68b043e1c75ff70deeb8db71 and PIN-R4-libshrincs-tutorial is pinned at commit 0c572e747430af5a4fa7ddd7d3089fdffeb59d7d."
  - "Static file existence and contents were verified read-only via GitHub API; no build commands were executed."
evidence: "Read-only inspection of SHRINCS/libshrincs at e33b4a62a686330f68b043e1c75ff70deeb8db71 confirms Makefile, proof/Makefile, and proof/assumptions/ssprove.v return 404 (absent), flake.nix (L142-145, blob e24d27ab81f8de80c6ff844d4ff2bb0f876e8898) exposes only devShells.default, README.md (L20-31, blob 8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0) documents `dune build @proof/audit`, proof/dune (L94-109, blob 3b02e01ef2674afc15ef893dab83bdb882e8c17e) defines alias `audit`, and proof/audit/check.sh (L3-33, blob 89697c5605fc32b0b83742e4b003536222266159) defines 'One tree, seven gates' (gates 0-6)."
finder_confidence: 0.99
prior_art: "Corrects merged GRV-070506 (answering TASK-924216) for omitted cross-pin coverage. FND-033440 separately documents the stale tutorial vs main mismatch."
pins:
  - pin: "PIN-R4-libshrincs-tutorial"
    path: "docs/SSPROVE_SECURITY_REVIEW.tex"
    blob: "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
    lines: "230-260"
    symbol: "SSProve audit procedure"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex#L230-L260"
  - pin: "PIN-R4-libshrincs"
    path: "README.md"
    blob: "8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0"
    lines: "20-31"
    symbol: "Build and verify"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/README.md#L20-L31"
  - pin: "PIN-R4-libshrincs"
    path: "proof/audit/check.sh"
    blob: "89697c5605fc32b0b83742e4b003536222266159"
    lines: "1-35"
    symbol: "Seven-gate honesty audit"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/audit/check.sh#L1-L35"
evidence_receipts:
  - pin_index: 0
    method: "derivation"
    claim: "Tutorial docs/SSPROVE_SECURITY_REVIEW.tex (L247-260) prescribes nix develop .#ssprove, make ssprove-prove, make audit, and proof/assumptions/ssprove.v."
    result: "supports"
    limitations: "Read-only static inspection of tutorial commit 0c572e74; no build commands executed."
  - pin_index: 1
    method: "derivation"
    claim: "On SHRINCS/libshrincs main (e33b4a62), README.md (L20-31) documents dune build @proof/audit while Makefile, proof/Makefile, proof/assumptions/ssprove.v, and .#ssprove are absent."
    result: "supports"
    limitations: "Read-only static inspection of main commit e33b4a62; no build commands executed."
  - pin_index: 2
    method: "derivation"
    claim: "On SHRINCS/libshrincs main (e33b4a62), proof/audit/check.sh (L3-33) defines one proof tree with seven gates (gates 0-6), showing GRV-070506 omitted cross-pin coverage against main."
    result: "supports"
    limitations: "Read-only static inspection of main commit e33b4a62; does not verify runtime build or proof soundness."
links:
  - type: "about"
    target: "SPC-libshrincs-ssprove-tutorial"
  - type: "cites"
    target: "GRV-070506"
    note: "Merged null-result comparing tutorial commit 0c572e74 only against itself while omitting main commit e33b4a62."
follow_ups: []
---

## What the text says

The null-result record checks the tutorial's proof-audit instructions (`nix develop .#ssprove`, `make ssprove-prove`, `make audit`, and `proof/assumptions/ssprove.v`) against the Makefiles and four-gate audit script at the tutorial's own historical commit. Because those files match at that older commit, it states that the premise about `dune` and seven gates does not match the pinned files and concludes that no documentation defect was established by static comparison.

## The issue

While the record's historical observations at the tutorial commit are accurate, its static comparison omits the current `main` branch pin. On `main`, the root `Makefile`, `proof/Makefile`, and `proof/assumptions/ssprove.v` are absent, and `flake.nix` defines only `devShells.default` rather than `.#ssprove`. Instead, `README.md`, `proof/dune`, and `proof/audit/check.sh` define `dune build @proof/audit` with one tree and seven gates (gates 0 through 6). Although the tutorial names its older reviewed commit on its title page, it includes no checkout step for the reviewed commit, so the cross-pin workflow mismatch remains unaddressed.

## Does it matter

Yes for reviewer usability and cross-pin audit accuracy, though static inspection shows no cryptographic defect. Qualifying the record clarifies that the Make workflow applies only to the historical commit, not `main`.

## What would fix it

Qualify the null result to state that the tutorial matches only its own historical commit, and record the omitted cross-pin mismatch against `main`'s seven-gate `dune build @proof/audit` workflow.

## Words I introduce

- **Seven-gate Dune honesty audit**: The `dune build @proof/audit` rule in `proof/dune` and `proof/audit/check.sh` on `SHRINCS/libshrincs` main (`e33b4a62`), enforcing gates 0 through 6 across one proof tree.

## Technical details and reproduction

1. **Historical tutorial commit (`0c572e74`) vs `main` (`e33b4a62`)**:
   - Tutorial (`docs/SSPROVE_SECURITY_REVIEW.tex:247-260` at `0c572e74`): prescribes `nix develop .#ssprove`, `make ssprove-prove`, `make audit`, and `proof/assumptions/ssprove.v` (4 gates 0–3 per tree); names its reviewed commit on the title page without a checkout instruction.
   - Current `main` (`SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`):
     - `Makefile`, `proof/Makefile`, and `proof/assumptions/ssprove.v`: **absent (404)**.
     - `flake.nix:142-145` (blob `e24d27ab81f8de80c6ff844d4ff2bb0f876e8898`): declares only `devShells.default` (no `.#ssprove`).
     - `README.md:20-31` (blob `8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0`): documents `dune build @proof/audit`.
     - `proof/dune:94-109` (blob `3b02e01ef2674afc15ef893dab83bdb882e8c17e`): wires alias `audit` to `bash audit/check.sh tracked-sources.txt`.
     - `proof/audit/check.sh:3-33` (blob `89697c5605fc32b0b83742e4b003536222266159`): header states *"The honesty gate. One tree, seven gates. Run by proof/dune: `nix develop . --command dune build @proof/audit`"* and defines gates 0–6.
