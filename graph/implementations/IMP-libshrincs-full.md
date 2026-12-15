---
id: "IMP-libshrincs-full"
type: "implementation"
title: "libshrincs full-SHRINCS and FXMSS Rocq/SSProve development (ssprove/shrincs-rom)"
summary: "Author-side Rocq 9.2 + SSProve specification and classical-ROM reduction branch covering full SHRINCS (WOTS+C, stateful FXMSS, stateless SLH-DSA) and ten primitive ROM bounds at spec commit 4fe68e3."
authors: [6456095]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
baseline: "R4"
pins:
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/theorem.v"
    blob: "710bd04adfbd5458fadc72343a7237a306c852a5"
    lines: "41-380"
    symbol: "shrincs_fxmss_correct_and_secure; shrincs_full_correct_and_secure; shrincs_itsr_rom_numeric_bound"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v#L41-L380"
  - pin: "PIN-R4-libshrincs-full"
    path: "proof/spec.v"
    blob: "720ac3c13c19e078a6d648536f3113fff2d744ad"
    lines: "1-350"
    symbol: "full SHRINCS Rocq transcription at spec 4fe68e3"
    permalink: "https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v#L1-L350"
links:
  - type: "cites"
    target: "PIN-R4-libshrincs-full"
    note: "pin of the ssprove/shrincs-rom full-SHRINCS branch"
  - type: "cites"
    target: "IMP-libshrincs"
    note: "extends the WOTS+C leaf development on main"
  - type: "implements"
    target: "SPC-shrincs-composite"
    note: "full SHRINCS Rocq functional model and classical-ROM reduction at spec commit 4fe68e3"
  - type: "implements"
    target: "SPC-fxmss-shapes"
    note: "stateful FXMSS Rocq model and reduction"
  - type: "implements"
    target: "SPC-slh-dsa"
    note: "stateless SLH-DSA Rocq model and ITSR/DSPR ROM bounds"
  - type: "cites"
    target: "CON-formal-verification-map"
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
license: "MIT"
---

# libshrincs full-SHRINCS and FXMSS Rocq/SSProve development (ssprove/shrincs-rom)

Upstream branch `ssprove/shrincs-rom` of `SHRINCS/libshrincs` at `8d3798fe60f03e12ad71669e55e1e993d7737029` (`PIN-R4-libshrincs-full`), identified in Note 2 of the Blockstream Research announcement (2026-12-14) as the full SHRINCS proof development currently under review.

- **Scope:** Transcribes full SHRINCS (`proof/spec.v`, 47.9 KB) from `SHRINCS/shrincs-bip` commit `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291` (170 commits behind `4a01ad5`), and states 14 theorems in `proof/theorem.v` covering WOTS+C, stateful FXMSS (`shrincs_fxmss_correct_and_secure`), full dual-path SHRINCS (`shrincs_full_correct_and_secure`, modeling only `H_msg_sf` as a random oracle), C SHA-256, and ten separate classical-ROM primitive bounds (`shrincs_smtcr_rom_bound`, `shrincs_smpre_rom_bound`, `shrincs_smud_rom_bound`, `wots_c_grind_rom_bound`, `shrincs_prfs_rom_bound`, `fxmss_grind_rom_bound`, `shrincs_tcrx_rom_bound`, `shrincs_itsr_rom_bound`, `shrincs_itsr_rom_numeric_bound`, `shrincs_fors_dspr_rom_bound`).
- **Caution:** The C library and VST proofs on this branch still cover only WOTS+C and SHA-256, and the ten standalone primitive ROM bounds treat outside-class `EVAL` queries as free while `shrincs_full_correct_and_secure` models only `H_msg_sf` as a random oracle.

Nothing from this repository is copied into shrincs.review.
