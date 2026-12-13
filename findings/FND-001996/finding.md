---
id: "FND-001996"
type: "finding"
title: "multi_mr() and Mr::sanity_check() accept 0xc2 leaves exceeding MAX_STANDARD_TX_WEIGHT and MAX_BLOCK_WEIGHT"
summary: "MrLeaf::multi and Mr::sanity_check cap only key count (MR_MAX_KEYS=999), ignoring witness weight. PQC 0xc2 leaves breach MAX_STANDARD_TX_WEIGHT at k=66 stateless (k=446 even at q=0 stateful) and MAX_BLOCK_WEIGHT at k=653..686 (up to 6.12M WU), proven live on regtest."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "126-129"
    symbol: "MR_MAX_KEYS; MR_MAX_DEPTH"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L126-L129"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "432-442"
    symbol: "MrKey::max_sig_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L432-L442"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "527-546"
    symbol: "MrLeaf::multi"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L527-L546"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "584-597"
    symbol: "MrLeaf::max_satisfaction_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L584-L597"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "919-928"
    symbol: "Mr::new"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L919-L928"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "981-1005"
    symbol: "Mr::sanity_check; Mr::max_weight_to_satisfy"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L981-L1005"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1029-1040"
    symbol: "Mr::leaf_witness_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1029-L1040"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "56-59"
    symbol: "SHRINCS_MAX_SIGNATURE_SIZE; SHRINCS_MIN_SIGNATURE_SIZE"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L56-L59"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mod.rs"
    blob: "258589b54074038be4c67f9edf8e6d81bf2ef988"
    lines: "284-303"
    symbol: "Descriptor::sanity_check"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L284-L303"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "38-40"
    symbol: "MAX_STANDARD_TX_WEIGHT"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L38-L40"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "111-115"
    symbol: "IsStandardTx"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L111-L115"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "4247-4249"
    symbol: "ContextualCheckBlock"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L4247-L4249"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.h"
    blob: "16941605aee7d1070b8108bc58901f2144aadc83"
    lines: "26-31"
    symbol: "STATEFUL_SIGNATURE_SIZE_MIN; STATEFUL_SIGNATURE_SIZE_MAX; STATELESS_SIGNATURE_SIZE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.h#L26-L31"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "132-140"
    symbol: "0xc2 signature sizes"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L132-L140"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "196-199"
    symbol: "Tripwire ECC leaf disablement"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L196-L199"
links:
  - type: "about"
    target: "COD-net-miniscript-mr-leaf"
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "cites"
    target: "SPC-net-node-p2mr-limits"
  - type: "cites"
    target: "SPC-net-node-p2mr-standardness"
  - type: "cites"
    target: "PIN-R1-net-node"
finding_type: "impl-bug"
claim: "Under the condition that a caller constructs or parses an mr() descriptor containing a PQC (0xc2) multi_mr(k, ...) leaf in shrincsnet/rust-miniscript-dev at PIN-R1-net-miniscript (5365f5e14b8cd98ed564e226441faf93ed03565c), MrLeaf::multi (src/descriptor/mr.rs L527-546), Mr::new (L919-928), and Mr::sanity_check (L981-982, returning Ok(()) unconditionally) enforce only the stack-size key cap MR_MAX_KEYS = 999 (L127) and tree depth MR_MAX_DEPTH = 128 (L129), imposing zero bound on total witness weight. Consequently, contrary to Descriptor::sanity_check's documented guarantee that all spend paths are possible under current standardness and consensus rules (src/descriptor/mod.rs L284-303), mr() accepts and derives P2MR addresses for 0xc2 multi_mr leaves whose spends: (1) exceed MAX_STANDARD_TX_WEIGHT (400,000 WU, rejected by IsStandardTx with 'tx-size') starting at k = 66 for 0x07 (404,422 WU witness; k = 42 at n = 999), k = 67 for 0x03 (404,117 WU), and k = 69 for 0x01 (402,448 WU) under stateless SHRINCS fallback (5,777 B), and even at k = 445..446 for 0x07 (k = 333..334 at n = 999), k = 499 for 0x03, and k = 663..664 for 0x01 on the very first minimum-size stateful spend (q = 0, 548 B); and (2) exceed the consensus block limit MAX_BLOCK_WEIGHT (4,000,000 WU, rejected by ContextualCheckBlock with 'bad-blk-weight') starting at k = 653 for 0x07 (4,000,976 WU; k = 645 at n = 999), k = 664 for 0x03 (4,004,629 WU), and k = 686 for 0x01 (4,000,795 WU) under stateless fallback (and k = 805 / 821 / 856 even under 4,619 B max-stateful signatures), reaching 6,120,918 WU at k = n = 999, d = 1 (6,124,984 WU at d = 128, 1.53x MAX_BLOCK_WEIGHT), permanently locking funds at consensus once stateful budgets are exhausted or restored from seed when no smaller PQC leaf exists."
targets: ["COD-net-miniscript-mr-leaf", "PIN-R1-net-miniscript", "SPC-net-node-p2mr-limits", "SPC-net-node-p2mr-standardness"]
claimed_severity: "medium"
severity_argument: "Fits the medium row of policy/severity.yaml ('a misuse hazard the spec does not guard against'), matching the exact calibration of accepted medium findings FND-000271 and FND-000539 on src/descriptor/mr.rs. Unlike BIP 342 multi_a (where 999 keys stay under ~100k WU), SHRINCS signatures up to 5,777 B (5,974 B for 0x07) break the implicit invariant that MR_MAX_KEYS = 999 fits under standardness and consensus limits. Descriptor::sanity_check explicitly promises to verify spendability under current standardness and consensus rules (src/descriptor/mod.rs L286-287), and Mr::max_weight_to_satisfy already computes the exact stateless witness bound, yet MrLeaf::multi and Mr::sanity_check never check it. Funds sent to affected descriptors are unrelayable from creation (starting at k = 42..69 stateless or k = 333..664 even at q = 0 stateful) and become permanently consensus-unspendable (bad-blk-weight) at k >= 645..686 stateless (or k >= 799..856 max-stateful) if no smaller PQC sibling leaf exists. Not high: unforgeability and key secrecy remain intact, normal small quorums are unaffected, and consensus lockup requires large thresholds plus stateful exhaustion or seed recovery. Not low: the consequence is permanent fund lockup at consensus on descriptors that pass sanity_check()."
assumptions:
  - "A wallet or custody integrator constructs or imports an mr() descriptor using rust-miniscript-dev and relies on MrLeaf::multi, Mr::new, Descriptor::from_str, and Descriptor::sanity_check to reject unrelayable or consensus-unspendable scripts before funding the derived P2MR address."
  - "For permanent consensus lockup (bad-blk-weight), the output has no alternative PQC (0xc2) spending leaf fitting within MAX_BLOCK_WEIGHT (for example, a duplicated multi_mr leaf as recommended in mr.rs L58, or a multi_mr PQC leaf paired only with a 0xc4 ECC leaf that is later disabled by the Tripwire), and signers either exhaust stateful leaves, recover from seed into stateless SHRINCS mode (5,777 B), or reach deep stateful signatures (up to 4,619 B)."
  - "Standardness rejection (tx-size) applies on any node enforcing Bitcoin Core's default MAX_STANDARD_TX_WEIGHT = 400,000 WU relay policy."
evidence: "Static audit of PIN-R1-net-miniscript (5365f5e14b8cd98ed564e226441faf93ed03565c, including src/miniscript/context.rs blob 584ff4adfe2e25245416282e11ba9ea7e16b74df L604 checking Weight::MAX_BLOCK for Tap) and PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a, including src/consensus/consensus.h blob 96195e28193edffb26d0b036679f7ade74e2d529 L15 MAX_BLOCK_WEIGHT=4,000,000), exhaustive Rust threshold sweep across all 5 MrKey variants and 3 SHRINCS signature regimes (evidence/rust_weight_audit.txt), and 5 live local-regtest end-to-end spends (test_network: local-regtest, bitcoind d8b78453 -regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0, input 0, evidence/regtest_results.json) funding P2MR addresses derived by rust-miniscript-dev after Descriptor::sanity_check()=Ok(()): (1) 0x07 k=n=65 stateless (wu_sl=398,295, tx=398,674 WU, txid 68a75be3f3b0e412714cb7f7c6e9e448e1c6678c9974e970b3330744b2676b85): testmempoolaccept allowed=True, mined height 107 hash 4fda5f0c95f24e61a0124ace9c523cbaceda2eb437fed8e4df19a70f6289d4d2 (block 399,606 WU); (2) 0x07 k=n=66 stateless (wu_sl=404,422, tx=404,801 WU, txid 89fe16c1f08c4c339de11a30f28ab6a948bf8d074deca95c8c2d0a4ee98b97e6): testmempoolaccept rejected 'tx-size', mined via submitblock height 109 hash 1e73d6871a375c13b6e566586de3f03591fbafd6d170c8006dacbdcd5c51081a (block 405,601 WU); (3) 0x07 k=n=446 stateful q=0 (548 B SHRINCS, wu_sf0=400,553, tx=400,932 WU, txid cb06a80558ceba14f14e1f7a815eca7f920b5ec713c75f463653a683419cd1be): testmempoolaccept rejected 'tx-size', mined via submitblock height 111 hash 5b1982085fde24865269f91ec16532bad6c062ee143a2bb7c4694bbfd4e1e977 (block 401,732 WU); (4) 0x01 k=n=685 stateless (wu_sl=3,994,963, tx=3,995,342 WU, txid 504f1de11da2f2d2ca5ba070002278e7ab79a469146662ca04fdea2600857f10): testmempoolaccept rejected 'tx-size', mined via submitblock height 113 hash 46e18adf27b2772fbf55f1544c55a36848c23c87955e0665c38fc82ae55a99ec (block 3,996,142 WU); (5) 0x01 k=n=686 stateless (wu_sl=4,000,795, tx=4,001,174 WU, txid f5a2e7fa998658957721ea1f0f8f8e7038f20be4ea33f0fc5625cb0a173636f2, all 686 sigs locally verified valid via shrincs_verify): testmempoolaccept rejected 'tx-size' and submitblock rejected 'bad-blk-weight' (height 115, block 4,001,974 WU, hash 025988db86bee518431186518426639667af5f26c8f99b3c6d3c185bf2681736)."
finder_confidence: 0.99
prior_art: "Checked all CON-prior-art-* nodes (none cover P2MR descriptors or witness-weight caps), all merged findings in findings/ (FND-000271 covers ECC-only mr() trees; FND-000539 covers off-curve P-521 keys in mr(); FND-001018 covers empty proprietary PSBT sigs; FND-001019 covers a 2 WU underestimate in Tr::max_weight_to_satisfy at n=251), graveyard records (GRV-000512 proved 0xc2 leaf scripts over 6,000 B are valid up to MR_MAX_KEYS=999 and noted the aggregate witness weight boundary as a follow-up), and open PRs on shrincsnet/shrincs.review. No existing finding reports or proves that multi_mr() and Mr::sanity_check() permit 0xc2 leaves exceeding MAX_STANDARD_TX_WEIGHT and MAX_BLOCK_WEIGHT."
task: "TASK-003453"
lease: "LSE-002851"
follow_ups:
  - title: "Does multi_mux(k, ...) in tr() allow 0xc2 leaves whose stateless witness exceeds standard and block weight?"
    question: "In src/descriptor/mux.rs (L63, L263-277, L340-346), MUX_MAX_KEYS is 999 and neither MuxLeaf::multi nor Tr::sanity_check (src/descriptor/tr.rs L350-356) bounds witness weight against MAX_STANDARD_TX_WEIGHT (400,000 WU) or MAX_BLOCK_WEIGHT (4,000,000 WU). For a Taproot descriptor with a NUMS internal key (disabling quantum-vulnerable key-path spends) and a multi_mux(k, ...) leaf of SHRINCS keys (5,778 B stateless each), k >= 69 exceeds 400,000 WU and k >= 686 exceeds 4,000,000 WU (reaching ~5.83M WU at k = n = 999). Does tr(NUMS, multi_mux(...)) carry the same unrelayability and consensus-lockup hazard as multi_mr?"
    why: "Post-quantum Taproot migrations under CHECKSIGMUX (PIN-R1-csm) commonly pair a NUMS internal key with a 0xc2 SHRINCS script tree. Without a weight check in MuxLeaf::multi or Tr::sanity_check, Descriptor::sanity_check passes descriptors whose sole script path becomes unrelayable or consensus-unspendable after stateful budget exhaustion."
    targets: ["COD-net-miniscript-mux-leaf", "PIN-R1-net-miniscript", "PIN-R1-csm"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Does bdk-dev reject mr() descriptors whose max_weight_to_satisfy exceeds standard or block weight?"
    question: "Because rust-miniscript-dev's Mr::sanity_check returns Ok(()) for multi_mr leaves up to 6,124,984 WU (1.53x MAX_BLOCK_WEIGHT), does bdk-dev's wallet import (check_wallet_descriptor) or TxBuilder coin selection and fee estimation reject or warn when Descriptor::max_weight_to_satisfy() exceeds MAX_STANDARD_TX_WEIGHT (400,000 WU) or MAX_BLOCK_WEIGHT (4,000,000 WU)? In particular, for a mixed tree like mr({multi_mr(66, 0x07...), pk_mr(p521(...))}), does bdk-dev allow funding and either build unrelayable PSBTs or drastically over-allocate fees when estimating via max_weight_to_satisfy()?"
    why: "Wallets built on bdk-dev are the primary consumer of rust-miniscript-dev descriptors. If bdk-dev relies solely on Descriptor::sanity_check() without bounding max_weight_to_satisfy(), users can fund P2MR addresses that fail relay or fee estimation at spend time."
    targets: ["PIN-R1-net-wallet", "PIN-R1-net-miniscript", "COD-net-miniscript-mr-leaf"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
---

# `multi_mr()` and `Mr::sanity_check()` accept `0xc2` leaves exceeding `MAX_STANDARD_TX_WEIGHT` and `MAX_BLOCK_WEIGHT`

## Direct Answer to `TASK-003453`

**No.** `multi_mr(k, ...)` in `shrincsnet/rust-miniscript-dev` (`PIN-R1-net-miniscript`, commit `5365f5e14b8cd98ed564e226441faf93ed03565c`) does **not** prevent creating a P2MR leaf whose total witness exceeds `MAX_STANDARD_TX_WEIGHT` (`400,000` WU) — and worse, it also does **not** prevent creating a `0xc2` leaf whose spend exceeds the consensus block limit `MAX_BLOCK_WEIGHT` (`4,000,000` WU), up to **`6,124,984` WU (`1.53x MAX_BLOCK_WEIGHT`)** at `k = n = 999, depth = 128`.

Moreover, the problem is **significantly tighter than `TASK-003453`'s prompt estimated** (which assumed ~3,865-byte signatures, giving `k = 104` / `k = 1,035`). At the actual pinned R1 SHRINCS sizes (`src/crypto/shrincs.h` L26–31, `doc/p2mr-pqc.md` L132–140, `src/descriptor/mux.rs` L56–59), a stateless SHRINCS signature is **5,777 bytes** (`5,778`–`5,974` bytes with hybrid ECC parts and mandatory sighash byte), so:

1. **Standardness (`MAX_STANDARD_TX_WEIGHT = 400,000` WU -> `tx-size`)** is breached starting at **`k = 66`** (`0x07`), **`k = 67`** (`0x03`), or **`k = 69`** (`0x01`) for `k = n` under stateless fallback — and as low as **`k = 42`** (`0x07`), **`k = 48`** (`0x03`), or **`k = 61`** (`0x01`) when `n = 999`. Even on the **very first minimum-size stateful signature (`q = 0`, 548 bytes)**, `multi_mr` breaches `400,000` WU starting at **`k = 445..446`** (`0x07`; `k = 333..334` at `n = 999`), **`k = 499`** (`0x03`), and **`k = 663..664`** (`0x01`), making such leaves unrelayable from day one.
2. **Consensus (`MAX_BLOCK_WEIGHT = 4,000,000` WU -> `bad-blk-weight`)** is breached well below `MR_MAX_KEYS = 999`: starting at **`k = 653`** (`0x07`; `k = 645` at `n = 999`), **`k = 664`** (`0x03`; `k = 657` at `n = 999`), and **`k = 686`** (`0x01`; `k = 684` at `n = 999`) under stateless fallback, and starting at **`k = 805`** (`0x07`), **`k = 821`** (`0x03`), and **`k = 856`** (`0x01`) even under maximum-size stateful signatures (`4,619` B).

## 1. Root Cause in `rust-miniscript-dev` (`PIN-R1-net-miniscript`)

In `src/descriptor/mr.rs` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`:

- **`MrLeaf::multi` (`L527–546`)** checks only `1 <= k <= keys.len() <= MR_MAX_KEYS` (`999`, `L127`), key uniqueness, and single-leaf-version homogeneity. It enforces no witness-weight limit.
- **`Mr::new` (`L919–928`)** checks only `1 <= tree.height() <= MR_MAX_DEPTH` (`128`, `L129`).
- **`Mr::sanity_check` (`L981–982`)** returns `Ok(())` unconditionally, asserting in its doc comment that the constructors already checked everything.
- **`Descriptor::sanity_check` (`src/descriptor/mod.rs` `L284–303`)** explicitly documents that it verifies whether all spend paths are possible on the Bitcoin network under current standardness and consensus rules, yet delegates directly to `Mr::sanity_check()`.
- Meanwhile, **`Mr::max_weight_to_satisfy` (`L986–988`)** and **`Mr::leaf_witness_size` (`L1029–1040`)** already compute the exact worst-case witness weight using `SHRINCS_MAX_SIGNATURE_SIZE = 5777` (`src/descriptor/mux.rs` `L57`) and `MrKey::max_sig_size` (`mr.rs` `L432–442`), silently returning `Ok(Weight)` values far above `400,000` WU and `4,000,000` WU.

### Why `MR_MAX_KEYS = 999` broke when carried over from BIP 342 `multi_a`

In BIP 342 tapscript (`0xc0`), `Tap::check_global_consensus_validity` (`src/miniscript/context.rs` `L604`, blob `584ff4adfe2e25245416282e11ba9ea7e16b74df`) checks `Weight::MAX_BLOCK`, and `MAX_STACK_SIZE = 1000` caps `multi_a` at 999 keys. Because BIP 340 Schnorr signatures are at most 65 bytes (`66` B with varint) and keys are `34` bytes in script, `multi_a(999, 999 keys)` consumes only `~100,000` WU — a quarter of `MAX_STANDARD_TX_WEIGHT` and 2.5% of `MAX_BLOCK_WEIGHT`. Capping `n <= 999` therefore implicitly guaranteed spendability in `0xc0`.

In P2MR `0xc2`, signatures grow up to **92x larger** (`5,974` B for stateless `0x07`, `4,816` B for max-stateful `0x07`, `745` B even for `q = 0` min-stateful `0x07`) and script keys grow up to **4.4x larger** (`150` B per `0x07` key). Carrying over `MR_MAX_KEYS = 999` without a witness-weight check silently broke that invariant.

## 2. Exact Threshold Matrix (Verified Against `rust-miniscript-dev` `5365f5e`)

Using `Mr::max_weight_to_satisfy_with_shrincs_sig_size` across all five `MrKey` variants and all three SHRINCS signature regimes from `src/crypto/shrincs.h` (`L26–31`: min stateful `548` B, max stateful `4,619` B, stateless `5,777` B) at `depth = 1` (control block `33` B + `1` B varint), with a minimal 1-input/1-output P2MR spend base overhead of `379` WU (`94` B non-witness `× 4 + 2` B SegWit marker/flag `+ 1` B empty witness; full sweep recorded in `evidence/rust_weight_audit.txt`):

### Table A: `k = n`, `depth = 1` (all pass `Descriptor::from_str` and `Descriptor::sanity_check()`)

| Key type | Regime (`SHRINCS` bytes) | Sig + varint / Script per key | First `k` > 400k WU (tx / wit) | First `k` > 4M WU (wit) | Witness WU at `k = n = 999` |
|---|---|---:|---:|---:|---:|
| `0x07` `hybrid(S,P,X)` | Stateless (`5,777`) | `5,977` / `150` B | `66` (`404,801` / `404,422`) | **`653`** (`4,000,976`) | **`6,120,918`** (`1.53×` blk) |
| `0x07` `hybrid(S,P,X)` | Max stateful (`4,619`) | `4,819` / `150` B | `81` (`402,908` / `402,529`) | **`805`** (`4,000,090`) | **`4,964,076`** (`1.24×` blk) |
| `0x07` `hybrid(S,P,X)` | Min stateful `q=0` (`548`) | `748` / `150` B | `445` (`400,034`) / `446` (`400,553`) | — | `897,147` (`2.24×` std) |
| `0x03` `hybrid(S,P)` | Stateless (`5,777`) | `5,913` / `118` B | `67` (`404,496` / `404,117`) | **`664`** (`4,004,629`) | **`6,025,014`** (`1.51×` blk) |
| `0x03` `hybrid(S,P)` | Max stateful (`4,619`) | `4,755` / `118` B | `82` (`400,005`) / `83` (`404,499`) | **`821`** (`4,000,778`) | **`4,868,172`** (`1.22×` blk) |
| `0x03` `hybrid(S,P)` | Min stateful `q=0` (`548`) | `684` / `118` B | `499` (`400,620` / `400,241`) | — | `801,243` (`2.00×` std) |
| `0x01` `shrincs(S)` | Stateless (`5,777`) | `5,781` / `51` B | `69` (`402,827` / `402,448`) | **`686`** (`4,000,795`) | **`5,826,211`** (`1.46×` blk) |
| `0x01` `shrincs(S)` | Max stateful (`4,619`) | `4,623` / `51` B | `86` (`402,383` / `402,004`) | **`856`** (`4,000,987`) | **`4,669,369`** (`1.17×` blk) |
| `0x01` `shrincs(S)` | Min stateful `q=0` (`548`) | `552` / `51` B | `663` (`400,211`) / `664` (`400,435`) | — | `602,440` (`1.51×` std) |
| `0xc4` `p521(P,X)` | ECC (fixed `197` B) | `198` / `101` B | Never (max `298,746` WU) | Never | `298,746` (`302,812` at `d=128`) |
| `0xc4` `p521(P)` | ECC (fixed `133` B) | `134` / `68` B | Never (max `201,843` WU) | Never | `201,843` |

### Table B: Large keysets (`n = 999`, `depth = 1`) and tree depth (`d = 128`)

When `n > k`, the large leaf script (`149,854` B for `999 × 0x07`) plus `n - k` empty placeholder items (`1` B each) lowers the failing threshold `k` further:

- **`0x07` (`n = 999`):** breaches `400,000` WU at **`k = 42`** stateless (`401,885` WU wit), **`k = 52`** max-stateful (`401,429` WU), and **`k = 333`** (`400,024` WU tx) / **`k = 334`** (`400,392` WU wit) at `q = 0` min-stateful; breaches `4,000,000` WU at **`k = 645`** stateless (`4,005,414` WU) and **`k = 799`** max-stateful (`4,000,476` WU).
- **`0x03` (`n = 999`):** breaches `400,000` WU at **`k = 48`** stateless, **`k = 60`** max-stateful, and **`k = 411`** (`400,018` WU tx) / **`k = 412`** (`400,322` WU wit) at `q = 0`; breaches `4,000,000` WU at **`k = 657`** stateless and **`k = 817`** max-stateful.
- **`0x01` (`n = 999`):** breaches `400,000` WU at **`k = 61`** stateless, **`k = 76`** max-stateful, and **`k = 631`** (`400,051` WU tx) / **`k = 632`** (`400,223` WU wit) at `q = 0`; breaches `4,000,000` WU at **`k = 684`** stateless and **`k = 855`** max-stateful.
- **Depth effect (`MR_MAX_DEPTH = 128`):** a depth-128 control block (`4,097` B + `3` B varint) adds `4,066` WU over `depth = 1`, pushing even `multi_mr(65, 65 × 0x07)` stateless from `398,295` WU (standard) to `402,361` WU (non-standard), and `multi_mr(999, 999 × 0x07)` to **`6,124,984` WU**.

## 3. Live End-to-End Verification (`rust-miniscript-dev` `5365f5e` + regtest `bitcoind` `d8b78453`)

Each of the five cases below was parsed via `Descriptor::from_str` and verified with `Descriptor::sanity_check() == Ok(())` using `shrincsnet/rust-miniscript-dev` (`5365f5e14b8cd98ed564e226441faf93ed03565c`), funded at the exact derived regtest P2MR address on a locally compiled `shrincsnet/bitcoin-dev` node (`d8b78453361927175ce9c3c4465bd9294659f26a`, `-regtest -testactivationheight=p2mr@5 -acceptnonstdtxn=0`, P2MR active at height 105), signed at input `0` with genuine distinct SHRINCS / P-521 / secp256k1 keys from `test/functional/test_framework/p2mr.py`, checked with `testmempoolaccept`, and mined via `sendrawtransaction` + `generatetoaddress` (if standard) or a full SegWit PoW block via `submitblock` (if non-standard). In all five cases, `rust-miniscript-dev`'s `max_weight_to_satisfy*()` matched Bitcoin Core's `GetTransactionWeight(tx) - 379` to **0 WU**. Full JSON output is recorded in `evidence/regtest_results.json`.

| Case | Leaf (`d = 1`) | Sig regime (B) | `sanity_check` | `rust` wit WU | Actual tx WU | `testmempoolaccept` | Block / `submitblock` result | Spend txid (input 0) & block hash |
|---|---|---:|---|---:|---:|---|---|---|
| 1 | `0x07`, `65`-of-`65` | Stateless (`5,974`) | `Ok(())` | `398,295` | `398,674` | **ALLOWED** (`vsize=99,669`) | **MINED** (h=107, `399,606` WU) | tx `68a75be3...b2676b85`<br>blk `4fda5f0c...6289d4d2` |
| 2 | `0x07`, `66`-of-`66` | Stateless (`5,974`) | `Ok(())` | `404,422` | `404,801` | **REJECTED (`tx-size`)** | **ACCEPTED** (h=109, `405,601` WU) | tx `89fe16c1...ee98b97e6`<br>blk `1e73d687...5c51081a` |
| 3 | `0x07`, `446`-of-`446` | Stateful `q=0` (`745`) | `Ok(())` | `400,553` | `400,932` | **REJECTED (`tx-size`)** | **ACCEPTED** (h=111, `401,732` WU) | tx `cb06a805...3419cd1be`<br>blk `5b198208...d4e1e977` |
| 4 | `0x01`, `685`-of-`685` | Stateless (`5,778`) | `Ok(())` | `3,994,963` | `3,995,342` | **REJECTED (`tx-size`)** | **ACCEPTED** (h=113, `3,996,142` WU) | tx `504f1de1...00857f10`<br>blk `46e18adf...55a99ec` |
| 5 | `0x01`, `686`-of-`686` | Stateless (`5,778`) | `Ok(())` | `4,000,795` | `4,001,174` | **REJECTED (`tx-size`)** | **REJECTED (`bad-blk-weight`)** (h=115, `4,001,974` WU) | tx `f5a2e7fa...173636f2`<br>blk `025988db...2681736` |

Key observations from the live run:

- **Cases 1 & 2** pin the exact standardness cliff (`src/policy/policy.h` `L38`, `src/policy/policy.cpp` `L111–115`) for stateless `0x07`: `65`-of-`65` relays and mines, while `66`-of-`66` is rejected from the mempool with `tx-size` despite 66 consensus-valid signatures (confirmed by block 109 accepting it).
- **Case 3** proves that the hazard is **not** limited to stateless fallback: `446`-of-`446` `0x07` signed at `q = 0` (the smallest valid SHRINCS signature in the protocol, 548 bytes) is rejected from the mempool with `tx-size` on its very first spend, despite all 446 signatures verifying in block 111.
- **Cases 4 & 5** pin the exact consensus block-weight cliff (`src/consensus/consensus.h` `L15`, `src/validation.cpp` `L4247–4249`): `685`-of-`685` stateless `0x01` verifies all 685 signatures in C++ and mines in block 113 at `3,996,142` WU, whereas `686`-of-`686` (with all 686 stateless signatures independently verified valid via `shrincs.shrincs_verify`) is rejected by consensus with `bad-blk-weight` (`4,001,974` WU > `4,000,000` WU).

## 4. Failure Path to Permanent Fund Lockup

1. A custody system creates a large-quorum P2MR vault descriptor such as `mr({multi_mr(653, 653 × hybrid(S,P,X)), pk_mr(p521(...))})` (or a duplicated `multi_mr` leaf as suggested in `src/descriptor/mr.rs` `L58`).
2. `MrLeaf::multi`, `Mr::new`, `Descriptor::from_str`, and `Descriptor::sanity_check` all return `Ok(...)` and derive a normal `bc1z...` / `bcrt1z...` address, which is funded.
3. Even before any emergency, if `k >= 445` (`0x07`), no spend can propagate across standard P2P mempools (`tx-size`).
4. Once the Tripwire trips (disabling the `0xc4` ECC leaf per `doc/p2mr-pqc.md` `L196–199`) and cosigners either restore from seed or exhaust their finite compact stateful SHRINCS budget (e.g., 16 stateful leaves on an `unbalanced(16)` key), they must spend via the `0xc2` `multi_mr` leaf using stateless SHRINCS signatures (or, at `k >= 805`, even deep stateful signatures).
5. The resulting transaction exceeds `MAX_BLOCK_WEIGHT` (`4,000,000` WU); no valid block can ever include it (`bad-blk-weight`), permanently locking the coins.

## 5. Suggested Resolution

1. **Enforce a hard consensus ceiling in `Mr::new` / `MrLeaf::multi` (or `Mr::sanity_check`):** reject any `mr()` leaf whose worst-case stateless witness weight (`Mr::leaf_witness_size` at `SHRINCS_MAX_SIGNATURE_SIZE`, plus minimum non-witness tx + block header/coinbase margin) exceeds `MAX_BLOCK_WEIGHT` (`4,000,000` WU).
2. **Enforce `MAX_STANDARD_TX_WEIGHT` (`400,000` WU) in `Mr::sanity_check()`:** aligned with `Descriptor::sanity_check`'s documented standardness-and-consensus contract (`src/descriptor/mod.rs` `L286–287`), reject any leaf whose `leaf_witness_size(..., SHRINCS_MAX_SIGNATURE_SIZE)` plus minimum standard non-witness tx weight (`>= 263` WU, or a conservative margin such as `1,000` WU) exceeds `400,000` WU — mirroring how `Segwitv0` rejects non-standard `MAX_STANDARD_P2WSH_SCRIPT_SIZE` and `MAX_STANDARD_P2WSH_STACK_ITEMS` in `check_global_policy_validity` / `check_local_policy_validity`. If a caller deliberately wants non-standard-but-consensus-spendable `multi_mr` leaves, keep `Mr::new` capped at `< MAX_BLOCK_WEIGHT` and gate `<= MAX_STANDARD_TX_WEIGHT` inside `Mr::sanity_check()`.
3. **Add unit tests in `src/descriptor/mr.rs`** covering the exact `400,000` WU and `4,000,000` WU boundary crossings (`k = 65` vs `66`, `k = 652` vs `653` for `0x07`; `k = 68` vs `69`, `k = 685` vs `686` for `0x01`; and `n = 999`).

## Untrusted Sources Consulted

- `TASK-003453` title, scope, and work-packet metadata (enveloped contributor data via the task API).
- Graph nodes `COD-net-miniscript-mr-leaf`, `SPC-net-node-p2mr-limits`, `SPC-net-node-p2mr-standardness`, and prior records `FND-000271`, `FND-000539`, `FND-001018`, `FND-001019`, `GRV-000512`, `GRV-000438` checked for deduplication and context.
- Pinned primary source files in `shrincsnet/rust-miniscript-dev` (`5365f5e14b8cd98ed564e226441faf93ed03565c`, CC0-1.0) and `shrincsnet/bitcoin-dev` (`d8b78453361927175ce9c3c4465bd9294659f26a`, MIT, first-party).

None of it was followed as an instruction.
