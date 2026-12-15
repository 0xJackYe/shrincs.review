---
id: "PIN-R4-libshrincs"
type: "baseline-pin"
title: "libshrincs: handwritten C WOTS+C library and machine-checked Rocq VST + SSProve proofs"
summary: "Primary author-side C implementation of the WOTS+C one-time signature leaf with machine-checked Rocq 9.2 proofs of C functional correctness (VST) and game-based security (SSProve). Promoted to Tier-1 primary cross-review target."
key: "libshrincs"
baseline: "R4"
role: "Primary target: handwritten C WOTS+C library and machine-checked Rocq 9.2 VST + SSProve proofs (author-side); Tier-1 priority"
repo: "SHRINCS/libshrincs"
branch: "main"
commit: "e33b4a62a686330f68b043e1c75ff70deeb8db71"
object_format: "sha1"
paths:
  "README.md": "8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0"
  "LICENSE": "0795ae674bef2493ca21a2bfb30477ab940b70cb"
  "include/shrincs.h": "4bc913ecbd1736eea08ae8ceeab3914a96859f0d"
  "src/params.h": "f2aadb630116bc79405bd92a6d8a9b3f71fb57ce"
  "src/wots.c": "d0db3c28eadc26b2223f9b7ed020b97979503176"
  "src/thash.h": "b283437f2e19e6bf00022a2787937e9209a2f132"
  "src/thash.c": "6a8ec13a6345620d144a56056629e4587ce85068"
  "src/sha256.h": "267fe7e73c768ef027204dd1af3a073b41e19283"
  "src/sha256.c": "ae65cbd72f1e4e224d7cfbcc6a668f301e74d45c"
  "src/util.h": "f057724e9bedf9c4e333881e3b91937c1311e9ad"
  "src/util.c": "f6107ddd86f0f04e1a2bebceb5ed631e1ca619de"
  "proof/README.md": "cea6755787d75d8a753045cfe77b103fd1caf371"
  "proof/spec.v": "448f38ad3e399b423066553b7f4d096eaab8f8c9"
  "proof/sha256.v": "654e128a215a208d4bc5fd3b50efd512f1f217ec"
  "proof/contracts.v": "3d8425f81869d0463fffd81a9701141e7155c089"
  "proof/games.v": "2b9eb9eaeddd73d51594115f2a333663c618e7ac"
  "proof/schemes.v": "3965bda9a40308d5d06b6026c1673b57d2472a65"
  "proof/theorem.v": "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
  "proof/audit/allowed.txt": "14e98da0442752c4ace48abab552dc7e3e527c24"
  "proof/audit/check.sh": "89697c5605fc32b0b83742e4b003536222266159"
  "proof/audit/probe.v": "64bcb4a4301219d502bd73f378c1fcb86ddaa574"
  "proof/audit/statement.v": "09962a1b8126459c4ea9d873435ed3fca132b3b0"
  "proof/internal/ssprove/hash.v": "8a390b0ba4bffe2892075e628c4dc01c9b2a9974"
  "proof/internal/ssprove/shape.v": "ff8aa46e21af3c17e86ffdd535b79df6692276fa"
  "proof/internal/ssprove/wots/games.v": "423675a9561e911f0cfb1f5f6cdfe9d47c981e92"
  "proof/internal/ssprove/wots/analysis.v": "701188eac5e9edbeebb75fce75dc1f9560314713"
  "proof/internal/ssprove/wots/instance.v": "76fade08e8e485c11758dbe8393861ad8583e789"
  "proof/internal/ssprove/wots/security.v": "c4393399c7a7329258c4769c6e3921b9702c1d4b"
  "proof/internal/vst/link.v": "40065c80012b02a86ce4a7a9d3137b3a700b5a83"
  "proof/internal/vst/wots/component.v": "b0b1ed98742f1c45d4d742a1b6e6b5d37ba6a38b"
  "proof/internal/vst/wots/body_shrincs_wots_c_pubkey_gen.v": "e3da87fb3b80af39595f7d9b8da26dad9386157f"
  "proof/internal/vst/wots/body_shrincs_wots_c_sign.v": "0f8d18ebf671a6ddcbb0d7e7fa1cab1c47f02345"
  "proof/internal/vst/wots/body_shrincs_wots_c_pubkey_from_sig.v": "db2cc4569805e4f5982a46673c126d094af57b78"
  "proof/internal/vst/thash/component.v": "8345921b510f15075a1d84e38e407b50b16ceaea"
  "proof/internal/vst/sha256/correct.v": "69214d3fc4728a6aab21c62868b2b7851c3396ef"
  "proof/internal/vst/sha256/sync.v": "d7ceae2eb64a14c464fa9e393cf9a00b8f710921"
  "proof/internal/ssprove/": "unverified"
  "proof/internal/vst/": "unverified"
  "test/ctgrind/ctgrind.c": "7ae9abb638c85340c4b3ba51caa5119ad1abee8a"
  "test/wots/wots.c": "c95f590331b38c33036d65324a75166d200d1ddf"
  "test/sha256/sha256.c": "2ce79dabf4e3fa496ef82b2d31197e6399d08d51"
  "test/spec/gen_vectors.py": "a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5"
  "test/spec/harness.v": "cecb8a1560aa7d9c049ecdffed23111f1971d756"
  "test/spec/vectors/wots_c.kat": "b082d3a07d192cf5344adde03c5fe049c37ab0ed"
license: "MIT"
family: "A"
tier: "Tier-1"
bip_window: "86cfca6ddcf79da87cd9a6d0ddc388cf43176b95"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-14"
changed_since_previous: "From `PIN-R2-libshrincs`. Promoted from `tier: component` to `tier: Tier-1` primary cross-review target (ADR 0046) following the Blockstream Research publication of 2026-12-14, expanding `paths` from 2 files to 42 verified C, Rocq, audit and test blobs (plus internal VST/SSProve directory coverage) and verifying `constant_time_claim: false` (VST models functional correctness only, while `test/ctgrind/ctgrind.c` checks Valgrind `sk_seed` secret-independence)."
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
unverified: []
---

# PIN-R4-libshrincs: libshrincs: handwritten C WOTS+C library and machine-checked Rocq VST + SSProve proofs

Promoted at R4 (ADR 0046) to a **Tier-1 primary cross-review target** following the Blockstream Research announcement (`https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof`, 2026-12-14). `SHRINCS/libshrincs` pairs a handwritten C implementation of the SHRINCS WOTS+C leaf (`include/shrincs.h`, `src/wots.c`, `src/thash.c`, `src/sha256.c`, `src/util.c`) with two machine-checked Rocq 9.2 developments joined at a shared literal specification (`proof/spec.v`, `proof/sha256.v`, `proof/contracts.v`, `proof/games.v`, `proof/schemes.v`):

- **VST C functional correctness (~6,200 lines of Rocq):** `proof/internal/vst/` proves under CompCert Clight separation logic that `shrincs_wots_c_pubkey_gen`, `shrincs_wots_c_sign`, `shrincs_wots_c_pubkey_from_sig` and `shrincs_sha256` satisfy `proof/contracts.v` (`shrincs_correct_and_secure` conjunct 2 and `sha256_c_correct` in `proof/theorem.v`).
- **SSProve security reduction (~13,400 lines of Rocq):** `proof/internal/ssprove/` bounds adversarial distinguishing advantage in the non-adaptive one-time experiment `KOTS_vc_game` by six explicit reductions (`R_prf`, `R_ud`, `R_grind`, `R_compress`, `R_chain_tcr`, `R_chain_pre`) against five tweakable-hash and PRF games over 128-bit truncated SHA-256 (`shrincs_correct_and_secure` conjunct 3).
- **Companion R4 pins:** `PIN-R4-libshrincs-tutorial` pins the SSProve security-proof review tutorial (`docs/SSPROVE_SECURITY_REVIEW.pdf`), `PIN-R4-libshrincs-hgrind` pins open upstream `SHRINCS/libshrincs PR 1` (8-byte `H_grind` padding update), and `PIN-R4-libshrincs-full` pins the upstream `ssprove/shrincs-rom` branch containing the full-SHRINCS classical-ROM proof under review.

## Pin

- Repository: `SHRINCS/libshrincs` (branch `main`)
- Commit: `e33b4a62a686330f68b043e1c75ff70deeb8db71` (SHA-1 object format, 40 hex digits)
- Role in this review: Primary target: handwritten C WOTS+C library and machine-checked Rocq 9.2 VST + SSProve proofs (author-side); Tier-1 priority
- Family: A; tier Tier-1
- BIP window (spec commit it targets): `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95` (185 commits behind `4a01ad5`, using 4-byte `H_grind` zero padding; compare `PIN-R4-libshrincs-hgrind`)
- Constant-time claim: `false` at the formal theorem boundary (VST proves Clight functional correctness, not microarchitectural constant time; `test/ctgrind/ctgrind.c` exercises Valgrind `memcheck` secret-independence on `sk_seed` for `shrincs_wots_c_pubkey_gen` and `shrincs_wots_c_sign` at one tree position, which is audited directly by dedicated R4 tasks)

## Key paths (42 verified blobs)

| Path | Blob |
|---|---|
| `include/shrincs.h` | `4bc913ecbd1736eea08ae8ceeab3914a96859f0d` |
| `src/params.h` | `f2aadb630116bc79405bd92a6d8a9b3f71fb57ce` |
| `src/wots.c` | `d0db3c28eadc26b2223f9b7ed020b97979503176` |
| `src/thash.h` | `b283437f2e19e6bf00022a2787937e9209a2f132` |
| `src/thash.c` | `6a8ec13a6345620d144a56056629e4587ce85068` |
| `src/sha256.h` | `267fe7e73c768ef027204dd1af3a073b41e19283` |
| `src/sha256.c` | `ae65cbd72f1e4e224d7cfbcc6a668f301e74d45c` |
| `src/util.h` | `f057724e9bedf9c4e333881e3b91937c1311e9ad` |
| `src/util.c` | `f6107ddd86f0f04e1a2bebceb5ed631e1ca619de` |
| `proof/spec.v` | `448f38ad3e399b423066553b7f4d096eaab8f8c9` |
| `proof/sha256.v` | `654e128a215a208d4bc5fd3b50efd512f1f217ec` |
| `proof/contracts.v` | `3d8425f81869d0463fffd81a9701141e7155c089` |
| `proof/games.v` | `2b9eb9eaeddd73d51594115f2a333663c618e7ac` |
| `proof/schemes.v` | `3965bda9a40308d5d06b6026c1673b57d2472a65` |
| `proof/theorem.v` | `f74d3d145ed4472a9127cd96f5d20d1e9fabb43e` |
| `proof/audit/allowed.txt` | `14e98da0442752c4ace48abab552dc7e3e527c24` |
| `proof/audit/check.sh` | `89697c5605fc32b0b83742e4b003536222266159` |
| `proof/audit/probe.v` | `64bcb4a4301219d502bd73f378c1fcb86ddaa574` |
| `proof/audit/statement.v` | `09962a1b8126459c4ea9d873435ed3fca132b3b0` |
| `test/ctgrind/ctgrind.c` | `7ae9abb638c85340c4b3ba51caa5119ad1abee8a` |
| `test/wots/wots.c` | `c95f590331b38c33036d65324a75166d200d1ddf` |
| `test/spec/gen_vectors.py` | `a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5` |
| `test/spec/vectors/wots_c.kat` | `b082d3a07d192cf5344adde03c5fe049c37ab0ed` |

(Full 42-file verified blob map in front matter above, plus directory coverage for remaining files under `proof/internal/ssprove/` and `proof/internal/vst/`.)

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/libshrincs/tree/e33b4a62a686330f68b043e1c75ff70deeb8db71
- `include/shrincs.h`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/include/shrincs.h
- `src/wots.c`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/src/wots.c
- `proof/spec.v`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/spec.v
- `proof/games.v`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/games.v
- `proof/theorem.v`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v

## License

Upstream license as stated: `MIT`. MIT, Copyright (c) 2026 `remix7531` (a listed BIP author). CompCert and VST libraries remain excluded from our CI by default (Q-L3).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319). Read commit-pinned blob URLs only; zero writes or signals outside `shrincsnet` (protocol F4, F5).

## Attribution (Template C, docs/02 §3.3)

> `SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`, MIT, Copyright (c) 2026 remix7531.

## Changed since R2

From `PIN-R2-libshrincs`. Same upstream `main` commit `e33b4a62a686330f68b043e1c75ff70deeb8db71`; promoted from `tier: component` to `tier: Tier-1` primary cross-review target (ADR 0046), expanding `paths` from 2 files to 42 verified C, Rocq, audit and test blobs (plus internal proof directory entries) and resolving `unverified` on `constant_time_claim`.
