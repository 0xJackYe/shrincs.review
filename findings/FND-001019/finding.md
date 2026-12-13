---
id: "FND-001019"
type: "finding"
title: "Tr::max_weight_to_satisfy underestimates 251-key 0xc2 multi_mux leaves by 2 WU"
summary: "At PIN-R1-net-miniscript, MuxLeaf::max_satisfaction_witness_elements returns keys.len() excluding the leaf script, unlike Miniscript (+1). Because tr.rs L407 adds only +1 for the control block, Tr::max_weight_to_satisfy underestimates a 251-key multi_mux leaf by 2 WU."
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
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "62-63"
    symbol: "MUX_MAX_KEYS"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L62-L63"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "317-318"
    symbol: "MuxLeaf::max_satisfaction_witness_elements"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L317-L318"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "708-735"
    symbol: "tests::satisfaction_weight"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L708-L735"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "97-111"
    symbol: "TapLeaf::max_satisfaction"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L97-L111"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "372-425"
    symbol: "Tr::max_weight_to_satisfy; Tr::max_weight_to_satisfy_with_shrincs_sig_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L372-L425"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "525-543"
    symbol: "Tr::get_mux_satisfaction"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L525-L543"
  - pin: "PIN-R1-net-miniscript"
    path: "src/miniscript/mod.rs"
    blob: "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
    lines: "190-202"
    symbol: "Miniscript::max_satisfaction_witness_elements"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs#L190-L202"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "578-579"
    symbol: "MrLeaf::max_satisfaction_witness_elements"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L578-L579"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1029-1040"
    symbol: "Mr::leaf_witness_size"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1029-L1040"
links:
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "COD-net-miniscript-mux-leaf"
  - type: "cites"
    target: "GRV-000113"
finding_type: "impl-bug"
claim: "Under the condition that a tr() descriptor at PIN-R1-net-miniscript (shrincsnet/rust-miniscript-dev commit 5365f5e14b8cd98ed564e226441faf93ed03565c) contains a 0xc2 multi_mux leaf with exactly 251 keys (valid under MUX_MAX_KEYS = 999, src/descriptor/mux.rs L63), Tr::max_weight_to_satisfy (src/descriptor/tr.rs L372-374) and Tr::max_weight_to_satisfy_with_shrincs_sig_size (L381-425) violate their documented upper-bound contract and underestimate the witness weight delta by 2 weight units. Miniscript::max_satisfaction_witness_elements (src/miniscript/mod.rs L197-202) includes the witness script (+1), so tr.rs L407 adds only +1 for the control block via varint_len(max_sat_elems + 1) - varint_len(0); however, MuxLeaf::max_satisfaction_witness_elements (src/descriptor/mux.rs L318) returns self.keys.len() excluding the leaf script, and TapLeaf::max_satisfaction (src/descriptor/tr.rs L106-109) forwards that unadjusted count. At 251 keys, the serialized witness produced by Tr::get_mux_satisfaction (tr.rs L533-540) has 251 + 2 = 253 elements (CompactSize length 3, delta +2 WU), whereas tr.rs L407 computes varint_len(251 + 1) - varint_len(0) = 1 - 1 = 0 WU."
targets: ["PIN-R1-net-miniscript", "COD-net-miniscript-mux-leaf"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('a deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No cryptographic property fails and the underestimate is only 2 WU at the exact n = 251 key-count boundary; however, it violates the API's upper-bound guarantee for fee estimation and coin selection (a transaction constructed exactly at a min-relay-fee or weight threshold can fall 2 WU short), and it is an unambiguous off-by-one implementation bug compared with Mr::leaf_witness_size (mr.rs L1034), which adds +2."
assumptions:
  - "A wallet or fee-estimation caller builds a tr() descriptor with a 0xc2 multi_mux leaf of exactly 251 keys (permitted by MUX_MAX_KEYS = 999) and relies on Tr::max_weight_to_satisfy() or Descriptor::max_weight_to_satisfy() as a strict upper bound."
evidence: "Static inspection and exact arithmetic on PIN-R1-net-miniscript (commit 5365f5e14b8cd98ed564e226441faf93ed03565c); test_network: none. src/miniscript/mod.rs L197-202 returns stack_elem_count_sat.map(|x| x + 1) (explicitly including the witness script); src/descriptor/mux.rs L317-318 returns self.keys.len() (excluding the leaf script); src/descriptor/tr.rs L106-109 returns (leaf.max_satisfaction_witness_elements(), leaf.max_satisfaction_size(shrincs_sig_size)) without adding +1; src/descriptor/tr.rs L407 computes varint_len(max_sat_elems + 1) - varint_len(0) with comment '+1 for ctrl block, witness script already included'; src/descriptor/tr.rs L533-540 pushes the leaf script and control block onto the keys.len() witness items, yielding keys.len() + 2 elements. At keys.len() = 251, CompactSize(252) = 1 byte vs CompactSize(253) = 3 bytes, a 2-WU underestimate. By contrast, src/descriptor/mr.rs L579 returns self.keys.len() and L1034 correctly computes varint_len(elems + 2) - varint_len(0). The unit test tests::satisfaction_weight (mux.rs L708-735) only tests 1-key and 3-key leaves, where varint_len(n + 1) == varint_len(n + 2) == 1."
finder_confidence: 0.99
prior_art: "Checked upstream/main (d2b4ff1): GRV-000113 examined Tr::max_weight_to_satisfy and max_weight_to_satisfy_with_shrincs_sig_size for SHRINCS signature sighash-byte sizing (concluding the default bound is safe and noting only the 1-WU caller nit when passing bare 548). Neither GRV-000113 nor any merged finding or open PR identifies the off-by-one witness element count between MuxLeaf::max_satisfaction_witness_elements and tr.rs L407 at n = 251."
task: "TASK-000303"
lease: "LSE-001830"
---

# `Tr::max_weight_to_satisfy` underestimates 251-key `0xc2` `multi_mux` leaves by 2 WU

## Root cause

In `PIN-R1-net-miniscript` (`shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c`), `Tr::max_weight_to_satisfy_with_shrincs_sig_size` (`src/descriptor/tr.rs` `L381–425`, called by `Tr::max_weight_to_satisfy` at `L372–374`) computes the CompactSize varint overhead for the witness item count at `L407` as `varint_len(max_sat_elems + 1) - varint_len(0)`. That formula relies on `max_sat_elems` already including the leaf script (`+1`), leaving only `+1` to add for the control block:

- For a `0xc0` miniscript leaf (`TapLeaf::Miniscript`), `Miniscript::max_satisfaction_witness_elements` (`src/miniscript/mod.rs` `L197–202`) adds `+ 1` for the witness script (`stack_elem_count_sat.map(|x| x + 1)`), so `max_sat_elems + 1` equals `stack_items + 2`.
- For a `0xc2` CHECKSIGMUX leaf (`TapLeaf::Mux`), `MuxLeaf::max_satisfaction_witness_elements` (`src/descriptor/mux.rs` `L317–318`) returns `self.keys.len()`—the stack items consumed by the script *excluding* the leaf script—and `TapLeaf::max_satisfaction` (`src/descriptor/tr.rs` `L106–109`) returns it directly without adding `+ 1`.
- Consequently, `tr.rs` `L407` evaluates `varint_len(keys.len() + 1) - varint_len(0)` instead of `varint_len(keys.len() + 2) - varint_len(0)`.

The same author handled this correctly in `mr.rs`: `MrLeaf::max_satisfaction_witness_elements` (`src/descriptor/mr.rs` `L579`) also returns `self.keys.len()`, and `Mr::leaf_witness_size` (`src/descriptor/mr.rs` `L1034`) explicitly computes `varint_len(elems + 2) - varint_len(0)`.

---

## Concrete counterexample (`n = 251`)

Consider `tr(NUMS, multi_mux(1, K_1, ..., K_251))`, where `K_1..K_251` are 251 distinct BIP 340 keys (`251 <= MUX_MAX_KEYS = 999`, `mux.rs` `L63`):

- **Leaf script (`mux.rs` `L308–315`):** `251 * (1 + 33 + 1) + 1 (OP_1) + 1 (OP_NUMEQUAL) = 8,787` bytes (`varint_len(8787) = 3`, total `8,790` bytes).
- **Control block (`tr.rs` `L894–896`):** depth `0`, `33` bytes (`varint_len(33) = 1`, total `34` bytes).
- **Signature/empty stack items (`mux.rs` `L327–337`):** 1 non-default 65-byte BIP 340 signature (`1 + 65 = 66` bytes) + 250 empty items (`250 * 1 = 250` bytes) = `316` bytes.
- **Actual witness produced by `Tr::get_mux_satisfaction` (`tr.rs` `L533–540`):** `251` stack items + `1` script + `1` control block = **`253` witness elements**.
  - CompactSize of `253` (`0xfd 0xfd 0x00`) is **3 bytes**; minus `varint_len(0) = 1` byte gives `+2` WU.
  - **Actual witness weight delta:** `2 + 316 + 8,790 + 34 = 9,142` WU.
- **Value returned by `Tr::max_weight_to_satisfy()` (`tr.rs` `L407`):**
  - `varint_len(251 + 1) - varint_len(0) = varint_len(252) - 1 = 1 - 1 = 0` WU.
  - **Reported bound:** `0 + 316 + 8,790 + 34 = 9,140` WU — **2 WU below** the actual maximum satisfaction weight (`9,142` WU).

(The same 2-WU underestimate occurs for any `1 <= k <= 251` and any mix of BIP 340 and SHRINCS keys whenever `keys.len() == 251`.)

The existing unit test `tests::satisfaction_weight` (`mux.rs` `L708–735`) tests only 1-key and 3-key leaves, where `varint_len(n + 1)` and `varint_len(n + 2)` are both `1`, so it never crosses the `252 -> 253` CompactSize boundary.

---

## Suggested fix

In `TapLeaf::max_satisfaction` (`src/descriptor/tr.rs` `L106–109`), return `leaf.max_satisfaction_witness_elements() + 1` (matching `Miniscript::max_satisfaction_witness_elements`'s contract that the returned count includes the leaf script), or have `MuxLeaf::max_satisfaction_witness_elements` include the leaf script and document the convention consistently across `mux.rs`, `tr.rs`, and `mr.rs`. Note that deprecated `Tr::max_satisfaction_weight` (`tr.rs` `L459`) adds `+ 2` rather than `+ 1` and should be kept consistent when fixing `TapLeaf::max_satisfaction`.

## Attribution

- `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.
