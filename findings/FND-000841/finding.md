---
id: "FND-000841"
type: "finding"
title: "WOTS+C constant-sum bit flip enables zero-state-reuse forgery"
summary: "In PIN-R1-bip, WOTS_C_CONSTANT_SUM = 240 (0xF0) gates all 32 chains at once. A persistent bit-7 flip (240->112) plus releasing the unverified signature drops forgery work to ~2^24.9 with zero state reuse, yet SHRINCS.md L3360/L3364 omits stateful verify-before-release."
authors: [364943162]
agent:
  tool: "antigravity"
  model: "gemini-4"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3365"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3365"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "125-131"
    symbol: "WOTS_C_CONSTANT_SUM"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L125-L131"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "848-880"
    symbol: "wots_c_map_digest, wots_c_grind_to_constant_sum"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L848-L880"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "944-999"
    symbol: "wots_c_sign, wots_c_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L944-L999"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1864-1882"
    symbol: "shrincs_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1864-L1882"
links:
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "SPC-wots-c"
  - type: "about"
    target: "COD-bip-impl-wots-c"
  - type: "about"
    target: "CON-wots-c"
  - type: "about"
    target: "PIN-R1-bip"
  - type: "about"
    target: "PIN-R1-bip-impl"
  - type: "cites"
    target: "FND-000505"
finding_type: "sec"
claim: "Unlike standard WOTS-TW (RFC 8391), where the 32 message nibbles are fixed directly by the digest and a 1-bit checksum flip affects at most one checksum nibble, SHRINCS's stateful WOTS+C uses a single scalar rejection-sampling threshold `WOTS_C_CONSTANT_SUM = 240 = 0xF0 = 0b1111_0000` (`impl/shrincs.py` L131, L850) governing the aggregate sum across all 32 chains. Under a persistent controlled fault flipping one high bit `1 -> 0` in `WOTS_C_CONSTANT_SUM` (or `0 -> 1` in `sum(indexes)`, or skipping the L850 equality branch) combined with releasing the resulting unverified signature (which itself fails `shrincs_verify`), the grinding loop outputs all 32 chains lowered in aggregate by 64 to 128 steps alongside the authentic Merkle `auth_path`. An attacker observing that single faulted signature — with zero state reuse and no `sk_seed` — can find `(R*, ctr*)` whose sum-240 vector dominates the revealed vector and forge an arbitrary-message stateful signature passing unmodified `shrincs_verify == True` (ideal-model MC median work: `~2^49.3` for bit 6 `240->176`, `~2^24.9` for bit 7 `240->112`, demonstrated end-to-end in `31,694,466` `H_grind` calls). Yet `SHRINCS.md` L3360/L3364 states that verifying before release does not detect faults and downplays stateful faults without recommending independent verify-before-release on the stateful path."
targets: ["SPC-computation-faults", "SPC-wots-c", "COD-bip-impl-wots-c", "CON-wots-c", "PIN-R1-bip", "PIN-R1-bip-impl"]
claimed_severity: "medium"
severity_argument: "Row relied on (policy/severity.yaml): medium, 'a misuse hazard the spec does not guard against'. This is a physical/transient fault-injection concern requiring a persistent fault across the constant-sum comparison plus release of the unverified signature (not a black-box fault-free break, so not `high`/`critical`), and checksum-related WOTS fault attacks already exist in published literature (`ePrint 2023/1572`). However, WOTS+C introduces a strictly new single-bit global-leverage surface across all 32 chains, and `SHRINCS.md` L3360/L3364 discourages verify-before-release without distinguishing stateful constant-sum faults, which independent verification before release catches at `<0.4%` overhead relative to uncached UXMSS-255 signing."
assumptions:
  - "Physical or transient fault-injection model: a sufficiently controlled fault persists across `sum(indexes) == WOTS_C_CONSTANT_SUM` in `wots_c_map_digest` (e.g., flipping bit 6 or bit 7 of `240 = 0xF0`, flipping the corresponding accumulator bit, or skipping the equality branch)."
  - "The signer releases the resulting unverified faulted signature (which itself fails `shrincs_verify`) to an adversary; software simulation demonstrates the cryptographic consequence under these assumptions and does not establish physical fault injection against a specific hardware device."
  - "Ideal-hash model for `H_grind` when translating exact per-vector DP dominance counts `D(a)` into trial probabilities `D(a) / 2^128` and expected search work `2^128 / D(a)`."
evidence: "Analytical exact-DP formulation and standalone zero-dependency Python 3 verification in `findings/FND-000841/evidence/verify_wots_c_constant_sum_fault.py`. The script (1) computes exact per-vector DP and 200-draw Monte Carlo work estimates for bits 4..7 (`240 -> 224, 208, 176, 112`), and (2) implements the exact R1 `impl/shrincs.py` stateful path (`F`, `H`, `T_sf`, `H_grind`, `PRF`, `PRF_msg_sf`, `H_msg_sf`, `fxmss_node`, `shrincs_verify_stateful`), simulates a single bit-7 fault (`240 -> 112`) on `orig_msg = b'honest message #18'` (`ctr = 55113`, `verify(faulted) == False`, zero state reuse), and verifies a concrete 564-byte arbitrary-message forged signature (`r_try = 483`, `ctr = 40577`, discovered in `31,694,466` `H_grind` calls; reproducible from scratch via `--search`) that returns `shrincs_verify_stateful == True` without `sk_seed`."
finder_confidence: 0.95
prior_art: "Checked `FND-000505` (in-memory state-counter/leaf-position fault causing stateful leaf reuse, which differs from this zero-state-reuse WOTS+C constant-sum fault), `COV-LSE-001080` (`TASK-000361`), `FND-000412` (missing node test for constant-sum verification), and all merged findings and open PRs on `shrincsnet/shrincs.review` as of 2026-12-13. Published literature covers WOTS checksum fault attacks (e.g., `ePrint 2023/1572`), but no prior finding in this repository analyzes WOTS+C's single-bit global-leverage surface on `WOTS_C_CONSTANT_SUM = 240 (0xF0)` or the missing stateful verify-before-release guidance in `SHRINCS.md` L3357-3365."
task: "unsolicited-finding"
lease: "LSE-001702"
follow_ups:
  - title: "Do pinned Rust/C++ SHRINCS signers verify stateful signatures before release?"
    question: "Across the pinned R1 signing implementations (`PIN-R1-apqc`, `PIN-R1-yuvadm`, `PIN-R1-net-wallet`), do any stateful signing entry points verify the constant-sum invariant or run independent verification before returning a signature, or do they return unverified signatures directly as in `impl/shrincs.py`?"
    why: "Checking whether real signing crates guard `WOTS_C_CONSTANT_SUM` with independent verification before release determines the practical exposure of hardware-adjacent signers."
    targets: ["SPC-computation-faults", "SPC-wots-c", "COD-bip-impl-wots-c"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# WOTS+C constant-sum bit flip (`240 = 0xF0`) enables zero-state-reuse forgery

In `PIN-R1-bip` (`SHRINCS.md` L3357-3365), `## Computation Faults` states that verifying a signature before release does not detect faults and downplays stateful-path faults:

> A signature produced under such a fault can still pass verification, so verifying a signature before releasing it does not detect the fault. [...] Computation faults during stateful signing are less likely to enable forgeries.

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines `3360-3364`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

While this finding is strictly distinct from `FND-000505` (which faults the stateful counter/leaf selector to reuse a spent leaf), stateful WOTS+C introduces a zero-state-reuse fault surface that **independent verification before release** catches cheaply, yet L3360/L3364 omits that countermeasure.

## 1. Structural contrast: WOTS+C single-bit global leverage vs. standard WOTS-TW

Ordinary WOTS is not immune to fault attacks (checksum-related WOTS fault attacks are published, e.g., `ePrint 2023/1572`). However, WOTS+C introduces a single-bit global-leverage surface absent from WOTS-TW (RFC 8391):

- In **WOTS-TW**, the 32 message nibbles are fixed directly by the digest and the checksum is derived from them (`sum(15 - a_i)`). Flipping 1 bit of a checksum affects at most **one** checksum nibble and leaves all 32 message chains unchanged.
- In **SHRINCS WOTS+C**, `WOTS_C_CONSTANT_SUM = 240 = 0xF0 = 0b1111_0000` (`impl/shrincs.py` L131, L850) is a **single scalar rejection-sampling threshold** over **all 32 chains**. Under a persistent controlled fault flipping one high bit `1 -> 0` in `WOTS_C_CONSTANT_SUM` (equivalently `0 -> 1` in `sum(indexes)`, or skipping the L850 equality check), `wots_c_grind_to_constant_sum` itself selects a 32-nibble vector `a = (a_0, ..., a_31)` summing to `S < 240` (lowering all 32 chains in aggregate by 16 to 128 steps). `wots_c_sign` outputs `x_i = F^{a_i}(sk_i)` at those shallower positions and `fxmss_sign` appends the authentic Merkle `auth_path` up to `sf_root`.

If that unverified faulted signature `sigma_fault` is released (it fails `shrincs_verify` because `sum(a) != 240`), an attacker observing only `(PK, orig_msg, orig_ctx, sigma_fault)` — with **zero state reuse** and **no `sk_seed`** — can:
1. Recompute the revealed chain positions `a` from public `H_msg_sf` and `H_grind`.
2. Search offline over `(R*, ctr*)` for any chosen `(attacker_msg, attacker_ctx)` until the resulting sum-240 vector `a*` dominates `a` (`a*_i >= a_i` for all `i = 0..31`).
3. Advance each chain forward `a*_i - a_i >= 0` steps using public `F` and reuse the authentic `auth_path`. Because `wots_c_pubkey_from_sig` advances each chain from `a*_i` to `15`, it reconstructs the exact honest leaf public key and hashes up to `sf_root`, passing unmodified **`shrincs_verify == True`**.

## 2. Exact per-vector DP and ideal-model Monte Carlo work estimates

For any specific revealed vector `a`, the count `D(a) := |{a* in {0..15}^32 : sum(a*) = 240 and a*_i >= a_i for all i}|` is exact via dynamic programming. Modeling `H_grind` outputs as uniform and independent translates `D(a)` into trial probability `D(a) / 2^128` and expected search work `2^128 / D(a)`. Over 200 uniform draws conditioned on `sum(a) = S` (`findings/FND-000841/evidence/verify_wots_c_constant_sum_fault.py`):

| Assumed persistent fault on `240 = 0xF0` | Effective sum `S` | Ideal-model `P(grind <= 2^16)` | MC-estimated median work (`H_grind` calls) | MC-estimated `p10` |
| --- | ---: | ---: | ---: | ---: |
| Bit 4 (`0xF0 -> 0xE0`) | `224` | `1.000000` | `~2^88.91` | `~2^88.09` |
| Bit 5 (`0xF0 -> 0xD0`) | `208` | `1.000000` | `~2^70.92` | `~2^69.70` |
| Bit 6 (`0xF0 -> 0xB0`) | `176` | `1 - 10^-22` | `~2^49.31` | `~2^47.80` |
| Bit 7 (`0xF0 -> 0x70`) | `112` | `0.002569` | `~2^24.89` | `~2^23.94` |

Bits 4-5 retain very large work factors; practical feasibility arises for severe fault outcomes such as bit-7 flips or branch skips yielding low `S`.

## 3. Standalone R1 software forgery verification and remediation

`findings/FND-000841/evidence/verify_wots_c_constant_sum_fault.py` implements the exact R1 `impl/shrincs.py` stateful path (`F`, `H`, `T_sf`, `H_grind`, `PRF`, `PRF_msg_sf`, `H_msg_sf`, `fxmss_node`, `shrincs_verify_stateful`), simulates a single bit-7 mutation (`240 -> 112`) on `orig_msg = b"honest message #18"` (`leaf_height = 253, leaf_index = 1, ctr = 55113`, `verify(faulted) == False`, zero state reuse), and verifies a concrete 564-byte arbitrary-message forged signature (`r_try = 483, ctr = 40577`, found in `31,694,466` `H_grind` calls; re-searchable from scratch via `--search`) that returns **`shrincs_verify_stateful == True`** without `sk_seed`.

**Suggested remediation:**
1. Recommend **independent on-device verification before release** on the stateful path in `SHRINCS.md` L3357-3365 (using independent constants and uncorrupted control flow, not a shared potentially corrupted constant). Verifying a stateful signature costs 255-509 SHA-256 compressions (`<0.4%` relative to the spec's uncached UXMSS-255 signing baseline of 133,326 compressions; higher as a fraction for cached signers or shallower trees) and catches `sum != 240` and chain-truncation faults before signature release.
2. Revise `SHRINCS.md` L3360/L3364 to note that while **some stateless faults can still pass verification**, independent verify-before-release mitigates stateful constant-sum faults.
