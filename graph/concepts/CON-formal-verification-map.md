---
id: "CON-formal-verification-map"
type: "concept"
title: "Map of formal work on SHRINCS"
summary: "Which machine-checked artifacts cover which part of SHRINCS at R4: primary Tier-1 libshrincs (C + VST + SSProve WOTS+C on main, SSProve review tutorial, 8-byte H_grind PR, and ssprove/shrincs-rom full-SHRINCS classical-ROM branch) alongside two unmerged Lean 4 drafts."
authors: [6456095, 3104223]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-10"
updated: "2026-12-14"
links:
  - type: "cites"
    target: "PIN-R4-libshrincs"
  - type: "cites"
    target: "PIN-R4-libshrincs-tutorial"
  - type: "cites"
    target: "PIN-R4-libshrincs-hgrind"
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
  - type: "cites"
    target: "PIN-R4-sa-lean-1"
  - type: "cites"
    target: "PIN-R4-sa-lean-2"
  - type: "cites"
    target: "CON-security-analysis-map"
  - type: "cites"
    target: "CON-wots-c"
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
  - url: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v"
    accessed: "2026-12-14"
  - url: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.pdf"
    accessed: "2026-12-14"
  - url: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v"
    accessed: "2026-12-14"
  - url: "https://github.com/SHRINCS/Security-Analysis/tree/3c915682f2332b92809ea1cadaa1004485d59e38"
    accessed: "2026-12-10"
  - url: "https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034"
    accessed: "2026-12-10"
license: "MIT"
---

# Map of formal work on SHRINCS

| Artifact (pin) | Prover | What it covers | Revision and status |
|---|---|---|---|
| `SHRINCS/libshrincs` `main` (`PIN-R4-libshrincs`) | Rocq 9.2 + VST + SSProve | **Tier-1 primary target:** handwritten C WOTS+C leaf and SHA-256 (`src/*.c`), VST Clight refinement (~6,200 lines), shared Rocq spec (~2,700 lines) and SSProve `KOTS_vc_game` six-game reduction (~13,400 lines) | Author-side (`remix7531` and Jonas Nick); targets BIP commit `86cfca6` (4-byte `H_grind` padding) |
| `SHRINCS/libshrincs` `tutorial` (`PIN-R4-libshrincs-tutorial`) | Rocq 9.2 / SSProve guide | Step-by-step review tutorial (`docs/SSPROVE_SECURITY_REVIEW.pdf` and `.tex`) reproducing the `KOTS_vc_game` experiment, six hash games and theorem boundaries | Linked by the 2026-12-14 Blockstream post; sits 44 commits behind `main` (`0c572e74`) |
| `SHRINCS/libshrincs` `hgrind-padding` (`PIN-R4-libshrincs-hgrind`) | Rocq 9.2 + VST + SSProve | Updates WOTS+C `H_grind` zero padding from 4 bytes to 8 bytes across C, VST, SSProve and KAT vectors | Open upstream `SHRINCS/libshrincs PR 1` by `conduition`, unmerged (`db679c57`) |
| `SHRINCS/libshrincs` `ssprove/shrincs-rom` (`PIN-R4-libshrincs-full`) | Rocq 9.2 + SSProve | Full SHRINCS (`shrincs_fxmss_correct_and_secure`, `shrincs_full_correct_and_secure`) and ten standalone classical-ROM primitive bounds (`shrincs_itsr_rom_numeric_bound`, `wots_c_grind_rom_bound`, `shrincs_fors_dspr_rom_bound`, ...) | Upstream branch under review (blog post Note 2); targets BIP commit `4fe68e3` (170 behind `4a01ad5`); C/VST still WOTS+C only |
| Lean draft 1 (`PIN-R4-sa-lean-1`) | Lean 4 + VCVio | The three earlier analysis papers (main analysis, ITSR, undetectability) | Open, unmerged draft (`SHRINCS/Security-Analysis PR 1`) from a personal fork; AI-generated |
| Lean draft 2 (`PIN-R4-sa-lean-2`) | Lean 4 | The QROM reprogramming-techniques note | Open draft (`SHRINCS/Security-Analysis PR 2`); AI-generated, not human-reviewed |

**What remains unverified or requires adversarial cross-review at R4.** Neither `libshrincs` `main` nor `ssprove/shrincs-rom` models QROM superposition adversaries, reduction running times in QROM, or C/VST implementations of FXMSS, FORS and the SLH-DSA hypertree. Both `libshrincs` and the Lean 4 drafts were produced primarily with LLMs; as the Blockstream post documents, four of `libshrincs`'s six earlier hash assumptions were discovered late to be trivially breakable with probability 1 by two-line adversaries. Human and multi-agent cross-review therefore concentrates on game definitions, oracle restrictions, spec drift (`86cfca6` and `4fe68e3` vs `4a01ad5`), ROM composability across shared SHA-256 calls, and the CompCert-to-GCC/Clang C boundary.
