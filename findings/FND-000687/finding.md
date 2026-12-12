---
id: "FND-000687"
type: "finding"
title: "bdk-dev's 0xc2 verifier accepts a 65-byte BIP 340 signature whose sighash byte is 0x00, which every pinned rule rejects"
summary: "verify_mux_input parses flag 0x02 signatures with rust-bitcoin's Signature::from_slice, which reads a trailing 0x00 as SIGHASH_DEFAULT. So r || s || 0x00 passes, though schnorr-bip340.mediawiki L33, the 0xc2 draft and BIP 341 reject it; the crate's SHRINCS path refuses an explicit 0x00."
authors: [7247459]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-12"
updated: "2026-12-12"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/verify.rs"
    blob: "65cf6b778df5f0a9b7d2ba64efe7195a052230d5"
    lines: "185-201"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/verify.rs#L185-L201"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "62-67"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L62-L67"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/mod.rs"
    blob: "0eeab3a3b5d69661575eb517de06d19e8496aac3"
    lines: "119-136"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs#L119-L136"
  - pin: "PIN-R1-csm"
    path: "schnorr-bip340.mediawiki"
    blob: "72bbfa07f77cc2fe78606b89ebe1ceaf16c27c5c51196e39798d5a2c3951350c"
    lines: "28-35"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/schnorr-bip340.mediawiki#L28-L35"
  - pin: "PIN-R1-csm"
    path: "leaf-version-0xc2.mediawiki"
    blob: "701b3eb5335dc2b1be1ab1397e676b8cb4a7bc3aa54e2603c859f1963c4a8ebb"
    lines: "130-136"
    permalink: "https://github.com/pqc-workgroup/CHECKSIGMUX/blob/81bcdb2182341e15ad38089888eac635d4da228413d8a03e904558b90e5d54b6/leaf-version-0xc2.mediawiki#L130-L136"
links:
  - type: "about"
    target: "SPC-checksigmux-bip340"
  - type: "about"
    target: "SPC-checksigmux-0xc2"
finding_type: "impl-bug"
claim: "Under the condition that a witness for a leaf of version 0xc2 carries a 65-byte stack element r || s || 0x00 for a flag 0x02 (BIP 340) key, and r || s is a valid BIP 340 signature over the SIGHASH_DEFAULT (0x00) message with key_version 0x02, bdk-dev's verify_mux_input at PIN-R1-net-wallet (verify.rs L185-201) accepts that signature as valid. It parses the element with rust-bitcoin's taproot::Signature::from_slice, which for 65 bytes maps a trailing 0x00 to TapSighashType::Default without error (rust-bitcoin 0.32.8 through 0.32.102, crypto/taproot.rs from_slice; sighash.rs from_consensus_u8). This is contrary to schnorr-bip340.mediawiki L33 at PIN-R1-csm (65 bytes: return false if the final byte is 0x00), leaf-version-0xc2.mediawiki L130-136 (SIGHASH_DEFAULT is not a valid hash_type) and BIP 341's rule for 65-byte signatures. It is also inconsistent with the same crate's SHRINCS path, whose split_sighash_type (mod.rs L119-136) rejects an explicit 0x00 byte, as the crate's own description of the BIP 340 draft says it should (mod.rs L62-67)."
targets: ["PIN-R1-net-wallet", "PIN-R1-csm", "SPC-checksigmux-bip340", "SPC-checksigmux-0xc2"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'edge-case non-interoperability with no security effect.' The verifier accepts one encoding that every pinned rule rejects, so it can call valid a witness that any verifier following the drafts or BIP 341 rejects. No forgery follows: r || s must still be a valid BIP 340 signature by the key's owner over the SIGHASH_DEFAULT message, and only the encoding is malleated. No network enforces flag 0x02 in a P2TR leaf of version 0xc2 (on SHRINCSNET it is an unknown leaf version; GRV-000132), so nothing on chain depends on this verdict today. The practical effect is a wallet's pre-broadcast self-check passing a witness that a draft-following verifier would reject; for example, a co-signer of a multi_a leaf could supply such an element. Not medium: unlike FND-000250, the drafts are not ambiguous on this point, the deviation is one library call in one implementation, and it has no effect on any deployed validity rule."
assumptions:
  - "bdk-dev resolves its bitcoin dependency (\"0.32.8\" in Cargo.toml, no lockfile committed) to a 0.32.x release. I read from_slice at tags bitcoin-0.32.8 and bitcoin-0.32.102, the newest 0.32 tag, and it is the same in both."
  - "The signer of r || s used SIGHASH_DEFAULT with key_version 0x02 and the leaf's tapleaf hash, which bdk-dev's own signer does when a PSBT leaves sighash_type unset (FND-000250)."
evidence: "Reading only; nothing built or run. (1) verify.rs at PIN-R1-net-wallet (blob 65cf6b77) L185-201: for MuxKey::Schnorr the raw stack element goes to taproot::Signature::from_slice; the sighash is mux_sighash(..., MUX_FLAG_BIP340, sig.sighash_type) and the result of verify_schnorr decides validity; there is no check on the length-65 sighash byte. (2) rust-bitcoin bitcoin/src/crypto/taproot.rs, Signature::from_slice (tag bitcoin-0.32.8, L30-45; identical at bitcoin-0.32.102, L33-47): a 65-byte input splits off the last byte and calls TapSighashType::from_consensus_u8, then returns Ok; bitcoin/src/crypto/sighash.rs from_consensus_u8 (bitcoin-0.32.8, L500-513) maps 0x00 to TapSighashType::Default. So r || s || 0x00 parses to the same Signature value as the 64-byte r || s, and mux_sighash with Default yields the SIGHASH_DEFAULT message. (3) schnorr-bip340.mediawiki (blob 72bbfa07) L31-33: 64 bytes means hash_type 0x00; for 65 bytes, return false if the final byte is 0x00. leaf-version-0xc2.mediawiki (blob 701b3eb5) L130-136: hash_type values are those of BIP 341 except SIGHASH_DEFAULT. BIP 341 (bitcoin/bips, bip-0341.mediawiki, script validation rules for 65-byte signatures) also requires the final byte to be non-zero. (4) Contrast in the same crate: mod.rs (blob 0eeab3a3) L119-136, split_sighash_type returns None when the explicit byte is 0x00, and L62-67 describe the BIP 340 draft's rule as 'optionally followed by one sighash type byte, which must not be 0x00'. (5) Under every reading discussed in FND-000250 (parent strips, scheme reparses, or both), a 65-byte element ending in 0x00 is invalid, so this item does not depend on how that discrepancy is resolved."
finder_confidence: 0.9
prior_art: "FND-000250 covers the 64-byte (no sighash byte) SIGHASH_DEFAULT encoding that bdk-dev and rust-miniscript-dev emit and accept, and the contradiction between the two drafts; it does not mention a 65-byte element with an explicit 0x00, which no reading of the drafts allows. GRV-000132 covers the P2TR 0xc2 'unenforced' wording. COV-LSE-000214 and COV-LSE-000380 concern the node's tests. Searched findings, graveyard, coverage notes and open pull requests on main for '65-byte', 'from_slice', 'trailing 0x00' and 'verify_mux_input': no record of this case."
task: "TASK-000409"
lease: "LSE-001338"
---

# bdk-dev's 0xc2 verifier accepts a 65-byte BIP 340 signature ending in 0x00

## Claim

`verify_mux_input` in `src/shrincs/verify.rs` (bdk-dev at `88a2202a`, `PIN-R1-net-wallet`) checks a flag `0x02`
(BIP 340) signature by passing the raw witness element to rust-bitcoin's `taproot::Signature::from_slice`. For a
65-byte element, that function reads the last byte as a sighash type and accepts `0x00` as `SIGHASH_DEFAULT`. So the
verifier accepts `r || s || 0x00` whenever `r || s` is a valid signature over the SIGHASH_DEFAULT message. Every
pinned rule rejects that encoding:

- `schnorr-bip340.mediawiki` L33: for a 65-byte signature, return false if the final byte is `0x00`;
- `leaf-version-0xc2.mediawiki` L130-136: SIGHASH_DEFAULT is not a valid `hash_type`;
- BIP 341: a 65-byte signature's final byte must not be zero.

The crate gets this right on its other path. `split_sighash_type` (`mod.rs` L119-136) refuses an explicit `0x00` for
SHRINCS signatures. The crate's own summary of the BIP 340 draft (`mod.rs` L62-67) states the "must not be `0x00`"
rule.

## How the accepted signature arises

1. The key owner signs the SIGHASH_DEFAULT message (BIP 341 common message, BIP 342 extension with `key_version`
   `0x02`). bdk-dev's signer does exactly this when the PSBT leaves `sighash_type` unset (FND-000250).
2. Anyone holding that witness appends one `0x00` byte to the signature element. Nothing else changes, and the
   commitment to the leaf script is unaffected.
3. `verify_mux_input` parses the 65 bytes into the same `Signature` value as the 64-byte original, computes the same
   message, and reports the input as valid.

A draft-following or BIP 341 verifier would reject step 2's witness at the hash-type check, before any signature
verification.

## Severity

Low. Nothing is forged: the BIP 340 signature itself must be genuine, and only its encoding changes. No deployed rule
evaluates flag `0x02` in a P2TR leaf of version `0xc2`. On SHRINCSNET such a leaf is an unknown leaf version
(GRV-000132), and the node's own `0xc2` rules under P2MR do not define flag `0x02`. The effect is limited to this
verifier's verdict. A wallet that uses `verify_finalized_psbt_input` as a pre-broadcast check, for example on a
`multi_a` leaf where a co-signer supplied an element, would be told a witness is valid that a verifier following the
drafts rejects.

## Suggested fix (for the bdk-dev maintainers to consider)

In the `MuxKey::Schnorr` branch, reject an element of length 65 whose last byte is `0x00` before calling
`from_slice`. That matches `split_sighash_type` on the SHRINCS path. A test would add one rejected case for
`r || s || 0x00`.

## Scope notes

This item stands on its own, whatever is decided about FND-000250. FND-000250 concerns the 64-byte form, where the
two drafts disagree. A 65-byte element ending in `0x00` is invalid under every reading of the drafts.
