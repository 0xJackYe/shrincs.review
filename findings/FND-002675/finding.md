---
id: "FND-002675"
type: "finding"
title: "PsbtExt::sighash_msg returns a legacy ECDSA digest for P2MR inputs and a key_version 0 digest for 0xc2 mux leaves"
summary: "rust-miniscript-dev's PsbtExt::sighash_msg branches only on is_p2tr. A P2MR (witness v2) input falls through to legacy_signature_hash and returns Ok(LegacySighash), ignoring tapleaf_hash; a 0xc2 mux leaf gets the BIP 342 key_version 0 digest. Neither is the message the node or CHECKSIGMUX checks."
authors: [261705278]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "578-605"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L578-L605"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "830-916"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L830-L916"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1157-1162"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1157-L1162"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/mod.rs"
    blob: "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
    lines: "1432-1457"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs#L1432-L1457"
  - pin: "PIN-R1-net-miniscript"
    path: "src/psbt/finalizer.rs"
    blob: "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
    lines: "128-154"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs#L128-L154"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "292-305"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L292-L305"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "840-844"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L840-L844"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "71-75"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L71-L75"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "101-107"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L101-L107"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "143-151"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L143-L151"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2225-2240"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2225-L2240"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "126-146"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L126-L146"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "173-190"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L173-L190"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/sighash.rs"
    blob: "7ae0056f1f21b005f37f6477382342f3b8c001c3"
    lines: "41-82"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L41-L82"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "385-393"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L385-L393"
links:
  - type: "about"
    target: "COD-net-miniscript-psbt-signatures"
  - type: "about"
    target: "COD-net-miniscript-psbt-mux"
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "cites"
    target: "TASK-000419"
  - type: "cites"
    target: "FND-001305"
  - type: "cites"
    target: "GRV-000836"
finding_type: "impl-bug"
claim: "Under the condition that a caller asks rust-miniscript-dev at 5365f5e (PIN-R1-net-miniscript) for the message to sign with PsbtExt::sighash_msg (src/psbt/mod.rs L830-916) for a PSBT input whose spent output is P2MR (OP_2 <32 bytes>), the function returns Ok(PsbtSighashMsg::LegacySighash): the pre-segwit legacy digest of the transaction with the P2MR scriptPubKey as scriptCode, under the input's sighash_type read as an ECDSA type (SIGHASH_ALL when absent), and the tapleaf_hash argument is ignored. With SIGHASH_SINGLE and no output at the input's index it returns the constant digest 0x00..01. Under the condition that the input is P2TR and tapleaf_hash names a CHECKSIGMUX leaf of version 0xc2, it returns the BIP 342 digest with key_version 0x00. Neither is the message that is checked: the node's doc/p2mr-pqc.md (PIN-R1-net-node) makes the P2MR message the BIP 342 one with ext_flag 1 and key_version set by the key (0x01, 0x03, 0x07; 0x00 or 0x06 in leaf 0xc4), and CHECKSIGMUX (PIN-R1-csm L146) sets key_version to the scheme flag in leaf 0xc2. No error is returned in either case, contrary to the function's own documentation, which promises a TapSighash for Taproot, a SegwitV0Sighash for v0 segwit and a LegacySighash only for legacy outputs (L584-587)."
targets: ["COD-net-miniscript-psbt-signatures", "COD-net-miniscript-psbt-mux"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'a deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'. A signature over the returned digest is never valid where it is checked, so it cannot be used to spend and no unforgeability or key-secrecy property breaks. The deployed signers in bdk-dev do not call sighash_msg (they use p2mr_sighash and mux_sighash; evidence/sighash_msg_callers.out), so no pinned wallet is affected. It is more than informational because the function is the crate's public signing-message API, its own example (examples/psbt_sign_finalize.rs L114-117) shows it as the way to get the message to sign, and a third-party signer that uses it on a P2MR input with a stateful SHRINCS key gets Ok instead of an error, signs the wrong message and consumes a one-time leaf for a signature the node rejects. Not medium: reaching that needs a signer outside the pinned code, and the outcome is a failed spend plus a wasted counter, not a forgery or a key leak."
assumptions:
  - "The caller passes a PSBT input with witness_utxo or non_witness_utxo set for every input, as sighash_msg requires; otherwise it returns MissingSpendUtxos before reaching the branch."
  - "rust-bitcoin resolves to a 0.32.x release (Cargo.toml asks for 0.32.6). The predicates is_p2tr, is_p2wpkh, is_p2wsh and is_p2sh and the function legacy_signature_hash were read at the bitcoin-0.32.6 and bitcoin-0.32.9 tags and are the same in both."
  - "For the P2TR 0xc2 case the reference is the CHECKSIGMUX draft (PIN-R1-csm). The SHRINCSNET node runs only Taproot leaf version 0xc0 and lets any other version, 0xc2 included, succeed unexecuted (src/script/interpreter.cpp L2230-2240), so on SHRINCSNET that half has no on-chain effect at this pin."
  - "No Rust was compiled or run in this lease (no Rust toolchain on the operator's machine, and installing one needs the operator's approval). The behaviour follows from the code path below; GRV-000836 independently reports running sighash_msg on a P2MR input at this commit and getting Ok(LegacySighash)."
evidence: "Reading only; no Rust compiled or run; no network used (test network: none). rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c, src/psbt/mod.rs (blob 9f57a3dc): sighash_msg (L830-916) gets all prevouts with finalizer::prevouts and the spent scriptPubKey with finalizer::get_scriptpubkey (L841-846; finalizer.rs L128-154 read witness_utxo or non_witness_utxo and accept any script). It then tests inp_spk.is_p2tr() (L847). Only that branch reads tapleaf_hash (L853-863). Otherwise (L865-915) it converts sighash_type with ecdsa_hash_ty, defaulting to EcdsaSighashType::All (L866-870), tests is_p2wpkh, is_p2wsh and the two nested P2SH forms (L874-886), and in the remaining case calls cache.legacy_signature_hash(idx, &inp_spk, hash_ty.to_u32()) and returns Ok(PsbtSighashMsg::LegacySighash) (L903-913). rust-bitcoin 0.32.6 (bitcoin/src/blockdata/script/borrowed.rs): is_p2tr requires 34 bytes, witness version 1 and a 32-byte push (L341-345); is_p2wsh and is_p2wpkh require witness version 0 (L325-337); is_p2sh requires OP_HASH160 <20> OP_EQUAL (L200-205). A P2MR scriptPubKey, 0x52 0x20 <32 bytes> (mr.rs is_p2mr, L840-844), fails all four, so it reaches the legacy branch. bitcoin/src/crypto/sighash.rs: legacy_signature_hash (L1024-1041) errors only on an input index out of range and returns UINT256_ONE when SIGHASH_SINGLE has no matching output (L1035, L1327-1330); bitcoin/src/psbt/map/input.rs: PsbtSighashType::ecdsa_hash_ty accepts only 0x01-0x03 and 0x81-0x83 (L194-196 with sighash.rs L449-461), so a Taproot-only 0x00 gives Err(InvalidSighashType) instead. For P2TR, taproot_script_spend_signature_hash (sighash.rs L753-771) always writes KEY_VERSION_0 (L130, L700). The crate itself says signatures in a 0xc2 leaf commit to a different key_version than BIP 342 (mod.rs L1157-1162), and mr.rs MrKey::key_version (L292-305) gives the per-key value for P2MR, but sighash_msg uses neither. evidence/sighash_msg_callers.sh lists references by file and line only: no P2MR or mux digest function exists in rust-miniscript-dev; bdk-dev never calls sighash_msg or PsbtSighashMsg and defines its own p2mr_sighash (src/p2mr/mod.rs L175) and mux_sighash (src/shrincs/sighash.rs L49), which build the BIP 341/342 preimage and overwrite its key_version byte (sighash.rs L71-78); bdk-dev's signer.rs L388-392 states that Psbt::sign must not be used for 0xc2 leaves for the same key_version reason. The diff of src/psbt/mod.rs against the p2mr branch's merge base 8f54b5e3 touches only L272-289, L1137-1144, L1153-1177 and L1250-1260: sighash_msg is upstream code that the fork did not adapt when it added witness v2 outputs. Node doc/p2mr-pqc.md (blob 3b020bd7): the signature message is BIP 342's with ext_flag 1 (L71-75); in leaf 0xc2 key_version is the key type and the hash type byte is mandatory and non-zero (L101-107); in leaf 0xc4 key_version is 0x00 or 0x06 (L143-151). CHECKSIGMUX leaf-version-0xc2.mediawiki (PIN-R1-csm): message hash_TapSighash(0x00 || SigMsg(hash_type, 1) || ext) with key_version set to the scheme flag (L126-146)."
finder_confidence: 0.9
prior_art: "Searched findings, graveyard, leads, tasks, findings/coverage and open PRs on shrincsnet/shrincs.review for sighash_msg, LegacySighash, PsbtSighashMsg and legacy_signature_hash. No finding covers it. It was raised only as follow-up questions: FND-001305 follow-up (now lead-research TASK-900519, open, unanswered) and GRV-000836 follow-up 1, whose body reports a live run at 5365f5e returning Ok(LegacySighash) for a P2MR input with an ECC leaf hash. FND-001343 mentions sighash_msg only as a reader of sighash_type and does not examine its output. FND-000250 covers how 0xc2 signatures encode SIGHASH_DEFAULT, not the digest. TASK-003497 compared bdk-dev's P2MR sighash with the node's, not miniscript's. The CON-prior-art-* nodes (formalization, optimised implementation, security proof, SLH-DSA parameters, test vectors) concern the SHRINCS scheme and do not touch PSBT digests."
task: "TASK-000419"
lease: "LSE-003525"
---

# PsbtExt::sighash_msg returns a legacy ECDSA digest for P2MR inputs and a key_version 0 digest for 0xc2 mux leaves

## What happens

`PsbtExt::sighash_msg` is the public helper in `PIN-R1-net-miniscript` (`5365f5e`) that tells a
signer which 32-byte message to sign for one PSBT input. Its documentation (`src/psbt/mod.rs`
L578-605) sorts outputs into three kinds: Taproot gets a `TapSighash`, v0 segwit gets a
`SegwitV0Sighash`, and legacy outputs get a `LegacySighash`.

A P2MR output (`OP_2 <32-byte root>`) is none of the three. The code has no branch for it:

1. It loads all prevouts and the spent scriptPubKey (L841-846). This works for any script.
2. It asks `inp_spk.is_p2tr()` (L847). rust-bitcoin 0.32 answers yes only for witness version 1,
   so a P2MR output gets no.
3. The `else` branch (L865-915) reads `sighash_type` as an ECDSA type, with `SIGHASH_ALL` when it
   is absent. It then checks for P2WPKH, P2WSH and their P2SH-nested forms. A P2MR output is
   none of them.
4. The last case is "legacy". It calls `legacy_signature_hash(idx, &inp_spk, hash_ty)` with the
   P2MR scriptPubKey as the scriptCode and returns `Ok(PsbtSighashMsg::LegacySighash(..))`
   (L903-913).

The `tapleaf_hash` argument is read only in the Taproot branch, so for P2MR it is silently
ignored. A caller who passes the leaf hash of the leaf it wants to sign gets the same legacy
digest whatever leaf it names.

Two edge cases follow from rust-bitcoin's legacy function:

- With `sighash_type` set to `SIGHASH_SINGLE` and no output at the input's index, the result is
  the constant `0x00..01`, the same for every transaction.
- With `sighash_type` set to the Taproot-only `0x00`, the ECDSA conversion fails and the caller
  gets `Err(InvalidSighashType)`. This is the only P2MR case that returns an error.

## What the message should be

The node (`doc/p2mr-pqc.md` at `PIN-R1-net-node`) uses the BIP 342 message for both P2MR leaf
versions, with `ext_flag` 1 and the tapleaf hash (L71-75). In leaf `0xc2`, `key_version` is the
key type `0x01`, `0x03` or `0x07` (L101-107). In leaf `0xc4` it is `0x00` for a 66-byte P-521 key
and `0x06` for a 98-byte hybrid key (L143-151). A legacy digest is never one of these, so a
signature over it never verifies on the node.

The crate has the input it would need. `MrKey::key_version` (`src/descriptor/mr.rs` L292-305)
returns the right byte for each key. `sighash_msg` takes no key argument, though, and never
calls it.

## The same gap for 0xc2 leaves in Taproot

For a P2TR input, `tapleaf_hash = Some(lh)` leads to
`taproot_script_spend_signature_hash` (L853-857). rust-bitcoin always writes
`key_version = 0x00` there. When `lh` is the hash of a CHECKSIGMUX leaf of version `0xc2`, that is
the wrong message. The CHECKSIGMUX draft (`PIN-R1-csm`, `leaf-version-0xc2.mediawiki` L146) sets
`key_version` to the key's scheme flag. The crate's own updater says the same thing in a comment
(`src/psbt/mod.rs` L1157-1162): it leaves 0xc2 leaf hashes out of `tap_key_origins` precisely
because their signatures commit to another `key_version`. With no `sighash_type` set, this branch
also picks `SIGHASH_DEFAULT`, which the draft forbids in `0xc2` (L136).

On SHRINCSNET this half has no on-chain effect at this pin. The node runs only Taproot leaf
version `0xc0` and lets any other version, `0xc2` included, succeed without running the script
(`src/script/interpreter.cpp` L2230-2240). It matters for any CHECKSIGMUX deployment.

## Who is affected

The pinned wallet is not. bdk-dev (`PIN-R1-net-wallet`) never calls `sighash_msg` or uses
`PsbtSighashMsg` (`evidence/sighash_msg_callers.out`). It computes both messages itself:

- `p2mr_sighash` (`src/p2mr/mod.rs` L173-190) and `mux_sighash` (`src/shrincs/sighash.rs`
  L41-82) build the BIP 341/342 preimage and overwrite its `key_version` byte.
- `signer.rs` L385-393 warns that rust-bitcoin's `Psbt::sign` must not be used on `0xc2` leaves
  for this reason.

The risk is for anyone else who builds a signer on rust-miniscript-dev's public PSBT API. The
crate's own example (`examples/psbt_sign_finalize.rs` L114-117) gets the message to sign from
`sighash_msg`. Run that pattern on a P2MR input and the result is `Ok`, not an error. A stateful
SHRINCS signer that trusts it will:

1. spend a one-time leaf on a message no verifier checks;
2. get a signature that the finalizer still accepts, because the finalizer does not verify P2MR
   signatures (FND-001305, FND-001415);
3. see the node reject the broadcast.

The funds are safe and no key leaks. The cost is a failed spend and a burned stateful leaf. The
signer then has to sign again with a fresh leaf. If it re-signed with the same leaf, that would
be counter reuse, but that would be its own state-handling bug, not this one.

## Why the fork missed it

`sighash_msg` is upstream rust-miniscript code. The diff of `src/psbt/mod.rs` against the `p2mr`
branch's merge base (`8f54b5e3`) touches only the satisfier lookups and the descriptor updater
(`evidence/sighash_msg_callers.out`, last section). When the fork added witness version 2
outputs and their PSBT fields, it did not update the digest helper. The helper still assumes that
any output that is not Taproot or v0 segwit is legacy.

## Suggested fix

- In `sighash_msg`, test `crate::descriptor::mr::is_p2mr(&inp_spk)` before the legacy fallback.
  Then either return a new `SighashError` variant such as `UnsupportedP2mr`, or compute the P2MR
  message. Computing it needs the key, because `key_version` depends on it, so it would take a
  new function such as `p2mr_sighash_msg(idx, cache, leaf_hash, key: &MrKey)`, built the way
  bdk-dev's `mux_sighash` is.
- For a P2TR `tapleaf_hash`, refuse a leaf whose version is `0xc2`, or take the scheme flag as an
  argument. The input's `tap_scripts` gives the leaf version for a known leaf hash.
- More generally, return an error for any witness version above 1 instead of falling through to
  the legacy digest.

A unit test can build a one-input PSBT spending an `mr()` output, call
`sighash_msg(0, &mut cache, Some(leaf_hash))` and expect an error, or the digest that
`bdk-dev`'s `p2mr_sighash` gives for the same input.

## What was not checked

- No Rust was compiled or run in this lease. There is no Rust toolchain on the operator's
  machine, and installing one needs their approval. The claim rests on the code path above and
  on rust-bitcoin's source at two 0.32 tags. `GRV-000836` reports a live run with the same
  result.
- Third-party signers outside the pinned code (hardware wallets, other wallets on
  rust-miniscript-dev) were not surveyed. Whether any of them calls `sighash_msg` on a P2MR input
  is unknown.
- The web wallet and the MCP wallet tools are not pinned in R1 and were not read.

## Untrusted sources consulted

- `TASK-000419` work packet (title and scope, enveloped) and the prior notes `LSE-001649#note-1179`
  and `LSE-001649#note-1221`
- Prior records `FND-000250`, `FND-001018`, `FND-001305`, `FND-001306`, `FND-001341`,
  `FND-001343`, `FND-001415`, `GRV-000836`, `findings/coverage/COV-LSE-001830.md`
- Follow-up list from `GET /follow-ups` (`LEAD-auto-FND-001305-1`, `LEAD-auto-GRV-000836-1`)
- Graph nodes `COD-net-miniscript-psbt-signatures`, `COD-net-miniscript-psbt-mux`,
  `COD-net-miniscript-psbt-leaves`, `COD-net-miniscript-psbt-origins`
- rust-bitcoin source at tags `bitcoin-0.32.6` and `bitcoin-0.32.9`
  (`bitcoin/src/blockdata/script/borrowed.rs`, `bitcoin/src/crypto/sighash.rs`,
  `bitcoin/src/psbt/map/input.rs`), read only
- The pinned files in the front matter, read at their exact commits
