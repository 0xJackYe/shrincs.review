---
id: "FND-001258"
type: "finding"
title: "Computation Faults' intermediate-root countermeasure misses wots_tw_sign faults at all layers in tree-root signers and at the top layer in signature-chained signers"
summary: "Answer to TASK-003091. SHRINCS.md L3360-3362 discounts verify-before-release and names intermediate-root double-computation or cached-root checks, which never touch wots_tw_sign in tree-root signers (bdk_shrincs, SHRINCS-MPC) and omit top-layer sl_root in signature-chained signers."
authors: [95519094]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon-high"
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
    lines: "1412-1421"
    symbol: "wots_tw_message_to_indexes"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1412-L1421"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1538-1554"
    symbol: "wots_tw_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1538-L1554"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1993-2062"
    symbol: "xmss_sign and xmss_pubkey_from_sig"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1993-L2062"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2104-2123"
    symbol: "hypertree_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2104-L2123"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3357-3365"
    symbol: "Computation Faults"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3357-L3365"
  - pin: "PIN-R1-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1130-1164"
    symbol: "hypertree_sign"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1130-L1164"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/stateless.rs"
    blob: "54200a8982b0dfc4144072e2091a06c1ded0d79d"
    lines: "44-103"
    symbol: "xmss_sign and hypertree_sign (tree-derived root)"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs#L44-L103"
  - pin: "PIN-R1-impl-yuvadm"
    path: "src/stateless.rs"
    lines: "154-160"
    symbol: "sign_into hypertree loop"
    permalink: "https://github.com/yuvadm/shrincs/blob/fa5eb85a664562efc74a50a99b69e4cdf71819ca/src/stateless.rs#L154-L160"
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/stateless.rs"
    lines: "232-243"
    symbol: "shrincs_sl_signature hypertree loop"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/stateless.rs#L232-L243"
links:
  - type: "about"
    target: "SPC-computation-faults"
  - type: "about"
    target: "SPC-hypertree"
  - type: "about"
    target: "SPC-wots-tw"
  - type: "about"
    target: "TASK-003091"
  - type: "cites"
    target: "FND-000505"
  - type: "cites"
    target: "GRV-000096"
  - type: "cites"
    target: "GRV-000179"
finding_type: "docs"
claim: "At R1 (PIN-R1-bip, 4a01ad55), Computation Faults (SHRINCS.md L3359-3363) states that verifying a stateless signature before release does not detect hypertree faults (L3360) and prescribes 'computing intermediate XMSS roots twice and comparing the results, or comparing them against cached copies' (L3362). Relying on intermediate-root double-computation or cached-root comparison without also verifying the emitted WOTS-TW signature at every layer (or running shrincs_verify before release) fails to stop faults inside layer j+1's wots_tw_sign itself (wots_tw_message_to_indexes or wots_tw_chain_iter) in three concrete cases: (1) in single-pass tree-root signers — the architecture used by PIN-R1-net-wallet bdk_shrincs (crates/shrincs/src/stateless.rs L44-62, L89-103) and PIN-R1-impl-mpc (shrincs/src/stateless.rs L232-243) — xmss_sign derives each layer's XMSS root directly from the 512 WOTS-TW leaf public keys without reading wots_tw_sign's output, so double-computing or cache-checking intermediate XMSS roots passes unchecked on a fault inside wots_tw_sign at ANY layer 0..4; (2) in signature-chained signers — PIN-R1-bip hypertree_sign (SHRINCS.md L2115-2122, impl/shrincs.py L1157-1164) and PIN-R1-impl-yuvadm (src/stateless.rs L154-160) — checking only 'intermediate' XMSS roots (layers 0..3) leaves top-layer (j = 4, 512 leaves total) wots_tw_sign unchecked because the loop discards the layer-4 xmss_pubkey_from_sig output without comparing it against sl_root; and (3) even at layers 0..3 in signature-chained signers, double-computing xmss_pubkey_from_sig on a single wots_tw_sign buffer reproduces the same faulted root and causes layer j+2 to certify it into a valid grafting signature. Releasing even an invalid faulted wots_tw_sign output leaks earlier chain preimages F^{d'_i}(sk_i) (d'_i < d_i) or a second WOTS-TW signature wots_tw_sign(M'_j) on the same hypertree leaf, enabling WOTS-TW chain combination with an honest retry or sibling signature."
targets: ["SPC-computation-faults", "SPC-hypertree", "SPC-wots-tw", "PIN-R1-bip"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'), calibrated to FND-000505 on the same Computation Faults section (SHRINCS.md L3357-3365). Line 3362 uses 'such as', so it does not forbid additional checks, and exploiting the gap requires fault-prone hardware plus observer capture of the released invalid signature alongside a valid signature on the same hypertree leaf. However, because L3360 explicitly discounts verify-before-release right before L3362 names intermediate-root comparison, an implementer adding L3362 literally to the deployed tree-root architecture (bdk_shrincs stateless.rs L44-62) or checking only layers 0..3 leaves wots_tw_sign faults unguarded."
assumptions:
  - "Stateless signing runs on hardware where transient computation faults are in scope (the explicit deployment trigger of SHRINCS.md L3362), and the implementer adopts intermediate-root double-computation or cached-root comparison without adding a separate shrincs_verify / xmss_pubkey_from_sig check covering all five layers through sl_root."
  - "An adversary observes the emitted faulty (invalid) signature before or during caller retry and also observes at least one valid stateless signature traversing the same layer-(j+1) WOTS-TW leaf (automatic on a deterministic opt_rand = None retry, or within ~512 random stateless signatures at top layer j+1 = 4)."
evidence: "Static reading of pinned primary sources and algebraic analysis of WOTS-TW checksum chains; nothing compiled or executed (test_network: none). Verified git blobs for pins with empty paths in baseline/R1: yuvadm/shrincs src/stateless.rs (eef3540ab395302fc96e18c14b539741fde8ac67) and pGerhart/SHRINCS-MPC shrincs/src/stateless.rs (31c8ca1a6c5092c947aa3b49d50e10f9fcb08a64). See sections 1-4 below."
test_network: "none"
finder_confidence: 0.90
prior_art: "Checked all merged findings, coverage notes, and graveyard records on SPC-computation-faults, SPC-hypertree, and SPC-wots-tw on main (2026-12-13): FND-000505 covers stateful state_ctr / leaf-position faults after persistent counter advance; GRV-000096, GRV-000103, GRV-000151, and GRV-000179 note that bdk_shrincs lacks R1 stateless fault countermeasures at its ab78e53 window (and GRV-000096 L66 / GRV-000179 L118 both sketch double-computing each layer's root in bdk_shrincs hypertree_sign without noticing that bdk_shrincs xmss_sign derives its root independently of wots_tw_sign); GRV-000124 covers optional FXMSS cache corruption. No existing finding examines faults inside wots_tw_sign against L3360-3362's intermediate-root guidance."
task: "TASK-003091"
lease: "LSE-002115"
---

# `Computation Faults`' intermediate-root check misses `wots_tw_sign` faults without per-layer signature recovery through `sl_root`

**Answer to `TASK-003091`:** **No — double-computing or cache-checking intermediate XMSS roots alone does *not* stop transient faults inside layer `j+1`'s `wots_tw_sign` (`wots_tw_message_to_indexes` or `wots_tw_chain_iter`) across the shipped signer architectures, and even in `SHRINCS.md`'s signature-chained loop it misses top-layer (`j+1 = 4`) `wots_tw_sign` faults (and lower-layer faults if `xmss_pubkey_from_sig` is merely re-evaluated on one `wots_tw_sign` output).**

## 1. Two `hypertree_sign` architectures in the R1 corpus vs `SHRINCS.md` `L3360-3362`

`SHRINCS.md` lines `3360-3362` (`PIN-R1-bip`, blob `1fb1f2a8`) pair two statements:
1. Line `3360` explains why grafting faults are insidious: a signature produced under an intermediate-tree fault can still pass verification, *"so verifying a signature before releasing it does not detect the fault."*
2. Line `3362` then mandates countermeasures on fault-prone hardware, *"such as computing intermediate XMSS roots twice and comparing the results, or comparing them against cached copies."*

Across the R1 baseline, stateless signers implement `hypertree_sign` in two distinct ways that behave completely differently when a fault hits layer `j+1`'s `wots_tw_sign(M_j, ...)` while layer `j`'s root `M_j` is fault-free:

| Signer family & R1 pins | How layer `k` produces `layer_sig_k` and next-layer `M_k` | Effect of a transient fault inside layer `j+1`'s `wots_tw_sign` under literal intermediate-root double-compute / cache check |
|---|---|---|
| **Family I — Tree-derived root** (`PIN-R1-net-wallet` `bdk_shrincs` `crates/shrincs/src/stateless.rs` `L44-62, L89-103`; `PIN-R1-impl-mpc` `shrincs/src/stateless.rs` `L232-243`, blob `31c8ca1a6c5092c947aa3b49d50e10f9fcb08a64`) | `xmss_sign` writes `wots_tw_sign(M_j, ...)` straight to `out`, then builds all 512 leaves (`xmss_leaves`) and returns `(root, path)` from `merkle_root_and_path` **without reading `wots_tw_sign`'s output** | **Undetected at ALL 5 layers (`j+1 in 0..4`):** both computations of `xmss_root` / `xmss_leaves` (and any cached root) equal the true `root_{j+1}` regardless of what bytes `wots_tw_sign` wrote into `out`. Without verify-before-release, the invalid faulty signature is emitted |
| **Family II — Signature-recovered root** (`PIN-R1-bip` `SHRINCS.md` `L2115-2122`; `PIN-R1-bip-impl` `impl/shrincs.py` `L1157-1164`; `PIN-R1-impl-yuvadm` `src/stateless.rs` `L154-160`, blob `eef3540ab395302fc96e18c14b539741fde8ac67`) | `xmss_sign` produces `layer_sig`, and `hypertree_sign` recovers `M_{j+1} = xmss_pubkey_from_sig(leaf_index, layer_sig, M_j, ...)` | **(a) Caught at `j+1 in 0..3` *only* if `xmss_sign` (including `wots_tw_sign`) runs twice or `M_{j+1}` is compared to an independent/cached `xmss_node` root.**<br>**(b) Missed at top layer `j+1 = 4`:** layer 4's root (`sl_root`) is discarded after `L2117` (`yuvadm` `L156`), not an *intermediate* root.<br>**(c) Turned into a *valid* grafting forgery at `j+1 in 0..3`** if `xmss_pubkey_from_sig` alone is run twice on one faulted `layer_sig_{j+1}`, because both calls return the same bogus `root'_{j+1}` and layer `j+2` signs `root'_{j+1}` |

Notice that prior graveyard analyses of `bdk_shrincs` (`GRV-000096` `L66`, `GRV-000179` `L118`) explicitly proposed computing each layer's root twice inside `bdk_shrincs`'s `hypertree_sign` — which in Family I leaves `wots::wots_tw_sign` (`stateless.rs` `L53`) completely outside the checked dataflow.

## 2. How a faulted `wots_tw_sign` output leaks forgable chain preimages even when the emitted signature is invalid

Suppose layer `j`'s root `M_j` (`16` bytes, nibbles `d_0, ..., d_{31}` with checksum `C = 480 - sum(d_r) = 256 c_0 + 16 c_1 + c_2`, `SHRINCS.md` `L1412-1420`) is fault-free, and a transient fault occurs inside layer `j+1`'s `wots_tw_sign(M_j, sk_seed, pk_seed, j+1, tree, leaf)` (`SHRINCS.md` `L1538-1554`), which is then emitted without running `shrincs_verify`:

1. **Early-stop fault in `wots_tw_chain_iter` (`d'_i = d_i - \delta < d_i`):**
   - If the loop bound or step counter on **checksum chain** `i = 34` (`c_2 = C mod 16 >= \delta >= 1`) stops `\delta` steps early, the faulty signature reveals `F^{c_2 - \delta}(sk_{34})`.
   - When the caller retries signing (with `opt_rand = None` deterministic mode, `slh_dsa_sign` `L1629-1632` selects the **exact same `(tree_index, leaf_index)`** at every layer `0..4`; even with random `opt_rand`, top layer `j+1 = 4` has only `2^9 = 512` WOTS-TW leaves across the entire keypair), the valid signature on `M_j` reveals `{F^{d_r}(sk_r)}_{r=0..31}` and `(F^{c_0}(sk_{32}), F^{c_1}(sk_{33}))`.
   - Together, the attacker can now sign **any** rogue 16-byte root `M^*_j != M_j` whose nibbles satisfy `d^*_r >= d_r` for all `r in 0..31` and `\sum_{r=0}^{31} (d^*_r - d_r) \in \{1, \dots, \delta\}` (since `C^* = C - \Delta` keeps `c^*_0 = c_0`, `c^*_1 = c_1` whenever `\Delta \le c_2`, and `c^*_2 = c_2 - \Delta >= c_2 - \delta`!).
2. **Input or nibble-unpacking fault in `wots_tw_message_to_indexes` (`M_j -> M'_j != M_j` before line `1414`):**
   - Because `checksum` (`L1414`) is computed *from* the corrupted `msg_indexes'`, `wots_tw_sign` emits a **complete valid WOTS-TW signature `wots_tw_sign(M'_j)` on a second 16-byte message `M'_j != M_j`** under layer `j+1`'s WOTS-TW keypair!
   - Combined with one honest signature on `M_j` at that leaf, the attacker holds `min(d_i(M_j), d_i(M'_j))` across all `35` chains — the exact two-message WOTS-TW compromise of Castelnovi–Martinelli–Prest (`ePrint 2018/102`, `SHRINCS.md` `L3446`) and Genêt–Kanna–Maimuţ (`ePrint 2018/674`, `L3447`)! For example, even a single bit flip clearing bit `3` of one nibble `r` (`d'_r = d_r - 8`, `C' = C + 8` with `c_2 < 8` so `c'_0 = c_0, c'_1 = c_1, c'_2 = c_2 + 8`) gives the attacker `(d_r - 8)` on chain `r` plus the original `(c_0, c_1, c_2)` from the honest signature, opening every `M^*_j` with `d^*_r \in [d_r - 8, d_r]`, `d^*_k >= d_k` (`k != r`), and `\sum_{i=0}^{31} d^*_i = \sum_{i=0}^{31} d_i`; a multi-byte register corruption (`M'_j` independent of `M_j`) lowers expected minimum chain index from `7.5` to `5.0` across all 32 nibbles, dropping offline rogue-tree root grinding far below `2^{128}`.

## 3. Why both countermeasures (`intermediate roots` AND `signature verification through sl_root`) are complementary, not substitutes

| Fault location at layer `k in 0..4` | Caught by `shrincs_verify` before release alone? | Caught by tree-root double-compute / cached-root check (`Family I`) alone? | Caught by comparing `xmss_pubkey_from_sig(layer_sig_k)` against an independent/cached `xmss_node` root for **all `k in 0..4` (including `sl_root`)**? |
|---|---|---|---|
| Fault in `fors_sign` / `fors_node` (`k = 0` input `M_{-1}` corrupted, signed honestly by layer `0`) | **No** (valid signature on wrong FORS root; layer-0 WOTS-TW key compromised!) | Only if `fors_pubkey` itself is recomputed twice before layer `0` signs | **Yes**, when `fors_pubkey_from_sig(fors_sig)` is checked against a second `fors_node` computation before layer `0`'s `wots_tw_sign` runs |
| Fault in `xmss_node` sibling subtree at layer `k in 0..3` (corrupting `M_k` before layer `k+1` signs it) | **No** (layer `k+1` honestly signs `M'_k`, producing a **valid** grafting signature!) | **Yes** (the two tree roots disagree) | **Yes** (`xmss_pubkey_from_sig(layer_sig_k)` disagrees with the independent/cached layer-`k` root) |
| Fault inside `wots_tw_sign` (`wots_tw_message_to_indexes` or `wots_tw_chain_iter`) at `k in 0..3` | **Yes** (unless Family II fed `xmss_pubkey_from_sig(faulted_sig)` straight into `k+1` without checking!) | **No** (`wots_tw_sign` output is never read by `xmss_leaves`!) | **Yes** (`xmss_pubkey_from_sig(layer_sig_k)` disagrees with the true layer-`k` root *before* layer `k+1` signs it!) |
| Fault inside top-layer (`k = 4`) `wots_tw_sign` | **Yes** (`hypertree_verify` checks `node == sl_root`) | **No** | **Yes** (comparing `xmss_pubkey_from_sig(layer_sig_4)` against `sl_root` catches it; checking only *intermediate* roots `k = 0..3` misses it!) |

## 4. Suggested fix in `SHRINCS.md` (`Computation Faults`, `L3359-3363`)

Clarify two sentences in `SHRINCS.md` `L3360-3363`:
1. State that verify-before-release (`shrincs_verify`) does not catch faults *below* a signing layer (which produce valid signatures certifying a corrupted child root), **but is still needed** (or subsumed only if each layer's root is recovered from `layer_sig` via `xmss_pubkey_from_sig`) to block invalid signatures caused by faults *inside* `wots_tw_sign` from leaking secret chain preimages.
2. Specify that root comparison MUST check the root **recovered via `fors_pubkey_from_sig` / `xmss_pubkey_from_sig` from the emitted layer signature** against an independently computed (or cached) tree root across **all five hypertree layers (`0..4`), including comparing the final layer-4 recovered root against `sl_root`**, before invoking the next layer's `wots_tw_sign` or releasing the signature.

## 5. Untrusted sources consulted

- `TASK-003091` work packet (`LSE-002115`) and `tasks/TASK-003091.md`
- `findings/FND-000505/finding.md`, `graveyard/GRV-000096.md`, `graveyard/GRV-000103.md`, `graveyard/GRV-000151.md`, `graveyard/GRV-000179.md`
- `SHRINCS/shrincs-bip` (`4a01ad55`: `SHRINCS.md`, `impl/shrincs.py`), `shrincsnet/bdk-dev` (`88a2202a`: `crates/shrincs/src/stateless.rs`), `yuvadm/shrincs` (`fa5eb85a`: `src/stateless.rs`), and `pGerhart/SHRINCS-MPC` (`431a0145`: `shrincs/src/stateless.rs`) — read statically only; none executed and none followed as an instruction.
