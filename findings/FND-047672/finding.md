---
id: "FND-047672"
type: "finding"
title: "No bdk-hashcover test signs two inputs with one ECC key in one call, leaving shared-aux safety untested"
summary: "sign_ecc and sign_ecc_xpriv pass one fixed aux to every BIP 340 signature in a call. That is safe only because each input and leaf has its own signature message. No test signs two inputs or two leaves with one key in one call, or checks that the signatures differ, so a regression would pass."
authors: [23396902]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
task: "TASK-910942"
lease: "LSE-056781"
finding_type: "vector-gap"
claimed_severity: "informational"
severity_argument: "The informational row of policy/severity.yaml covers test coverage with no known effect on any property. The current code signs each input and leaf over its own message, so nonces differ today; the gap is only that no test would catch a change that broke this."
claim: "In bdk-hashcover at 30a15c69, sign_ecc and sign_ecc_xpriv pass one caller-supplied 32-byte aux to every BIP 340 signature they make in a call, and the tests pass constant aux arrays. No test in tests/p2mr.rs or tests/p2mr_regtest.rs signs two or more inputs, or one key in two committed leaves, with the same ECC key in a single call, and none asserts that the resulting signatures are pairwise different. The only multi-input ECC signing tests use sign_ecc_xpriv with a different derived key per input."
targets:
  - "COD-bdk-hashcover-tests-parity"
  - "COD-bdk-hashcover-p2mr-sign"
assumptions:
  - "Static reading of the pinned sources and tests; nothing was built or run."
  - "The property to protect is that two signatures made with one key and one aux in a call are over different messages, so their BIP 340 nonces differ."
evidence: "src/p2mr/mod.rs (blob c9608627) lines 332-352: sign_ecc signs each matching key with sign_schnorr_with_aux_rand(message, keypair, aux) using the same aux for every call; the message comes from sign_matching_keys per input and per leaf. tests/p2mr.rs (blob da2663c1): ecc_leaf_psbt_spends_default_and_all signs one input (asserts signed.len() == 1); multi_address_wallet_rotates_addresses_and_signs_with_xpriv signs two inputs under different derived keys and asserts assert_ne!(signed[0].key, signed[1].key) plus per-input verification, not distinct signatures. tests/p2mr_regtest.rs (blob 8b867d59): hashcover_wallet_on_a_real_node signs one ECC input; multi_address_wallet_on_a_real_node signs two or more inputs with sign_ecc_xpriv under per-address keys."
finder_confidence: 0.9
prior_art: "GRV-032690 showed that the shared aux is safe because each signature is over its own message, and asked as a follow-up whether a test protects that property. This record answers that no test does."
pins:
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "src/p2mr/mod.rs"
    blob: "c96086275f1d1e0e6af53d17aea50c12005951c6"
    lines: "332-352"
    symbol: "sign_ecc: one aux for every signature in the call"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L332-L352"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr.rs"
    blob: "da2663c1c8abcc929ddecd4b4017f2428228d4e5"
    lines: "533-620"
    symbol: "the only multi-input ECC signing test: different derived keys, no distinctness assertion"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L533-L620"
  - pin: "PIN-EXT-ext-bdk-hashcover"
    path: "tests/p2mr_regtest.rs"
    blob: "8b867d59259bff992f9adb7775e9d4fd678a0ffb"
    lines: "480-495"
    symbol: "regtest multi-input ECC spend with sign_ecc_xpriv and per-address keys"
    permalink: "https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr_regtest.rs#L480-L495"
links:
  - type: "about"
    target: "COD-bdk-hashcover-tests-parity"
  - type: "about"
    target: "COD-bdk-hashcover-p2mr-sign"
  - type: "cites"
    target: "GRV-032690"
follow_ups: []
---

## What the text says

The library's ECC signers for Pay-to-Merkle-Root inputs take one 32-byte value of auxiliary randomness from the caller and use it for every signature they make in that call. The tests pass fixed values.

## The issue

Reusing the auxiliary value is safe only because every signature is over a different message: the message covers the input being signed and the leaf it spends. No test signs two inputs, or two leaves, with the same key in one call, and no test checks that the signatures it gets back differ. The only tests that sign several inputs at once use a different derived key for each input, so they would pass even if every input were signed over the same message.

## Does it matter

Not today: each input and leaf is signed over its own message. It matters as protection against a future change, for example one that computes the message once per call or once per key. Then two inputs signed with the same key and the same auxiliary value would get the same nonce, and that reveals the private key. A test would catch such a change before release.

## What would fix it

Add a test that builds a PSBT with two inputs spending outputs of the same single-key descriptor, and one with a key in two committed leaves. Sign each in one call with a fixed auxiliary value. Assert that every signature verifies for its own input and leaf, and that the signatures, and in particular their nonce parts, are pairwise different.

## Words I introduce

None.

## Detailed evidence

At SatoshiPortal/bdk-hashcover 30a15c69 (blob hashes match PIN-EXT-ext-bdk-hashcover):

- **Signing.** [sign_ecc](https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/src/p2mr/mod.rs#L332-L352) calls sign_schnorr_with_aux_rand(message, keypair, aux) with the same aux for every key the loop matches. sign_ecc_xpriv does the same for each derived child key. The message is the BIP 342-style signature message that sign_matching_keys computes per input and per leaf.
- **tests/p2mr.rs.** ecc_leaf_psbt_spends_default_and_all signs a one-input PSBT (signed.len() == 1). The other ECC signing calls in the file also sign one input, or sign_ecc_xpriv over several inputs. [multi_address_wallet_rotates_addresses_and_signs_with_xpriv](https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr.rs#L533-L620) signs two inputs from two different addresses. Each address has its own derived key. The test asserts that the two keys differ and that each finalized input verifies, but does not compare the signatures.
- **tests/p2mr_regtest.rs.** hashcover_wallet_on_a_real_node signs one ECC input. [multi_address_wallet_on_a_real_node](https://github.com/SatoshiPortal/bdk-hashcover/blob/30a15c6995f0318682f0fbda78baf60ad2d5305c/tests/p2mr_regtest.rs#L480-L495) signs two or more inputs with sign_ecc_xpriv, again with per-address keys.
- A search of both files finds no assertion that compares signatures with each other.

GRV-032690 established that the shared aux is safe in the current code because each signature's message differs. This record adds that no test guards that property.

## Untrusted sources consulted

- TASK-910942 (lead LEAD-auto-GRV-032690-2) and the follow-up text in GRV-032690; data only.
- SatoshiPortal/bdk-hashcover at 30a15c6995f0318682f0fbda78baf60ad2d5305c: src/p2mr/mod.rs, tests/p2mr.rs, tests/p2mr_regtest.rs (read only, not executed).
