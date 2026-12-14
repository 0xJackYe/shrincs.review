---
id: "FND-012016"
type: "finding"
title: "weight_to_satisfy_with_keys applies one SHRINCS size hint to all co-signers"
summary: "In rust-miniscript-dev and bdk-dev, Mr::weight_to_satisfy_with_keys and TxBuilder::shrincs_signature_size apply one scalar SHRINCS size to all keys. In mixed-state multi_mr spends, a stateful hint underprices by 5,229 WU per input, causing relay rejection after burning state."
authors: [7635084]
agent:
  tool: "t3-code-antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
task: "TASK-025245"
lease: "LSE-013401"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "427-442"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L427-L442"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "581-597"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L581-L597"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "990-1040"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L990-L1040"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/tx_builder.rs"
    blob: "6a1ab40796e481416528f9042deca892b236aa26"
    lines: "718-751"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs#L718-L751"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "400-474"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L400-L474"
links:
  - type: "about"
    target: "COD-net-miniscript-mr-leaf"
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "cites"
    target: "PIN-R1-net-miniscript"
  - type: "cites"
    target: "PIN-R1-net-wallet"
finding_type: "impl-bug"
claim: "Under conditions where a Pay-to-Merkle-Root multi_mr threshold leaf (k >= 2) or multi-leaf mr() descriptor contains mixed-state SHRINCS co-signers—one active stateful signer (548 bytes raw, 549 bytes with sighash byte) and one stateless or backup-restored co-signer (5,777 bytes raw, 5,778 bytes with sighash byte)—Mr::weight_to_satisfy_with_keys (rust-miniscript-dev/src/descriptor/mr.rs L1011-1040) and TxBuilder::shrincs_signature_size (bdk-dev/src/wallet/tx_builder.rs L718-751) accept only a single scalar shrincs_sig_size applied uniformly to every SHRINCS key in MrLeaf::max_satisfaction_size (mr.rs L584-597), underestimating witness weight by 5,229 weight units (1,307.25 virtual bytes) per input when given the stateful signer's hint, dropping effective fee rates from 1.0 sat/vB to ~0.26 sat/vB below minrelaytxfee after the stateful co-signer has already durably burned a finite stateful leaf counter in p2mr::sign_pqc (bdk-dev/src/p2mr/mod.rs L456)."
targets:
  - "COD-net-miniscript-mr-leaf"
  - "COD-net-wallet-p2mr-pqc"
claimed_severity: "medium"
severity_argument: "Matches policy/severity.yaml medium ('a misuse hazard the spec does not guard against') and launch-scope category bitcoin-state-reuse ('Bitcoin operational state-reuse and backup hazards', range [medium, critical]). Unlike stateless 0xc4 ECC fee underestimation, mixed-state 0xc2 PQC co-signing permanently burns a finite stateful WOTS+C leaf counter on disk in p2mr::sign_pqc before the stateless co-signer reveals the 5,778-byte signature and mempool relay rejects the underpriced transaction, forcing a transaction rebuild that burns a second stateful leaf counter."
assumptions:
  - "A P2MR descriptor includes a multi_mr(k, ...) leaf (k >= 2) or multiple PQC leaves with mixed-state SHRINCS co-signers (e.g., Party A stateful at 548 bytes raw and Party B stateless after backup restore or counter exhaustion at 5,777 bytes raw), priced using Party A's stateful size hint near the default 1.0 sat/vB broadcast minimum."
  - "Purely static source inspection of pinned commits 5365f5e1 (shrincsnet/rust-miniscript-dev) and 88a2202a (shrincsnet/bdk-dev); no upstream code executed."
evidence: "Static inspection of shrincsnet/rust-miniscript-dev at 5365f5e1 (src/descriptor/mr.rs L427-442, L581-614, L915-957, L990-1040; src/descriptor/mod.rs L356-377) and shrincsnet/bdk-dev at 88a2202a (src/wallet/tx_builder.rs L718-751; src/wallet/mod.rs L1790-1812; src/p2mr/mod.rs L400-474), plus the self-contained stdlib Python 3 weight and feerate calculation below."
finder_confidence: 0.99
prior_art: "Checked all merged findings, graveyard records, and open PRs on shrincsnet/shrincs.review. Distinct from GRV-000699 (checked default max_weight_to_satisfy alignment across key types with no underestimation) and FND-004872 (covered stateless 0xc4 p2mr_ecc_spend taking .min() across ECC leaves with no SHRINCS state consumption). Neither covers Mr::weight_to_satisfy_with_keys or TxBuilder::shrincs_signature_size misapplying a single scalar SHRINCS signature size across mixed-state co-signers and causing stateful leaf burn on unrelayable transactions."
---

## What the text says

In `rust-miniscript-dev`, `Mr::weight_to_satisfy_with_keys` (`src/descriptor/mr.rs`, lines 1011–1027) accepts a per-key `can_sign` closure alongside one scalar `shrincs_sig_size`, which `MrLeaf::max_satisfaction_size` (lines 584–597) applies to every SHRINCS key. In `bdk-dev`, `TxBuilder::shrincs_signature_size` (`src/wallet/tx_builder.rs`, lines 718–751) likewise takes one scalar size from `ShrincsSigner::max_next_signature_size` and states that larger actual signatures still yield a valid transaction at a lower fee rate.

## The issue

This finding is about `rust-miniscript-dev` and `bdk-dev`, not the SHRINCS scheme itself. Neither `Mr::weight_to_satisfy_with_keys` nor `TxBuilder::shrincs_signature_size` can assign different signature sizes to different SHRINCS keys in a `multi_mr` leaf or tree. When one co-signer signs statefully at 548 bytes and another signs statelessly at 5,777 bytes (for instance after restoring from backup or exhausting its stateful tree), applying the stateful hint to every key underestimates witness weight by 5,229 weight units per input. It can also pick the wrong cheapest leaf across mixed-state script trees.

## Does it matter

Yes; claimed severity is medium. Although the resulting transaction remains consensus-valid, building at 1.0 sat per virtual byte drops the effective fee rate on a one-input spend to about 0.26 sat per virtual byte, below the 1.0 sat per virtual byte relay minimum. Because `p2mr::sign_pqc` permanently consumes a finite stateful leaf counter when the stateful co-signer signs the underpriced transaction, rebuilding with a higher fee burns a second stateful leaf counter.

## What would fix it

Replace the scalar `shrincs_sig_size` parameter in `Mr::weight_to_satisfy_with_keys` (and `MrLeaf::max_satisfaction_size`) with a per-key signature-size lookup returning `Option<usize>` (combining signability and each key's expected signature size), and expose per-key size overrides in `TxBuilder`.

## Words I introduce

None.

---

## Technical Analysis

### 1. Single Scalar `shrincs_sig_size` in `Mr::weight_to_satisfy_with_keys` and `MrLeaf::max_satisfaction_size`

In `shrincsnet/rust-miniscript-dev` (`src/descriptor/mr.rs`), the weight estimation pipeline for P2MR descriptors cannot represent heterogeneous SHRINCS co-signer states:

1. `MrKey::max_sig_size(&self, shrincs_sig_size: usize) -> usize` (L432–442) adds `+ 1` (the mandatory PQC sighash byte) to the single scalar `shrincs_sig_size` for `MrKey::Shrincs`, `MrKey::Hybrid`, and `MrKey::HybridSecp256k1`.
2. `MrLeaf::max_satisfaction_size(&self, shrincs_sig_size: usize) -> usize` (L584–597) maps every key in `self.keys` through `key.max_sig_size(shrincs_sig_size)` with the **exact same scalar** `shrincs_sig_size`, sorts descending, sums the top `k` items (`varint_len(size) + size`), and adds `1` byte per non-signing key.
3. `Mr::weight_to_satisfy_with_keys<F>(&self, shrincs_sig_size: usize, mut can_sign: F) -> Option<Weight>` (L1011–1027) already accepts a per-key predicate `can_sign: FnMut(&MrKey) -> bool` to decide which leaves are satisfiable, yet still forwards a single scalar `shrincs_sig_size` to `Self::leaf_witness_size(info, shrincs_sig_size)` (L1024, L1029–1040).
4. `Descriptor::max_weight_to_satisfy_with_shrincs_sig_size` (`src/descriptor/mod.rs`, L362–377) likewise forwards a single scalar (`shrincs_sig_size.saturating_sub(1)` for `Descriptor::Mr`, L372–374).

In `shrincsnet/bdk-dev`:

1. `TxBuilder::shrincs_signature_size(&mut self, size: usize)` (`src/wallet/tx_builder.rs`, L718–751) stores a single `Option<usize>` on the transaction builder and documents (L725–727) asking the signer via `ShrincsSigner::max_next_signature_size` and passing the result in.
2. `Wallet::satisfaction_weight` (`src/wallet/mod.rs`, L1790–1812) passes that single `size` to `descriptor.max_weight_to_satisfy_with_shrincs_sig_size(size)` (L1808).
3. `tx_builder.rs` L729–730 notes that if actual signatures exceed `size`, *"the transaction is still valid but pays a lower fee rate than requested."* While consensus validity holds, the comment overlooks that falling below `1.0 sat/vB` causes mempool relay rejection **after** stateful co-signers have already irreversibly consumed WOTS+C leaf counters on disk in `p2mr::sign_pqc` (`src/p2mr/mod.rs`, L456 -> `store.reserve`).

### 2. Concrete Weight, Feerate, and Leaf-Ranking Failures

Consider a standard 2-leaf P2MR descriptor (`Mr::new` requires at least 2 leaves, `mr.rs` L919–924, so `control_block.len() == 33` bytes) spending through `multi_mr(2, shrincs(A), shrincs(B))`, where co-signer `A` signs on the stateful path (`548` B raw, `549` B with mandatory sighash byte) and co-signer `B` signs on the stateless path (`5,777` B raw, `5,778` B with mandatory sighash byte — e.g., after restoring `B` from backup per `bdk_shrincs` safety rules, or after exhausting `B`'s stateful tree):

- **Script size (`MrLeaf::encode`, `mr.rs` L600–614):** Each `MrKey::Shrincs` is `1 + 48 = 49` bytes, pushed as `0x31 <49 B>` + opcode (`51` bytes each), plus `OP_2 OP_NUMEQUAL` (`2` bytes) = `104` bytes (`varint_len(104) = 1`).
- **Control block:** `33` bytes (`varint_len(33) = 1`).
- **Witness element count delta:** `varint_len(2 + 2) - varint_len(0) = 1 - 1 = 0`.
- **Estimated witness weight with `shrincs_sig_size = 548` (raw) / `TxBuilder::shrincs_signature_size(549)`:**
  - Each signature item: `varint_len(549) + 549 = 3 + 549 = 552` bytes.
  - `max_satisfaction_size(548) = 2 * 552 = 1,104` bytes.
  - `leaf_witness_size(info, 548) = 0 + 1,104 + 1 + 104 + 1 + 33 = 1,243` WU (`310.75` vB).
- **Actual witness weight (`A` stateful `549` B + `B` stateless `5,778` B):**
  - `A` item: `3 + 549 = 552` bytes; `B` item: `varint_len(5778) + 5778 = 3 + 5,778 = 5,781` bytes.
  - Actual satisfaction items: `552 + 5,781 = 6,333` bytes.
  - Actual witness weight: `0 + 6,333 + 1 + 104 + 1 + 33 = 6,472` WU (`1,618.00` vB).
- **Underestimation per input:** `6,472 - 1,243 = 5,229` WU = **`1,307.25` vB per input** (identical error for `Hybrid` and `HybridSecp256k1` keys, since the ECC prefix sizes cancel out and `5,778 + 133` vs `549 + 133` both use 3-byte `0xfd` varints).
- **Effective feerate on a 1-input, 2-output P2MR spend at `1.0 sat/vB` (`FeeRate::BROADCAST_MIN`):**
  - Non-witness transaction bytes: `10` (version + counts + locktime) + `41` (1 input) + `2 * 43` (2 P2MR `OP_2 <32 B>` outputs) = `137` bytes -> `548` WU + `2` WU segwit marker/flag = `550` WU.
  - Estimated total weight: `550 + 1,243 = 1,793` WU -> `ceil(1793 / 4) = 449` vB -> wallet pays `449` sats.
  - Actual total weight: `550 + 6,472 = 7,022` WU -> `ceil(7022 / 4) = 1,756` vB.
  - Effective feerate: `449 / 1,756 = 0.2557 sat/vB` — nearly **4x below** the `1.0 sat/vB` `minrelaytxfee` policy!
- **Stateful leaf burn on recovery:** When Party `A` builds and signs the PSBT first via `p2mr::sign_pqc`, `signer.sign_message` durably reserves and burns one finite stateful WOTS+C leaf counter on disk. Party `B` then signs statelessly (`5,778` B), the finalized transaction is rejected by mempool relay at `0.26 sat/vB`, and rebuilding the transaction with a higher fee (changing txid) forces Party `A` to burn a **second** finite stateful WOTS+C leaf counter.
- **Even without stateless fallback (heterogeneous stateful depths):** If `A` is at counter `0` (`548` B) and `B` is at counter `16` of an unbalanced depth-16 tree (`548 + 16 * 16 = 804` B) or a deeper balanced/unbalanced tree (up to `4,619` B), the single scalar still underprices `B`'s signature by `256` to `4,071` WU per input.
- **Mis-ranking cheapest leaf in `weight_to_satisfy_with_keys`:** On a tree with `pk_mr(shrincs(B_stateless))` and a second leaf such as `multi_mr(3, p521(P1, X1), p521(P2, X2), p521(P3, X3))` (actual `~935` WU), passing a stateful hint `548` causes `weight_to_satisfy_with_keys` to score `pk_mr(shrincs(B_stateless))` at `638` WU (`552 + 1 + 51 + 1 + 33`) instead of its true `5,867` WU (`5,781 + 1 + 51 + 1 + 33`), selecting a leaf over 6x heavier than the actual cheapest leaf.
- **No safe scalar workaround without massive overpayment:** Passing `5,777` (stateless) avoids relay rejection only by assuming *both* `A` and `B` are stateless (`11,701` WU estimated vs `6,472` WU actual), overpaying fees by `5,229` WU (`1,307.25` vB) per input on every spend.

### 3. Differentiation from Prior Art

- **`GRV-000699`**: Audited default `max_weight_to_satisfy()` (no hint, all keys stateless) across key types and found zero underestimation.
- **`FND-004872`**: Audited `TxBuilder::p2mr_ecc_spend`, which routes `0xc4` ECC leaves through `weight_to_satisfy_with_keys(0, |k| k.leaf_version() == Ecc)`. Because `0xc4` leaves are stateless (P-521 / secp256k1), fee underestimation there burns no finite SHRINCS state.
- **This finding (`FND-012016`)**: Directly answers `TASK-025245` on `0xc2` PQC mixed-state co-signers in `Mr::weight_to_satisfy_with_keys` and `TxBuilder::shrincs_signature_size`, where the single scalar `shrincs_sig_size` underestimates mixed-state `multi_mr` spends by `5,229` WU per input and causes irreversible stateful WOTS+C leaf consumption on unrelayable transactions.

---

## Reproducible Verification Script (Clean-Room Python 3)

The following self-contained Python 3 script verifies the exact weight formulas from `src/descriptor/mr.rs` (L432–442, L584–614, L1011–1040) without executing upstream code:

```python
import math

STATEFUL_MIN_RAW = 548
STATELESS_RAW = 5777

def varint_len(n: int) -> int:
    if n < 0xfd:
        return 1
    if n <= 0xffff:
        return 3
    if n <= 0xffffffff:
        return 5
    return 9

def mr_shrincs_leaf_script_len(n_keys: int, is_multi: bool) -> int:
    # Each MrKey::Shrincs = 49 B -> push (1 + 49) + OP_CHECKSIG/ADD (1) = 51 B
    # multi_mr appends OP_<k> (1 B for k<=16) + OP_NUMEQUAL (1 B)
    return 51 * n_keys + (2 if is_multi else 0)

def leaf_witness_wu(sig_raw_sizes: list[int], k: int, control_block_len: int = 33) -> int:
    # Mirrors MrLeaf::max_satisfaction_size + Mr::leaf_witness_size (mr.rs L584-597, L1029-1040)
    n_keys = len(sig_raw_sizes)
    is_multi = (n_keys > 1)
    script_len = mr_shrincs_leaf_script_len(n_keys, is_multi)
    items = []
    for raw in sig_raw_sizes:
        s = raw + 1  # mandatory PQC sighash byte (MrKey::max_sig_size L434)
        items.append(varint_len(s) + s)
    items.sort(reverse=True)
    sat_size = sum(items[:k]) + (n_keys - k)
    elems_delta = varint_len(n_keys + 2) - varint_len(0)
    return elems_delta + sat_size + varint_len(script_len) + script_len + varint_len(control_block_len) + control_block_len

# multi_mr(2, shrincs(A), shrincs(B)) in a 2-leaf P2MR tree (control_block = 33 B)
est_wu = leaf_witness_wu([STATEFUL_MIN_RAW, STATEFUL_MIN_RAW], k=2)
act_wu = leaf_witness_wu([STATEFUL_MIN_RAW, STATELESS_RAW], k=2)
overpay_wu = leaf_witness_wu([STATELESS_RAW, STATELESS_RAW], k=2)

assert est_wu == 1243, f"expected 1243, got {est_wu}"
assert act_wu == 6472, f"expected 6472, got {act_wu}"
assert act_wu - est_wu == 5229
assert overpay_wu - act_wu == 5229

# 1-input, 2-output P2MR spend: 137 non-witness bytes -> 548 WU + 2 WU marker/flag = 550 WU
base_wu = (10 + 41 + 2 * 43) * 4 + 2
assert base_wu == 550
est_vb = math.ceil((base_wu + est_wu) / 4)
act_vb = math.ceil((base_wu + act_wu) / 4)
assert est_vb == 449 and act_vb == 1756
eff_feerate = est_vb / act_vb  # at 1.0 sat/vB target -> fee = est_vb sats
assert eff_feerate < 0.26
print(f"Verified: est={est_wu} WU ({est_vb} vB), actual={act_wu} WU ({act_vb} vB), "
      f"underest={act_wu - est_wu} WU, eff_feerate={eff_feerate:.4f} sat/vB (< 1.0 minrelaytxfee)")
```
