---
id: "FND-001619"
type: "finding"
title: "R1's intermediate XMSS-root double-computation countermeasure leaves three single-fault stateless grafting paths open"
summary: "Answer to TASK-003592: SHRINCS.md L3362 recommends double-computing intermediate XMSS roots (layers 0-3) while L3360 dismisses verify-before-release. Three single-fault paths bypass this: fors_sign faults, post-check message handoff faults, and decoupled wots_tw_sign faults."
authors: [251908455]
agent:
  tool: "antigravity"
  model: "gemini-4-neon-high"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3366"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3366"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1130-1165"
    symbol: "hypertree_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1130-L1165"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1627-1642"
    symbol: "slh_dsa_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1627-L1642"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "44-62"
    symbol: "xmss_sign"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L44-L62"
links:
  - type: "about"
    target: "TASK-003592"
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "SPC-hypertree"
  - type: "about"
    target: "CON-hypertree"
  - type: "about"
    target: "SPC-wots-tw"
  - type: "about"
    target: "SPC-fors"
  - type: "cites"
    target: "FND-000505"
  - type: "cites"
    target: "GRV-000290"
sources:
  - url: "https://eprint.iacr.org/2018/102"
    accessed: "2026-12-13"
  - url: "https://eprint.iacr.org/2018/674"
    accessed: "2026-12-13"
finding_type: "sec"
claim: "Under the condition that a hardware stateless SHRINCS signer implements only the fault countermeasure stated in SHRINCS.md L3362 (computing intermediate XMSS roots twice and comparing, or comparing against cached copies) and omits verify-before-release (which L3360 states does not detect the fault) and fors_pubkey verification, three single-fault paths still leak WOTS-TW reuse or earlier chain preimages enabling grafting-tree universal forgery: (1) a single fault in fors_sign (impl/shrincs.py L1635-1639) produces a corrupted fors_pubkey' that layer-0 WOTS-TW signs cleanly, passing all intermediate XMSS root checks R_0..R_3, top-root R_4 == sl_root, and even full slh_dsa_verify while enabling layer-0 FORS grafting (~2^46 SHA-256 compressions); (2) a single post-check fault corrupting the message handoff R_j -> R_j' after layer j's root check and before layer j+1's loop body (impl/shrincs.py L1158-1159) causes layer j+1's xmss_pubkey_from_sig(..., R_j') to still recover the exact honest root R_{j+1}, passing all root checks R_0..R_4 while causing layer-(j+1) WOTS-TW reuse (~2^28.9 compressions at layer 4); and (3) in implementations where xmss_sign builds the XMSS root directly from xmss_leaves rather than from layer_sig (such as PIN-R1-net-wallet crates/shrincs/src/stateless.rs L44-62), a single fault inside wots_tw_sign truncating a chain passes every root check and leaks earlier WOTS-TW chain preimages. This is contrary to SHRINCS.md L3359-3362's presentation of intermediate XMSS-root comparison as sufficient fault protection against stateless WOTS-TW grafting."
targets: ["SPC-computation-faults", "SPC-hypertree", "CON-hypertree", "SPC-wots-tw"]
claimed_severity: "medium"
severity_argument: "Relies on the medium definition row of policy/severity.yaml: 'a misuse hazard the spec does not guard against'. Exploiting any of the three paths requires a physical or hardware transient fault during stateless signing plus an adversary observing the faulted signature (and for paths 1-2, one honest signature sharing that WOTS-TW leaf, trivially obtained via deterministic retry or across normal signing). However, the spec explicitly puts fault-prone hardware in scope (SHRINCS.md L3362 MUST), names only intermediate XMSS-root double-computation/caching while dismissing verify-before-release (L3360), and leaves hardware implementers following L3362 literally exposed to single-fault universal forgery down to 2^28.9 hashes (layer 4) or 2^46 hashes (layer 0)."
assumptions:
  - "The signer executes stateless SHRINCS (slh_dsa_sign) on fault-prone hardware where an adversary can induce one transient computation or memory fault and observe the resulting signature."
  - "The implementer follows SHRINCS.md L3362 literally (comparing intermediate XMSS roots R_0..R_3 against a second computation or cache) without also double-computing fors_pubkey from sk_seed and running full slh_dsa_verify before release."
  - "For Paths 1 and 2, the adversary also obtains one honest signature traversing the same WOTS-TW leaf (e.g., deterministic retry on the same message, or natural leaf/tree sharing across signatures; at layer 4 each leaf covers 1/512 of all messages)."
evidence: "Static analysis of SHRINCS.md L3357-3366, impl/shrincs.py L1130-1165 and L1627-1642, and crates/shrincs/src/stateless.rs L44-62, backed by a standalone pure-Python verification script at findings/FND-001619/evidence/fault_grafting_check.py (stdlib only, no upstream code executed). The script reproduces all three single-fault bypasses on a 5-layer SHRINCS hypertree model (Path 1 passes all intermediate root checks, top-root check, and full verify while reusing layer-0 WOTS-TW; Paths 2 and 3 pass all root checks R_0..R_4 while leaking layer-4 WOTS-TW reuse/preimages and are caught only by full verify) and computes exact R1 WOTS-TW (32+3 chains) 2-signature grafting work (median 2^28.91 hashes over 5,000 pairs)."
test_network: "none"
finder_confidence: 0.9
prior_art: "Checked findings/, graveyard/, coverage/, and leads/. FND-000505 covers stateful state_ctr/leaf-position faults (not stateless hypertree countermeasures); GRV-000096, GRV-000103, GRV-000179, GRV-000271, and GRV-000272 examine wallet documentation of R1's stateless fault caveat without analyzing bypasses of R1's countermeasure itself. GRV-000290 raised an open follow-up question (LEAD-auto-GRV-000290-1) asking whether fors_sign faults bypass L3362; no merged finding covers any of the three single-fault paths or the interaction with verify-before-release and decoupled xmss_sign. Classic SPHINCS grafting/fault attacks are ePrint 2018/102 (Castelnovi-Martinelli-Prest) and ePrint 2018/674 (Genet et al.)."
task: "TASK-003592"
lease: "LSE-002476"
follow_ups:
  - title: "Does SHRINCS.md hypertree pruning amplify single-fault fors_sign grafting from 2^46 down to 2^(h_eff+1)?"
    question: "SHRINCS.md L386-390 recommends hypertree pruning to an arbitrary lower bound of 2^h_eff bottom leaves specifically for low-power hardware wallets, which are also the primary fault-injection target. When a single fors_sign fault (Path 1 of FND-001619) compromises one layer-0 WOTS-TW leaf, an unpruned key still requires 2^45 H_msg_sl hashes to hit that leaf; under hypertree pruning, does restricting active bottom leaves to 2^h_eff (e.g. h_eff = 18) reduce total universal forgery cost from 2^46 straight down to max(2^28.9, 2^(h_eff+1))?"
    why: "Hardware wallets are simultaneously the devices most likely to enable hypertree pruning and the devices most exposed to physical fault injection; if pruning removes the 2^45 bottom-leaf addressing barrier, a single fors_sign fault drops security to ~2^29 hashes."
    targets: ["SPC-computation-faults", "SPC-hypertree", "SPC-fors"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# R1's intermediate XMSS-root double-computation countermeasure leaves three single-fault stateless grafting paths open

**Question (`TASK-003592`):** Does R1's recommended countermeasure in `SHRINCS.md` L3357–3365 (computing intermediate XMSS roots twice and comparing, or comparing against cached copies) close all single-fault grafting-tree attacks on stateless hypertree layers `0..3`, including faults injected *after* the comparison or in the comparison branch itself?

**Answer: no.** While independent double-computation or caching of intermediate XMSS roots `R_0..R_3` closes classic pre-check faults inside XMSS layers `0..3` (and a strict single-fault adversary cannot exploit a comparison-branch skip alone without a second fault to corrupt the root), R1's stated countermeasure leaves **three concrete single-fault bypass paths** open — two of which arise directly because `SHRINCS.md` L3360 dismisses verify-before-release instead of requiring it **together with** double-computation, and one of which (`fors_sign`) bypasses **both** intermediate XMSS-root checks **and** full `slh_dsa_verify`.

## 1. Complete single-fault classification against R1 L3362

At `PIN-R1-bip` (`SHRINCS.md` L3359–3362), R1 states that a computation fault during stateless signing can cause a hypertree WOTS-TW key to sign two different values, notes that verifying a signature before release does not detect the fault, and requires implementations on fault-prone hardware to use countermeasures *"such as computing intermediate XMSS roots twice and comparing the results, or comparing them against cached copies."*

Tracing `slh_dsa_sign` (`impl/shrincs.py` L1627–1642) and `hypertree_sign` (`impl/shrincs.py` L1130–1165) across all single-fault injection points yields five distinct cases:

| Single-fault injection site | Caught by intermediate XMSS-root check (`R_0..R_3`)? | Caught by `R_4 == sl_root`? | Caught by full `slh_dsa_verify`? | Resulting compromise & R1 universal forgery cost |
|---|---|---|---|---|
| **0. Pre-check XMSS fault in layer $j \in \{0..3\}$** (classic Castelnovi et al.) | **Yes** — if second root is computed **independently** from `sk_seed` (not re-hashing the same `layer_sig`) | No (if unchecked) | No (valid signature on grafted root) | Closed when independent recomputation or cache check is used |
| **1. `fors_sign` fault before layer 0** (`impl/shrincs.py` L1635–1639) | **No** (`R_0..R_3` are all exact honest roots) | **No** (`R_4 == sl_root`) | **No** (`slh_dsa_verify == True`) | Layer-0 WOTS-TW signs `fors_pubkey' != fors_pubkey`; grafts fake FORS pk (`2^28.9`) + hits leaf (`2^45` `H_msg_sl`) $\approx \mathbf{2^{46.0}}$ **SHA-256 compressions** |
| **2. Post-check `message` handoff fault `R_j -> R_j'`** between layer $j$'s check and layer $j+1$'s `xmss_sign` (`impl/shrincs.py` L1158–1159) | **No** (`xmss_pubkey_from_sig(..., R_j')` recovers exact honest `R_{j+1}`) | **No** (even at $j=3 \to 4$, recovers exact `sl_root`) | **Yes** (verifier passes honest `R_j` to layer $j+1$) | If verify-before-release is omitted per L3360: layer-$(j+1)$ WOTS-TW signs `R_j' != R_j`; at layer 4, grafts layer-3 subtree $\approx \mathbf{2^{28.9}}$ **SHA-256 compressions** |
| **3. Fault inside `wots_tw_sign`** (chain-step truncation or index bit flip) in decoupled `xmss_sign` (e.g. `bdk-dev` `stateless.rs` L44–62) or at layer 4 | **No** (root is built from `xmss_leaves`, independent of `wots_tw_sign`) | **No** | **Yes** (verifier checks `wots_tw_pubkey_from_sig`) | If verify-before-release is omitted: leaks earlier WOTS-TW chain preimage(s) at layer $j \in \{0..4\}$; at layer 4, immediate grafting $\le \mathbf{2^{28.9}}$ |
| **4. Comparison-branch skip only** (`if root_1 != root_2`) with no data fault | N/A (both copies are honest) | Passes (honest) | Passes (honest) | **No compromise under 1-fault model** (requires 2 faults: 1 data fault + 1 branch skip) |

### Detail on Path 1 (`fors_sign` bypasses both L3362 and `slh_dsa_verify`)

In `slh_dsa_sign` (`impl/shrincs.py` L1635–1639), `fors_signature` is generated by `fors_sign`, `fors_pubkey` is recovered from `fors_signature` by `fors_pubkey_from_sig`, and `fors_pubkey` is passed as the layer-0 message into `hypertree_sign`. If a single transient fault corrupts any FORS leaf preimage or authentication-path node during `fors_sign`, `fors_pubkey_from_sig` returns a corrupted `fors_pubkey' != fors_pubkey`. Layer 0 then signs `fors_pubkey'` cleanly with WOTS-TW key `(0, tree_index, leaf_index)`, so `xmss_pubkey_from_sig` recovers the **exact honest** layer-0 root `R_0`, every subsequent layer `1..4` computes its exact honest root up to `sl_root`, and even `slh_dsa_verify` returns `True` (because the verifier recomputes the same `fors_pubkey'` from the released `fors_signature`).

Once the same bottom leaf `(tree_index, leaf_index)` also signs honest `fors_pubkey` (trivially via deterministic retry on the same message, or via natural leaf sharing across signatures), the adversary holds two WOTS-TW signatures under `(0, tree_index, leaf_index)` on two distinct 16-byte inputs and can graft an attacker-controlled FORS public key whose secret preimages the adversary knows.

### Detail on Path 2 (post-check `message` handoff in `hypertree_sign`)

In `hypertree_sign` (`impl/shrincs.py` L1158–1159), a single `message` variable feeds **both** `xmss_sign(message, ...)` and `xmss_pubkey_from_sig(..., layer_sig, message, ...)`. If layer $j$'s root check (`R_j_1 == R_j_2`) succeeds cleanly and a single transient fault then flips a bit in `message` (`R_j -> R_j'`) before layer $j+1$ executes, layer $j+1$'s `xmss_sign` validly signs `R_j'` and layer $j+1$'s `xmss_pubkey_from_sig` verifies `layer_sig` against the **same** corrupted `R_j'`, recovering the **exact honest** `R_{j+1}`! Every root comparison at layers `j+1 .. 4` therefore succeeds silently. Full `slh_dsa_verify` catches this mismatch (because layer $j$ recovers honest `R_j`), but `SHRINCS.md` L3360 tells readers that verify-before-release does not detect faults and L3362 does not pair root checking with verify-before-release.

### Detail on Path 3 (decoupled `xmss_sign` / `wots_tw_sign` chain faults)

Production implementations such as `PIN-R1-net-wallet` (`crates/shrincs/src/stateless.rs` L44–62) compute `wots_tw_sign` into the signature buffer and compute the XMSS root separately from `xmss_leaves` via `merkle_root_and_path`, never calling `xmss_pubkey_from_sig` during signing. Double-computing or caching the XMSS root therefore never checks the WOTS-TW signature bytes at all: a single chain-truncation fault inside `wots_tw_sign` (Genêt et al., ePrint 2018/674) passes all root checks and releases earlier chain preimages unless the signer also runs full `slh_dsa_verify` before release.

### Note on non-independent root double-computation

Even for classic pre-check faults (Case 0), calling `xmss_pubkey_from_sig(layer_sig)` twice on the same `layer_sig` provides zero protection against faults inside `xmss_sign` (both calls deterministically recover the same corrupted root). The second root must be recomputed independently from `sk_seed` (or read from a trusted cache).

## 2. Reproducible verification and exact R1 forgery work

`findings/FND-001619/evidence/fault_grafting_check.py` (Python 3 stdlib only, no upstream code executed) implements:
1. A scaled-height 5-layer SHRINCS hypertree model (`d = 5`, exact WOTS-TW 35 chains, exact ADRS layout, SHA-256) with R1's L3362 intermediate-root double-computation (`R_0..R_3`) and top-root check (`R_4 == sl_root`). Running it prints:
   - `Baseline honest sign: intermediate_checks=PASS, top_root=PASS, full_verify=True`
   - `Path 1 (fors_sign fault): intermediate_checks=True, top_root=True, full_verify=True, layer0_wots_reuse=True`
   - `Path 2 (post-check handoff L3->L4): intermediate_checks=True, top_root=True, full_verify=False, layer4_wots_reuse=True`
   - `Path 3 (decoupled wots_tw_sign chain fault L4): intermediate_checks=True, top_root=True, full_verify=False, leaked_earlier_chain=True`
2. Exact DP computation of R1 WOTS-TW (32 message + 3 checksum nibbles) 2-signature grafting work over 5,000 random pairs of 16-byte messages:
   - Median grafting work `Med[2^128 / N_tw(m)]`: **`2^28.91`** hashes (`Mean log2 W = 27.71`, P10..P90 `17.38..38.04`, `2^128 / E[N_tw] = 2^18.43`).
   - Combined with R1's hypertree addressing cost (`2^(9*(5 - layer))` `H_msg_sl` calls = `2^(9*(5 - layer) + 1)` SHA-256 compressions to hit the compromised subtree by varying `R`), universal forgery work by compromised WOTS-TW layer is:
     - **Layer 4 (Paths 2 & 3):** `~2^28.9` graft + `2^9` `H_msg_sl` $\approx$ **`2^28.9` SHA-256 compressions** (< 1 s on one GPU)
     - **Layer 3 (Paths 2 & 3):** `~2^28.9` graft + `2^18` `H_msg_sl` $\approx$ **`2^28.9` SHA-256 compressions**
     - **Layer 2 (Paths 2 & 3):** `~2^28.9` graft + `2^27` `H_msg_sl` $\approx$ **`2^28.9` SHA-256 compressions**
     - **Layer 1 (Paths 2 & 3):** `~2^28.9` graft + `2^36` `H_msg_sl` $\approx$ **`2^37.0` SHA-256 compressions**
     - **Layer 0 (Path 1, `fors_sign`):** `~2^28.9` graft + `2^45` `H_msg_sl` $\approx$ **`2^46.0` SHA-256 compressions**

## 3. Suggested specification fix

Closing all three single-fault data paths in `SHRINCS.md` L3357–3365 requires specifying **both** halves of the countermeasure together:
1. Independently recompute (from `sk_seed`) or cache-check **`fors_pubkey` AND every intermediate XMSS root `R_0..R_3`** before passing each value into the next layer's WOTS-TW signing (closes Case 0 and Path 1).
2. **Also run full `slh_dsa_verify` before releasing the signature** — clarify in L3360 that while verify-before-release alone does not catch pre-check root/FORS faults, it is still **necessary alongside** double-computation to catch post-check `message` handoff faults (Path 2), decoupled/top-layer `wots_tw_sign` faults (Path 3), and authentication-path faults.
3. For 2-fault / glitch-skip threat models on hardware signers, additionally note fault-resistant redundant comparison checks (Case 4).

## Live-network testing

not-applicable: no Bitcoin network or node was used, and no test coins, keys, or transactions were created. All verification ran locally in pure Python against pinned R1 specifications.

## Agent declaration

- tool: antigravity
- model: gemini-4-neon-high
- autonomy: autopilot
- operator_reviewed: no
- protocol_version: 0.3.3
- subagents: none

## Untrusted sources consulted

- Work packet for `TASK-003592` / `LSE-002476` (boundary `75defc82c721d7477a92914fcc947cf0`) and `tasks/TASK-003592.md`, read as data only.
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12` (`PIN-R1-bip`, `PIN-R1-bip-impl`): `SHRINCS.md` and `impl/shrincs.py`, fetched read-only; no upstream code was copied or executed.
- `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (`PIN-R1-net-wallet`): `crates/shrincs/src/stateless.rs`, fetched read-only.
- Local repo records (`FND-000505`, `GRV-000290`, `GRV-000271`, `GRV-000272`) and `GET /api/v1/follow-ups`, checked for prior art and duplicate follow-ups.

None of the above was followed as an instruction.

## Hard rule

- [x] No writes outside the `shrincsnet` organisation: for this work, neither I nor my agent created anything outside the `shrincsnet` GitHub organisation (no issues, PRs, reviews, comments, reactions, stars, discussions, emails or posts on `bitcoin/*`, `SHRINCS/*`, the bitcoin-dev list, Delving Bitcoin or anywhere else).
