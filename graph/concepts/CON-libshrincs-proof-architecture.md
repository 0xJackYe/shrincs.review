---
id: "CON-libshrincs-proof-architecture"
type: "concept"
title: "libshrincs VST-to-SSProve verification chain and trust boundary"
summary: "How libshrincs joins handwritten C (via CompCert Clight and VST) to a game-based SSProve security reduction over a shared Rocq WOTS+C specification, and where the unproved trust boundaries sit."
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
links:
  - type: "cites"
    target: "IMP-libshrincs"
  - type: "cites"
    target: "IMP-libshrincs-full"
  - type: "cites"
    target: "CON-formal-verification-map"
  - type: "cites"
    target: "CON-wots-c"
  - type: "cites"
    target: "CON-tweakable-hash"
  - type: "cites"
    target: "CON-qrom"
  - type: "explains"
    target: "CON-formal-verification-map"
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
  - url: "https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/README.md"
    accessed: "2026-12-14"
  - url: "https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.pdf"
    accessed: "2026-12-14"
license: "MIT"
---

# libshrincs VST-to-SSProve verification chain and trust boundary

`SHRINCS/libshrincs` (`PIN-R4-libshrincs`) connects handwritten C to a cryptographic unforgeability reduction inside a single Rocq 9.2 theory (`Shrincs`) without code generation:

1. **Public audit surface (`proof/{spec,sha256,contracts,games,schemes,theorem}.v`).** A six-gate script (`proof/audit/check.sh`) enforces that `spec.v`, `sha256.v`, `contracts.v`, `games.v` and `schemes.v` import no `Shrincs.internal` module, that `theorem.v` matches pinned statement shapes in `proof/audit/statement.v`, and that `Print Assumptions` on `shrincs_correct_and_secure` and `sha256_c_correct` stays within the ten classical/extensionality library baselines in `proof/audit/allowed.txt`.
2. **C -> Rocq functional specification (VST, ~6,200 lines).** `clightgen` extracts CompCert Clight ASTs from `src/{wots,thash,sha256,util}.c`; `proof/internal/vst/` proves each C function body against `proof/contracts.v` and links them into a single Verified Software Unit (`shrincs_c_vsu` in `proof/internal/vst/link.v`).
3. **Rocq specification -> six-game reduction (SSProve, ~13,400 lines).** `proof/internal/ssprove/` identifies the concrete truncated-SHA-256 calls of `proof/spec.v` (`F`, `T_sf`, `H_grind`, `PRF`) with one tweakable hash `Th` partitioned by static ADRS type classes (`16`, `17`, `22`) and bounds `AdvOf (wots_c_kots_game ...) A` by eight terms across six explicit reductions: two `PRF_game` hops (`R_prf`), twenty-eight `SMUD_game` chain-undetectability hops (`2 * (w - 2) = 28` via `R_ud`), one bounded `STCRP_game` grinding hop (`R_grind`), one `SMTCR_game` public-key compression hop (`R_compress`), one `SMTCR_game` chain target-collision hop (`R_chain_tcr`, budget `tcr_budget 32 16`), and one `SMPRE_game` chain preimage hop (`R_chain_pre`).

## Load-bearing trust boundaries for cross-review

- **Vacuous or under-powered game definitions:** Machine-checking guarantees only that the reduction follows from the stated games. As the authors report, four of the six hash games in an earlier draft were trivially winnable with probability 1 by two-line adversaries. Notice in particular that `STCRP_game` exposes **no `EVAL` oracle**, and `SMTCR_game`, `SMPRE_game` and `SMUD_game` restrict `EVAL` to tweaks outside the target ADRS class and freeze target registration once `GETPP` reveals `pk_seed`.
- **Non-adaptive `KOTS_vc_game` and abort conditioning:** The adversary commits `message_digest` before `pk_seed` or `sk_seed` is sampled, and signing exhaustion (`SHRINCS_SIGN_FAILED`) aborts the game without releasing `pk`. Lifting this leaf theorem to adaptive multi-message stateful FXMSS requires bridging `H_msg_sf` randomized digest selection and checking abort-bias leakage.
- **Specification drift (`86cfca6` vs `4a01ad5`):** `main` models 4-byte `H_grind` zero padding (`86cfca6`); `PIN-R4-libshrincs-hgrind` proposes the 8-byte update (`SHRINCS/libshrincs PR 1`), while `PIN-R4-libshrincs-full` (`ssprove/shrincs-rom`) models full SHRINCS at `4fe68e3` (170 commits behind `4a01ad5`).
- **CompCert Clight vs production C/C++ compilers and side channels:** VST verifies Clight semantics rather than GCC/Clang machine code, C++ callers reject C99 `[static restrict N]` headers, failure paths leave output buffers unspecified, stack secrets are not zeroized, and `test/ctgrind/ctgrind.c` tests Valgrind `sk_seed` secret-independence at a single tree coordinate.
