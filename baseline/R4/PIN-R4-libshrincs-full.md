---
id: "PIN-R4-libshrincs-full"
type: "baseline-pin"
title: "libshrincs full-SHRINCS and FXMSS Rocq/SSProve classical-ROM development (ssprove/shrincs-rom)"
summary: "Upstream branch ssprove/shrincs-rom extending libshrincs to full SHRINCS (FXMSS + SLH-DSA at spec 4fe68e3) with classical-ROM EU-CMA reductions and ten primitive ROM bounds (noted as under review in the Blockstream post)."
key: "libshrincs-full"
baseline: "R4"
role: "Formal (Rocq 9.2 + SSProve): full SHRINCS, FXMSS and classical-ROM bounds branch under review (author-side); Tier-1 cross-review"
repo: "SHRINCS/libshrincs"
branch: "ssprove/shrincs-rom"
upstream_state: "on upstream branch, under review"
commit: "8d3798fe60f03e12ad71669e55e1e993d7737029"
object_format: "sha1"
paths:
  "README.md": "5d1a68eb9ef53a285e3a8ac7b8d90493cbdf53bc"
  "proof/README.md": "f41c533359aefb4d3be8c263e4f74f9303c15daf"
  "proof/theorem.v": "710bd04adfbd5458fadc72343a7237a306c852a5"
  "proof/games.v": "d2114609fc00094a2eab11cf29e8e3a1cfc6be03"
  "proof/schemes.v": "aace82b5f5212531a8e1a7fa1ea01a98eb7cc055"
  "proof/spec.v": "720ac3c13c19e078a6d648536f3113fff2d744ad"
  "proof/audit/allowed.txt": "14e98da0442752c4ace48abab552dc7e3e527c24"
  "proof/audit/probe.v": "786f02b2b87811ecc4b4dfe6ead425c557d42ccf"
  "proof/audit/statement.v": "53267efa6edf7b4ee3b9e6f688049ed4e042ae0d"
  "proof/audit/guards.v": "d1cd70ec774e94acb6dda5dfe27b1408d6df20bb"
  "proof/internal/ssprove/": "unverified"
license: "MIT"
family: "-"
tier: "Tier-1"
bip_window: "4fe68e3a68fd58be6b0e19436ff6fb7a3357a291"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-14"
changed_since_previous: "New pin in R4 (ADR 0046): pins upstream branch `ssprove/shrincs-rom` (`8d3798fe60f03e12ad71669e55e1e993d7737029`, referenced in Note 2 of the Blockstream Research post as the full SHRINCS proof under review), targeting `SHRINCS/shrincs-bip` commit `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291` (170 commits behind `4a01ad5`)."
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
unverified: ["paths.proof/internal/ssprove/ (directory; individual internal hop blobs not enumerated)"]
---

# PIN-R4-libshrincs-full: libshrincs full-SHRINCS and FXMSS Rocq/SSProve classical-ROM development (ssprove/shrincs-rom)

Note 2 of the Blockstream Research announcement (`https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof`, 2026-12-14) states that the WOTS+C proof grew out of a larger LLM-assisted SHRINCS proof development that is still under review. That development is published on branch `ssprove/shrincs-rom` of `SHRINCS/libshrincs` at `8d3798fe60f03e12ad71669e55e1e993d7737029` (2026-12-09, Jonas Nick; 371 commits ahead of `main`).

In `proof/spec.v` (`720ac3c1`), it transcribes the full SHRINCS specification (WOTS+C, stateful FXMSS, stateless SLH-DSA and composite keygen/sign/verify) at `SHRINCS/shrincs-bip` commit `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291` (170 commits behind `4a01ad5`), and in `proof/theorem.v` (`710bd04a`) states 14 headline theorems including `shrincs_fxmss_correct_and_secure`, `shrincs_full_correct_and_secure`, and ten standalone classical random-oracle bounds (`shrincs_smtcr_rom_bound`, `shrincs_smpre_rom_bound`, `shrincs_smud_rom_bound`, `wots_c_grind_rom_bound`, `shrincs_prfs_rom_bound`, `fxmss_grind_rom_bound`, `shrincs_tcrx_rom_bound`, `shrincs_itsr_rom_bound`, `shrincs_itsr_rom_numeric_bound`, `shrincs_fors_dspr_rom_bound`). Pinned for adversarial cross-review against `PIN-R4-bip`, `PIN-R4-sa` and `PIN-R4-sa-lean-1`/`2`.

## Pin

- Repository: `SHRINCS/libshrincs` (branch `ssprove/shrincs-rom`)
- Commit: `8d3798fe60f03e12ad71669e55e1e993d7737029` (SHA-1 object format, 40 hex digits)
- Upstream state: on upstream branch, under review
- Role in this review: Formal (Rocq 9.2 + SSProve): full SHRINCS, FXMSS and classical-ROM bounds branch under review (author-side); Tier-1 cross-review
- Family: not an implementation family; tier Tier-1
- BIP window (spec commit it targets): `4fe68e3a68fd58be6b0e19436ff6fb7a3357a291` (170 commits behind `4a01ad5`, 15 commits ahead of `86cfca6`)
- Constant-time claim: `false` (Rocq specification and SSProve reductions only; C code on this branch still covers WOTS+C + SHA-256 only)

## Paths

| Path | Git blob |
|---|---|
| `README.md` | `5d1a68eb9ef53a285e3a8ac7b8d90493cbdf53bc` |
| `proof/README.md` | `f41c533359aefb4d3be8c263e4f74f9303c15daf` |
| `proof/theorem.v` | `710bd04adfbd5458fadc72343a7237a306c852a5` |
| `proof/games.v` | `d2114609fc00094a2eab11cf29e8e3a1cfc6be03` |
| `proof/schemes.v` | `aace82b5f5212531a8e1a7fa1ea01a98eb7cc055` |
| `proof/spec.v` | `720ac3c13c19e078a6d648536f3113fff2d744ad` |
| `proof/audit/allowed.txt` | `14e98da0442752c4ace48abab552dc7e3e527c24` |
| `proof/audit/probe.v` | `786f02b2b87811ecc4b4dfe6ead425c557d42ccf` |
| `proof/audit/statement.v` | `53267efa6edf7b4ee3b9e6f688049ed4e042ae0d` |
| `proof/audit/guards.v` | `d1cd70ec774e94acb6dda5dfe27b1408d6df20bb` |
| `proof/internal/ssprove/` | `unverified` (directory coverage) |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/libshrincs/tree/8d3798fe60f03e12ad71669e55e1e993d7737029
- `proof/theorem.v`: https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/theorem.v
- `proof/games.v`: https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/games.v
- `proof/spec.v`: https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/spec.v
- `proof/audit/guards.v`: https://github.com/SHRINCS/libshrincs/blob/8d3798fe60f03e12ad71669e55e1e993d7737029/proof/audit/guards.v

## License

Upstream license as stated: `MIT`, Copyright (c) 2026 `remix7531` (branch commits authored by Jonas Nick and `remix7531`). Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `SHRINCS/libshrincs` at `8d3798fe60f03e12ad71669e55e1e993d7737029`, MIT, Copyright (c) 2026 remix7531.

## Changed since R2

New pin in R4 (ADR 0046).
