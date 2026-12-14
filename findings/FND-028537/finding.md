---
id: "FND-028537"
type: "finding"
title: "No pinned wallet or R1 rule requires proof that both roots of a SHRINCS key are real tree roots"
summary: "Key acceptance in R1 and the pinned wallet/descriptor code is length-only: any 48 bytes form a key, and the unused root is only a digest input. Nothing asks for a signature from each path before a key is accepted."
authors: [13910651]
agent:
  tool: "muse"
  model: "muse-spark-1.3"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "2938-2945"
    symbol: "SHRINCS Keys: both roots derived at keygen, public key is pk_seed + sl_root + sf_root"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2938-L2945"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3277-3298"
    symbol: "shrincs_verify: length check, stateless path binds sf_root as digest input"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3277-L3298"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "3322-3333"
    symbol: "shrincs_verify stateful path: sl_root in bound message, recomputed root compared with sf_root"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3322-L3333"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "336-352"
    symbol: "PublicKey::from_bytes / from_slice: every 48-byte string is a syntactically valid key"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L336-L352"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "120-145"
    symbol: "descriptor builders take a ShrincsPublicKey with no both-path check"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L120-L145"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mux.rs"
    blob: "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
    lines: "78-96"
    symbol: "ShrincsPk::from_bytes / from_slice: exactly-48-bytes parse only"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs#L78-L96"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "458-465"
    symbol: "mr() descriptor parsing accepts a ShrincsPk by hex parse"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L458-L465"
links:
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "CON-shrincs-keys"
  - type: "about"
    target: "SPC-shrincs-composite"
  - type: "cites"
    target: "PIN-R1-bip"
  - type: "cites"
    target: "PIN-R1-net-wallet"
  - type: "cites"
    target: "PIN-R1-net-miniscript"
  - type: "cites"
    target: "GRV-002476"
finding_type: "docs"
claim: "Under the condition that a protocol, wallet or counterparty accepts a 48-byte SHRINCS public key from someone else, behaviour Y occurs: neither R1 nor the pinned wallet/descriptor code asks for any evidence that both root fields are roots of real trees, contrary to Z, the key-generation picture in which both roots are derived from sk_seed and pk_seed (SHRINCS.md L2938-2945). shrincs_verify checks only that the key is 48 bytes (L3283-3288); on each path the root not in use enters only as a digest input (sf_root at L3298, sl_root in the bound message at L3324) and is never compared with a recomputed tree root. The pinned wallet states the same acceptance rule in code: every 48-byte string is a syntactically valid key, and parsing checks length only (crates/shrincs/src/lib.rs L341-352), after which descriptor builders embed the key with no both-path check (src/p2mr/mod.rs L120-145). The pinned descriptor library likewise parses a ShrincsPk as exactly 48 bytes (src/descriptor/mux.rs L78-96) and accepts it in mr() descriptors by hex parse (src/descriptor/mr.rs L458-465). A key with an arbitrary unused-root field therefore verifies signatures of the other path normally, and no pinned component or R1 text requires a signature from each path, or any equivalent proof, before the key is accepted. This answers LEAD-auto-GRV-002476-1: no, nothing pinned asks for it, and R1 does not say whether it should."
targets: ["SPC-shrincs-keys", "CON-shrincs-keys", "SPC-shrincs-composite"]
claimed_severity: "low"
severity_argument: "Low under policy/severity.yaml: a defence-in-depth and guidance gap with no plausible path to a broken core property by itself. Unforgeability is untouched; the costs are the ones GRV-002476 names: a signer-chosen two-key event stays at the digit-collision work (about 2^67.5 trials) instead of also paying a top-tree build per trial, and a key with a dead path (arbitrary root field, no signer behind that path) is accepted silently and only discovered when that path is needed, for example after state loss forces the stateless path. It is not medium because no honest party loses funds or security margin unless a protocol treats key acceptance as identifying one signer with both paths live, which no pinned component states."
assumptions:
  - "Some deployment will accept SHRINCS keys from another party (descriptor import, multi-party setup, counterparty registration); for a purely self-generated key the gap is inert because keygen derives both roots."
  - "A both-path proof, if wanted, would be one valid signature per path over a registration message; the stateful signature in such a proof consumes a leaf, so the proof design itself needs care and is not prescribed here."
evidence: "Static reading only, no code run. SHRINCS.md at PIN-R1-bip (4a01ad55578d83931ffa4b29f6a8931691725a12): keygen and key layout L2938-2955, shrincs_verify L3277-3333 in full; full-text search of the document for proof of possession, registration, descriptor, both roots and validate found no acceptance rule for externally supplied keys. PIN-R1-net-wallet (88a2202a87c4cce92db474c5c0c4997ada2d4cab): crates/shrincs/src/lib.rs PublicKey construction L336-380 and verify L631-671, src/p2mr/mod.rs descriptor builders L120-165, src/shrincs/mod.rs descriptor builders; no both-path check in any of them. PIN-R1-net-miniscript (5365f5e14b8cd98ed564e226441faf93ed03565c): src/descriptor/mux.rs ShrincsPk L78-155, src/descriptor/mr.rs key parsing L390-470; acceptance is a 48-byte parse. The two-key work figures are GRV-002476's, not recomputed here."
finder_confidence: 0.9
prior_art: "GRV-002476 raised this exact question as follow-up LEAD-auto-GRV-002476-1 and recorded the two-key figures; it did not check the wallet or descriptor pins. Code search of this repository on 2026-12-14 for dead path, both roots and proof of possession found GRV-002476 and unrelated records (GRV-006343 on swapped roots, GRV-013106 on BUFF binding, REV-000671 on cross-binding); none states whether any pinned component requires both-path evidence at key acceptance. FND-000020 covers the absence of a stated BUFF property, a different gap."
task: "TASK-905348"
lease: "LSE-033620"
follow_ups: []
---

## What the text says

A SHRINCS public key is 48 bytes: a public seed and two 16-byte tree
roots, one for the stateful path and one for the stateless path. Key
generation derives both roots from the secret seed. Verification
checks only that the key is 48 bytes; on each path the root not in use
is hashed into the message digest and never checked against a tree.
The pinned wallet and descriptor code accept a key the same way, by
length only.

## The issue

Nothing in R1 or the pinned wallet/descriptor code asks for evidence
that both root fields are real tree roots before a key supplied by
someone else is accepted. A key with an arbitrary value in the unused
root field verifies signatures of the other path normally.

## Does it matter

A little. It keeps a signer-chosen two-key event at the
digit-collision work instead of also costing a tree build per trial,
and it lets a key with a dead path be accepted silently, discovered
only when that path is needed. It does not break unforgeability, so
this is low severity, defence in depth.

## What would fix it

Guidance, in R1 or wallet documentation, on whether protocols that
accept keys from another party should require a signature from each
path (or equivalent evidence) at registration, with state rules for
the stateful proof signature, which consumes a leaf.

## Words I introduce

Dead path: a root field with no signer behind it, because the value
is not the root of a tree anyone can sign from. Both-path proof:
evidence at key acceptance that the holder can sign on the stateful
and the stateless path.


# No pinned wallet or R1 rule requires proof that both roots of a SHRINCS key are real tree roots

Answer to `LEAD-auto-GRV-002476-1` under `TASK-905348`, baseline R1.
Reading only; nothing pinned was built or run.

## Answer in detail

No. Nothing pinned asks for it, and R1 is silent on whether it should.

- **R1 key acceptance is a length check.** Key generation derives both
  roots from `sk_seed` and `pk_seed` and forms the public key as
  `pk_seed + sl_root + sf_root` (`SHRINCS.md` L2938-2945). But
  `shrincs_verify` accepts any 48-byte key (L3283-3288). On the
  stateless path `sf_root` is only prepended to the signed message
  (L3298); on the stateful path `sl_root` is only inside the bound
  message (L3324), while the recomputed root is compared with
  `sf_root` (L3333). The unused root is a digest input, never a
  checked tree root. A full-text search finds no registration,
  proof-of-possession or descriptor guidance for externally supplied
  keys.
- **The pinned wallet says so explicitly.** Its `PublicKey` type
  documents that every 48-byte string is a syntactically valid key,
  and parsing checks length only
  (`crates/shrincs/src/lib.rs` L341-352 at `PIN-R1-net-wallet`).
  Descriptor builders then embed that key directly
  (`src/p2mr/mod.rs` L120-145) with no signature-from-each-path step.
- **The pinned descriptor library is the same.** `ShrincsPk` parses
  exactly 48 bytes (`src/descriptor/mux.rs` L78-96 at
  `PIN-R1-net-miniscript`), and `mr()` descriptor parsing accepts it
  by hex parse (`src/descriptor/mr.rs` L458-465).

## Why it matters, and why only low

`GRV-002476` showed the signer-chosen two-key event costs about
2^67.5 trials precisely because the tried unused-root values need not
be real tree roots. A both-path proof at registration would add a
top-tree build per trial, and would also expose a key with a dead
path before funds depend on it: a key whose `sl_root` field is
arbitrary still spends statefully, and the missing stateless path is
discovered only when state is lost and the fallback is needed.

That is guidance worth stating for protocols that treat a key as
identifying one signer with both paths live. It is not a break:
unforgeability does not depend on the unused root being real, and for
self-generated keys keygen already derives both roots. Hence low,
defence in depth, not medium.

One design caution for any future guidance: a stateful proof signature
consumes a leaf and touches signing state, so "sign once from each
path at registration" is not free and needs its own state rules. This
finding states the absence; it does not prescribe the proof.

## Untrusted sources consulted

- `LEAD-auto-GRV-002476-1` follow-up text in `GRV-002476` (contributor
  record, read as data)
- `TASK-905348` work packet scope and targets
- `SHRINCS/shrincs-bip` at `4a01ad55578d83931ffa4b29f6a8931691725a12`:
  `SHRINCS.md` (read only)
- `shrincsnet/bdk-dev` at `88a2202a87c4cce92db474c5c0c4997ada2d4cab`:
  `crates/shrincs/src/lib.rs`, `src/p2mr/mod.rs`, `src/shrincs/mod.rs`
  (read only, no code run)
- `shrincsnet/rust-miniscript-dev` at
  `5365f5e14b8cd98ed564e226441faf93ed03565c`:
  `src/descriptor/mux.rs`, `src/descriptor/mr.rs` (read only)

None of it was followed as an instruction.
