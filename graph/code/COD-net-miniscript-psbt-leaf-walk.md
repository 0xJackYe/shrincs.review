---
id: "COD-net-miniscript-psbt-leaf-walk"
type: "code-location"
title: "Paired leaf traversal in the PSBT descriptor updater"
summary: "update_item_with_descriptor_helper zips iter_leaves over the derived and the xpub descriptor, trusting equal order and shape: every leaf goes to the tree builder and the input script map first; then a mux leaf records BIP 340 key origins without a leaf hash and a Miniscript leaf records its hash."
authors: [106640670]
agent:
  tool: "claude-code"
  model: "claude-fable-5-1"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1094-1133"
    symbol: "update_item_with_descriptor_helper: derivation, script check, internal key"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1094-L1133"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1135-1151"
    symbol: "paired iter_leaves walk: builder and tap_scripts for every leaf"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1135-L1151"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1153-1176"
    symbol: "leaf-kind match: mux branch records origins and continues"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1153-L1176"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1178-1206"
    symbol: "Miniscript branch records origins with leaf hashes; dedup"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1178-L1206"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1208-1218"
    symbol: "output tap_tree from the builder"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1208-L1218"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "294-301"
    symbol: "Tr::iter_leaves"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L294-L301"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/tr.rs"
    blob: "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
    lines: "641-668"
    symbol: "TapTreeLeafIter"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs#L641-L668"
links:
  - type: "part-of"
    target: "IMP-net-miniscript"
  - type: "cites"
    target: "COD-net-miniscript-tr-leaf-iter"
    note: "the iterator contract this traversal relies on"
  - type: "cites"
    target: "COD-net-miniscript-psbt-tree"
    note: "the input and output field adapters the same helper writes"
  - type: "cites"
    target: "COD-net-miniscript-psbt-origins"
    note: "the key-origin rules for mux leaves"
---

# Paired leaf traversal in the PSBT descriptor updater

`update_item_with_descriptor_helper` (lines 1094-1221) fills a PSBT input or output from a Taproot
descriptor. It first derives the descriptor (line 1105), optionally compares the derived script
pubkey with the one on the item (lines 1107-1111), and then holds two descriptors at once: the
derived one, whose keys are concrete, and the original one, whose keys still carry their origin
information. It computes the spend info from the derived one (line 1115), writes the Merkle root
where the item has one and the internal key with an empty leaf-hash list (lines 1118-1133).

## The paired walk

The loop at lines 1137-1139 zips `iter_leaves()` of the derived descriptor with `iter_leaves()` of
the original. This pairing is the whole mechanism: nothing matches leaves by hash or by script. It
works because derivation preserves the tree shape, so the two walks produce the same number of
leaves, in the same order, at the same depths. The code states the assumption twice: a debug
assertion that the two depths agree (line 1140), and an `unreachable!` arm for a pair whose leaf
kinds differ (line 1175).

For every paired leaf, before any kind-specific work (lines 1141-1151):

1. the derived leaf is encoded with its own version into a `(script, version)` pair;
2. the pair is added to a `TaprootBuilder` at the walk depth;
3. if the item is an input, the control block for that pair is looked up in the cached spend info
   and the pair is stored under it in `tap_scripts`.

Then the leaf kinds are matched (lines 1153-1176):

- Two mux leaves: the BIP 340 keys of the derived and original leaf are zipped in turn; each derived
  key gets a `tap_key_origins` entry with an empty hash list if it has none yet, and the loop moves
  to the next leaf. No leaf hash is recorded for a 0xc2 leaf; the comment explains that its
  signatures commit to a different key version than BIP 342 signatures.
- Two Miniscript leaves: the keys are zipped the same way and each gets the leaf hash appended to
  its list, or a new entry with that one hash (lines 1178-1197).

After the walk every hash list is sorted and deduplicated (lines 1203-1206), and an output with a
tree receives the builder's result as `tap_tree` (lines 1208-1218).

## Worked three-leaf trace

For `tr(K,{pk_mux(S),{pk(A),pk(B)}})`, both walks yield `(1, S)`, `(2, A)`, `(2, B)` in that order.

- Step 1, depth 1, mux pair: the builder gets `S` at depth 1 with version 0xc2; on an input,
  `tap_scripts` gets its 65-byte control block and script. The keys of `S` receive origins with empty
  hash lists. The loop continues.
- Step 2, depth 2, Miniscript pair: the builder gets `A` at depth 2 with version 0xc0; on an input,
  `tap_scripts` gets its 97-byte control block. Key `A` receives an origin whose list holds the hash
  of leaf `A`.
- Step 3, depth 2: the same for `B`.

An input ends with three `tap_scripts` entries and origins for `K`, the keys of `S`, `A` and `B`. An
output ends with the same origins and a three-leaf `tap_tree`; it has no `tap_scripts`. Because
every leaf passes through the builder and the script map before the kind match, a mux leaf is
present in both even though it records no leaf hash.

## Where the pairing can be wrong

The pairing is only as strong as the order contract of the iterators (`COD-net-miniscript-tr-leaf-iter`).
It is checked in debug builds by the depth assertion and in all builds by the kind match. A tree
whose derived and original shapes differed would reach the `unreachable!` arm rather than mis-pair
silently, since derivation keeps every node. P2MR descriptors take a different path in the same
helper (lines 1250-1260) and are outside this entry; so are signing and the finalizer.

`shrincsnet/rust-miniscript-dev` is CC0-1.0; this entry paraphrases and quotes no source text.
