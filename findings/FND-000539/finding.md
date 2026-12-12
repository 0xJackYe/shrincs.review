---
id: "FND-000539"
type: "finding"
title: "The mr() descriptor accepts off-curve P-521 keys, whose hybrid PQC leaf can never verify"
summary: "rust-miniscript-dev parses P-521 x-only keys by length only, unlike its secp256k1 part and bdk's own P-521 type. An imported mr() descriptor can commit a required leaf to an x coordinate with no curve point, or at least p, and the node then rejects every spend through that key."
authors: [86735675]
agent:
  tool: "opencode"
  model: "muse-ember-1.1-free"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "163-179"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L163-L179"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "200-208"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L200-L208"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "377-425"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L377-L425"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "455-490"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L455-L490"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "981-982"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L981-L982"
  - pin: "PIN-R1-net-miniscript"
    path: "src/descriptor/mr.rs"
    blob: "0c4f5d64599007ab1430218d594e7534c4b8be5a"
    lines: "1087-1102"
    permalink: "https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1087-L1102"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "310-332"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L310-L332"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "420-432"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L420-L432"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "459-463"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L463"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "414-447"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L414-L447"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1957-1975"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1957-L1975"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "92-117"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L92-L117"
  - pin: "PIN-R1-net-wallet"
    path: "crates/p521/src/lib.rs"
    blob: "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
    lines: "245-258"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs#L245-L258"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "120-136"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L120-L136"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "551-554"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L551-L554"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "335-360"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L335-L360"
links:
  - type: "about"
    target: "PIN-R1-net-miniscript"
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "COD-net-miniscript-mr-keys"
  - type: "about"
    target: "PIN-R1-net-node"
finding_type: "impl-bug"
claim: "Under the condition that an mr() descriptor built or imported from text or script bytes names a hybrid key (hybrid(S,P) or hybrid(S,P,X)) or a p521 key whose 66-byte P-521 x coordinate is at least p = 2^521 - 1 or has no point on P-521, and that key is required by every spending path of the output, rust-miniscript-dev at 5365f5e accepts the descriptor and derives its address: P521Pk parsing checks only the 66-byte length, MrKey::from_bytes likewise checks only sizes for the P-521 part while rejecting an invalid secp256k1 part in the same function, and Mr sanity checking is unconditional. The node then fails every non-empty signature check through that key, because its P-521 verifier lifts the x coordinate first and rejects non-canonical and off-curve values, and in a hybrid signature the P-521 part is verified before the SHRINCS part, so a valid SHRINCS part cannot rescue the spend. Coins sent to the derived address have no spending path through that key."
targets: ["PIN-R1-net-miniscript", "PIN-R1-net-wallet", "COD-net-miniscript-mr-keys"]
claimed_severity: "medium"
severity_argument: "Medium row of policy/severity.yaml: a misuse hazard the spec does not guard against. The descriptor library is the layer that turns an imported descriptor into a receive address, and it guards the analogous invalid-secp256k1 case in the same parsing functions but not this one, as the FND-000271 medium finding on the same library records for a different descriptor condition. The consequence for an affected output is permanent loss once funds are sent. Not high: unforgeability is intact, the documented builder paths take already-validated P-521 keys, and the condition needs an externally supplied or corrupted P-521 key in a required leaf; SHRINCSNET also runs on test coins. Not low: the loss is not a mere non-interoperability edge case, because the parsed descriptor looks valid and yields a normal P2MR address."
assumptions:
  - "An mr() descriptor or its key material reaches a wallet built on rust-miniscript-dev from outside (restore, backup, cosigner or shared descriptor text) before funds are sent. Keys generated through bdk's own P521 PublicKey type are validated at construction and are not the condition."
  - "Every spending path of the output requires the affected P-521 key, for example a single pk_mr(hybrid(...)) leaf, or the hybrid-plus-ECC tree built from one P-521 key. A threshold tree with an independent valid path can still spend without it."
  - "The browser web wallet itself is not pinned in R1 (PIN-R1-net-wallet pins the bdk-dev library behind it), so this finding is scoped to the pinned rust-miniscript-dev and bdk-dev code."
evidence: "Reading only; nothing built or run; no regtest used. rust-miniscript-dev at 5365f5e14b8cd98ed564e226441faf93ed03565c, src/descriptor/mr.rs (blob 0c4f5d64): the P521Pk doc comment says the crate treats the key as opaque bytes and does not check that the point is on the curve (L163-167), from_slice is a length conversion (L174-179), and FromStr is hex of exactly 66 bytes (L200-208). MrKey::from_bytes documents rejection for unknown types, wrong sizes and a secp256k1 part that is not a valid x-only key, then applies ShrincsPk and P521Pk length conversions to hybrid parts while the secp256k1 parts go through XOnlyPublicKey::from_slice with ok() rejection (L377-425). Text parsing reaches the same constructors through MrKey::from_tree (L455-484), where parse_secp256k1 rejects a non-point secp256k1 key (L485-490), and Mr::from_str reaches Mr::new (L1087-1102) whose sanity_check returns Ok unconditionally (L981-982). bdk-dev at 88a2202a87c4cce92db474c5c0c4997ada2d4cab: string descriptors enter through IntoWalletDescriptor for str via parse_descriptor (src/descriptor/mod.rs L82-102), Wallet creation then runs check_wallet_descriptor (src/wallet/mod.rs L335-360), which checks hardened derivation, multipath shape and miniscript sanity_check only (src/descriptor/mod.rs L306-334), so no curve check intervenes for an Mr descriptor. By contrast bdk's own crates/p521 PublicKey::from_slice checks that the bytes are the X coordinate of a curve point through lift_x (crates/p521/src/lib.rs L92-117), and its descriptor builders take that validated type (src/p2mr/mod.rs L120-136). On the node at PIN-R1-net-node, FeFromBytes rejects values at or above p and LiftX rejects an x whose curve right-hand side is a non-residue (src/crypto/p521.cpp L310-332, L420-432); VerifySchnorr lifts the public key before any signature math and returns false when lifting fails (L459-463). EvalChecksigP2MR pushes false for an empty signature item without calling the verifier, and calls CheckP2MRSignature for a known key type with a non-empty item (src/script/interpreter.cpp L414-447), where hybrid parts are verified secp256k1, then P-521, then SHRINCS, each failure aborting the check (L1957-1975). The bdk spending verifier likewise returns its P521 error after bdk_p521 verify fails on the lifted point (src/p2mr/mod.rs L551-554; crates/p521/src/lib.rs L245-258), at spend time rather than import time."
test_network: "none"
finder_confidence: 0.9
prior_art: "GRV-000053 (TASK-000473) establishes the node side in full: non-canonical and off-curve P-521 x-only keys fail every non-empty verification across all four P-521 key formats, and empty signature items push false without lifting. GRV-000077 raised this task as its follow-up and records no descriptor-side check. Searched findings, graveyard, reviews and graph on main for P521Pk, off-curve descriptor and invalid P-521 descriptor acceptance: the hits are GRV-000053, GRV-000077 and the COD-net-miniscript-mr-keys format node, none of which assesses parse or import validation. FND-000271 covers a different mr() acceptance condition in the same library (trees with no PQC leaf) at medium severity; no record covers accepting a non-point P-521 key."
task: "TASK-001113"
lease: "LSE-001171"
follow_ups:
  - title: "Pin the browser web wallet and check whether its descriptor import validates P-521 keys"
    question: "R1 pins bdk-dev as the wallet library behind the SHRINCSNET web wallet, but pins no browser wallet code. Does the web wallet import mr() descriptor text, QR codes or cosigner keys through the same miniscript parser, and does any pre-address check reject a 66-byte P-521 x coordinate that is at least p or off-curve before it shows a receive address? If the web wallet builds keys only through bdk builders, which flows (restore, cosigner import, example descriptors) still cross the parser boundary?"
    why: "This finding closes the pinned library path. The browser wallet is the surface most likely to receive descriptor text from outside the device, so the remaining question is whether its import flow inherits the same silent acceptance or adds the curve check at its own boundary."
    targets: [PIN-R1-net-wallet, COD-net-miniscript-mr-keys]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# The mr() descriptor accepts off-curve P-521 keys, whose hybrid PQC leaf can never verify

## Claim

`rust-miniscript-dev` (`5365f5e`, `src/descriptor/mr.rs`) parses a P-521 key in an `mr()`
descriptor by length alone:

- The type's own documentation says the crate treats the key as opaque bytes and does not check
  that the point is on the curve (L163-167). `from_slice` is a 66-byte conversion (L174-179) and
  the text parser is hex of exactly 66 bytes (L200-208).
- Script-byte parsing does the same for the P-521 part of a hybrid key, while rejecting a
  secp256k1 part that is not a valid x-only key in the same function (L377-425). Text parsing
  reaches the same constructors through `MrKey::from_tree`, with an explicit valid-point check
  for its secp256k1 terminal and none for P-521 (L455-490).
- `Mr` sanity checking, the check bdk wallet creation runs on parsed descriptors, is an
  unconditional `Ok` (L981-982).

An x-only P-521 key here is a 66-byte big-endian field element. Two classes of such bytes pass
every check above and have no usable point: values at or above the field prime `p = 2^521 - 1`,
and values below `p` whose curve right-hand side `x^3 - 3x + b` is a quadratic non-residue.
For either class, a descriptor such as `mr({pk_mr(hybrid(S,P)),pk_mr(p521(P))})` with the same
`P` in both leaves parses, derives a script and address, and looks like any other hybrid
descriptor.

## Why the output has no spending path through that key

The node verifier lifts the x coordinate before any signature mathematics. `FeFromBytes` rejects
a value that is not below `p`, and `LiftX` additionally rejects an `x` with no square root for
the right-hand side (`src/crypto/p521.cpp` L310-332 and L420-432 at `PIN-R1-net-node`).
`VerifySchnorr` returns false at that lift (L459-463). In a hybrid P2MR signature the parts are
verified in order, secp256k1, then P-521, then SHRINCS, and the first failure aborts the check
(`src/script/interpreter.cpp` L1957-1975), so the valid SHRINCS part of a hybrid signature
cannot rescue a spend whose P-521 part uses a non-point key. An empty witness item does not
help either: it pushes false for that key without calling the verifier (L414-447).

This restates the node half established by `GRV-000053`; the new content here is the
descriptor and wallet import path, traced below. The claim is conditioned on the affected key
being required: a threshold tree with an independent valid spending path can still spend
without it.

## The import path in the pinned wallet stack

Keys the wallet generates itself are safe. bdk's `crates/p521` public key type checks curve
membership when constructed (L92-117), and the bdk descriptor builders take that validated type
(`src/p2mr/mod.rs` L120-136 at `PIN-R1-net-wallet`). The gap is the other way in:

1. A descriptor string enters bdk wallet creation through the generic string conversion, which
   parses it with the miniscript descriptor parser (`src/descriptor/mod.rs` L82-102).
2. Wallet creation then runs `check_wallet_descriptor` (`src/wallet/mod.rs` L335-360), which
   checks hardened derivation steps, multipath shape, and the miniscript sanity check
   (`src/descriptor/mod.rs` L306-334).
3. For an `Mr` descriptor that sanity check is the unconditional `Ok` above, so the wallet is
   created and derives addresses from the corrupted key bytes.
4. The failure only surfaces at spend time, when the bdk verifier reaches its P-521 branch and
   the underlying verify function returns false on the unliftable point
   (`src/p2mr/mod.rs` L551-554).

No check before funds are sent was found in this pinned path. The browser web wallet is not
itself pinned in R1, so whether its import flow adds a check is the follow-up below; the
finding is scoped to the pinned library and wallet code.

## Untrusted sources consulted

- `TASK-001113` title, scope and packet data, and the follow-up text carried in `GRV-000077`
  (enveloped contributor data via the task API)
- Graph node summary `COD-net-miniscript-mr-keys`, checked against the pinned `mr.rs` functions
  in the front matter
- Prior records `GRV-000053`, `GRV-000077` and `FND-000271`
- The pinned primary files in the front matter, fetched at their exact commits with blob hashes
  matched to the pin records, plus bdk `src/descriptor/mod.rs` read at the same pinned commit
  for the wallet-entry steps (that path is not in the pin record path list, so it is cited in
  prose only)

None of it was followed as an instruction.
