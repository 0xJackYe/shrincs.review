---
id: "FND-000842"
type: "finding"
title: "Computation Faults omits fors_pubkey and caching is infeasible"
summary: "SHRINCS.md L3362 recommends caching intermediate XMSS roots or computing them twice, but caching needs 2 GB (Layer 1), 1 TB (Layer 0), and 512 TB (fors_pubkey). Duplicating impl/shrincs.py L1159 gives 0% detection, L3362 omits fors_pubkey, and pruning concentrates visits up to 512x."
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
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "385-391"
    symbol: "Hypertree pruning"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L385-L391"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1152-1166"
    symbol: "hypertree_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1152-L1166"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1628-1641"
    symbol: "slh_dsa_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1628-L1641"
links:
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "SPC-hypertree"
  - type: "about"
    target: "SPC-fors"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
  - type: "about"
    target: "PIN-R1-bip"
  - type: "about"
    target: "PIN-R1-bip-impl"
  - type: "cites"
    target: "FND-000505"
finding_type: "ambiguity"
claim: "In PIN-R1-bip (`SHRINCS.md` L3362), the normative stateless fault-countermeasure guidance ('computing intermediate XMSS roots twice and comparing the results, or comparing them against cached copies') has three acute defects for hardware implementations: (1) cached-root comparison is physically infeasible for most of SHRINCS's `d = 5, h' = 9` hypertree (Layer 1 requires 2 GB, Layer 0 requires 1 TB, and `fors_pubkey` requires 512 TB), leaving independent recomputation as the only viable option; (2) the normative reference implementation `impl/shrincs.py` L1159 derives each intermediate root from `layer_sig` via `xmss_pubkey_from_sig(layer_sig)`, so duplicating that computation on a faulted `layer_sig` provides zero detection of faults inside `xmss_sign`; and (3) L3362 mentions only intermediate XMSS roots and omits `fors_pubkey` completely, leaving faults in `fors_sign` uncovered even by a correct XMSS-only check, while hypertree pruning (`SHRINCS.md` L385-391) concentrates top-layer revisit probability by `512 / k_top` (up to 512x at `k_top = 1`), where `r = 2..4` SHA-256-avalanched faulted roots reduce 35-chain WOTS-TW grafting work to estimated medians of `2^27.5`, `2^14.5`, and `2^10.0`."
targets: ["SPC-computation-faults", "SPC-hypertree", "SPC-fors", "COD-bip-impl-slh-dsa", "PIN-R1-bip", "PIN-R1-bip-impl"]
claimed_severity: "medium"
severity_argument: "Row relied on (policy/severity.yaml): medium, 'a misuse hazard the spec does not guard against'. The underlying Grafting Trees fault attack on stateless hypertree signatures is already acknowledged by `SHRINCS.md` L3359, so this is not a new fault-free break (`high`/`critical`). However, L3362's MUST-level countermeasure text recommends an infeasible caching strategy for Layers 0-1 and `fors_pubkey`, does not warn that duplicating `impl/shrincs.py` L1159's `xmss_pubkey_from_sig(layer_sig)` gives zero protection, and omits `fors_pubkey` entirely — allowing compliant-looking hardware implementations to remain vulnerable to valid-verifying Grafting Trees forgeries."
assumptions:
  - "Hardware or transient computation-fault threat model already stated in `SHRINCS.md` L3359-3362 (fault during stateless signing inside `xmss_sign` or `fors_sign` producing a corrupted intermediate root or `fors_pubkey` signed by the parent WOTS-TW leaf)."
  - "Grafting-cost estimates assume `r` distinct faulted roots signed by the same 35-chain WOTS-TW leaf behave as independent uniform 16-byte strings (motivated by SHA-256 avalanche inside `H`/`T_sl`/`T_k` before the root reaches the parent WOTS-TW layer)."
  - "Pruning revisit-concentration multiplier `512 / k_top` assumes uniform top-layer leaf selection over `k_top <= 512` kept Layer-4 leaves."
evidence: "Analytical storage table and code-path audit of `SHRINCS.md` L385-391 & L3357-3365 and `impl/shrincs.py` L1152-1166 & L1628-1641, backed by standalone zero-dependency Python 3 verification in `findings/FND-000842/evidence/verify_hypertree_fault_guidance.py`. The script verifies the exact 6-level hypertree storage table (`16 B` to `512 TB`), demonstrates that duplicating `xmss_pubkey_from_sig(layer_sig)` fails to detect `xmss_sign` faults and that an XMSS-only check misses `fors_sign` faults, and runs 500 Monte Carlo draws of exact per-tuple DP for 35-chain WOTS-TW grafting (`r = 2`: median `2^27.54`, `p10 = 2^17.55`; `r = 3`: median `2^14.54`, `p10 = 2^10.44`; `r = 4`: median `2^9.95`, `p10 = 2^7.47`)."
finder_confidence: 0.95
prior_art: "Checked `FND-000505` (stateful counter/leaf-position fault), `COV-LSE-001080` (`TASK-000361`, static comparison noting no countermeasure effectiveness analysis was done), `COV-LSE-000038`, `COV-LSE-000077`, and all merged findings and open PRs on `shrincsnet/shrincs.review` as of 2026-12-13. The underlying stateless Grafting Trees attack is established literature already cited by `SHRINCS.md` L3359; no prior finding documents the 2 GB / 1 TB / 512 TB caching infeasibility, the `impl/shrincs.py` L1159 `xmss_pubkey_from_sig(layer_sig)` double-check footgun, the omission of `fors_pubkey` in L3362, or the pruning revisit-concentration tradeoff."
task: "unsolicited-finding"
lease: "LSE-001703"
follow_ups:
  - title: "What is the SHA-256 compression overhead of independent fors_pubkey + XMSS recomputation?"
    question: "For R1 SHRINCS stateless signing (`d = 5, h' = 9`, `k = 10, a = 13`), what is the exact SHA-256 compression overhead of independently recomputing `fors_pubkey` and all non-cached intermediate XMSS roots from `sk_seed` compared to the spec's 1,707,229-compression baseline?"
    why: "Quantifying the exact cost (and how caching Layer 3's 8 KB roots reduces it) gives hardware implementers concrete engineering numbers for implementing a non-bypassable L3362 countermeasure."
    targets: ["SPC-computation-faults", "SPC-hypertree", "SPC-fors"]
    severity_guess: "informational"
    suggested_kind: "lead-research"
---

# `Computation Faults` omits `fors_pubkey` and caching is infeasible across most of the hypertree

`PIN-R1-bip` (`SHRINCS.md` L3357-3365) introduces a new `## Computation Faults` section acknowledging the established Grafting Trees fault attack on stateless hypertree signatures (L3359) and stating a MUST-level requirement for fault-exposed hardware:

> Implementations on hardware where faults are a concern MUST use fault countermeasures, such as computing intermediate XMSS roots twice and comparing the results, or comparing them against cached copies.

Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `SHRINCS.md` lines `3362-3362`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

Measured against SHRINCS's concrete stateless parameters (`d = 5, h' = 9`, `k = 10, a = 13`) and the normative reference implementation (`PIN-R1-bip-impl`, `impl/shrincs.py`), this guidance has three concrete defects that can leave hardware implementations silently exposed to valid-verifying Grafting Trees forgeries.

## 1. Cached-root comparison is physically infeasible for Layers 0-1 and `fors_pubkey`

Each XMSS root and `fors_pubkey` is 16 bytes (`n = 16`). Across SHRINCS's `d = 5, h' = 9` hypertree:

| Hypertree component | Distinct roots (`16 B` each) | Total storage | Cacheable in practice? |
| --- | ---: | ---: | --- |
| Layer 4 (`sl_root`) | `1` | `16 B` | Yes (already in `SK`) |
| Layer 3 XMSS roots | `2^9 = 512` | `8 KB` | Yes |
| Layer 2 XMSS roots | `2^18 = 262,144` | `4 MB` | Not on constrained embedded signers |
| Layer 1 XMSS roots | `2^27 = 134,217,728` | **`2 GB`** | Infeasible |
| Layer 0 XMSS roots | `2^36 = 68,719,476,736` | **`1 TB`** | Infeasible |
| `fors_pubkey` | `2^45` | **`512 TB`** | Infeasible (and omitted from L3362) |

Caching can therefore cover only Layers 3-4 (and possibly Layer 2 on non-constrained hosts). For Layers 0-1 (2 GB to 1 TB) and `fors_pubkey` (512 TB), caching is physically impossible, leaving *"computing ... twice and comparing the results"* as the only viable option in L3362.

## 2. Mirroring `impl/shrincs.py` L1159 (`xmss_pubkey_from_sig(layer_sig)`) gives zero fault detection

In `impl/shrincs.py` L1152-1166 (`hypertree_sign`), each layer computes `layer_sig = xmss_sign(...)` and then extracts the intermediate XMSS root to be signed by the next layer via `message = xmss_pubkey_from_sig(leaf_index, layer_sig, message, pk_seed, j, tree_index)` (L1159).

L3362 says *"computing intermediate XMSS roots twice and comparing the results"* without specifying **how** the second root must be computed. If an implementer mirrors `impl/shrincs.py` L1159 and runs `xmss_pubkey_from_sig` twice on the same already-faulted `layer_sig`, both deterministic evaluations return the exact same corrupted root — giving **zero** detection of any transient fault inside `xmss_sign`. To detect faults in `xmss_sign`, the second root computation must be **independent of `layer_sig`** (recomputed directly from `sk_seed`, or checked against a trusted cached root on Layers 3-4).

## 3. L3362 omits `fors_pubkey` completely, and hypertree pruning concentrates revisits up to `512x`

- **Uncovered `fors_sign -> fors_pubkey` transition:** In `impl/shrincs.py` L1635-1639 (`slh_dsa_sign`), `fors_pubkey` is derived from `fors_signature` via `fors_pubkey_from_sig` and passed directly as the message signed by Layer 0's WOTS-TW leaf. `SHRINCS.md` L3362 names only *"intermediate XMSS roots"* and never mentions `fors_pubkey`. A computation fault inside `fors_sign` alters `fors_pubkey` before Layer 0 signs it while leaving all five XMSS layers unfaulted, passing even a properly implemented XMSS-only independent root check.
- **Hypertree pruning fault-concentration tradeoff (`SHRINCS.md` L385-391):** `SHRINCS.md` recommends hypertree pruning for low-power hardware signers without noting its interaction with stateless fault exposure. Under uniform selection over `k_top <= 512` kept Layer-4 leaves, pruning multiplies the per-pair leaf collision or fixed-leaf revisit probability by `512 / k_top` (at `k_top = 1`, every stateless signature visits leaf `(4, 0, 0)` — a leaf-revisit concentration factor, not a universal scaling of total attack work). Because any physical fault inside `xmss_sign` (Layer 3) or `fors_sign` passes through SHA-256 (`H` / `T_sl` / `T_k`) before forming the 16-byte root handed to the parent WOTS-TW layer, SHA-256 avalanche naturally produces pseudorandom 16-byte faulted roots. Over 500 Monte Carlo draws of exact per-tuple DP on 35-chain WOTS-TW (`findings/FND-000842/evidence/verify_hypertree_fault_guidance.py`), `r` independent uniform 16-byte faulted roots signed by the same WOTS-TW leaf yield estimated grafting costs of:
  - `r = 2`: median `2^27.54`, `p10 = 2^17.55`, `p01 = 2^14.43`
  - `r = 3`: median `2^14.54`, `p10 = 2^10.44`, `p01 = 2^8.09`
  - `r = 4`: median `2^9.95`, `p10 = 2^7.47`, `p01 = 2^6.01`

## 4. Suggested repair

1. Clarify `SHRINCS.md` L3362 to require independent recomputation from `sk_seed` (or trusted cached-root checks where storage permits, namely Layers 3-4) for **both** `fors_pubkey` and all intermediate XMSS roots, explicitly warning against calling `xmss_pubkey_from_sig(layer_sig)` or `fors_pubkey_from_sig(fors_signature)` twice on the same signature.
2. Document the leaf-revisit concentration tradeoff (`512 / k_top`) alongside hypertree pruning (`SHRINCS.md` L385-391), and note that while randomized stateless signing (`opt_rand != None`) adds defense in depth against repeated-address exposure on identical messages, randomized signing alone is not a sufficient fault countermeasure (`SHRINCS.md` L3361).
