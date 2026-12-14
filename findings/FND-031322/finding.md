---
id: "FND-031322"
type: "finding"
title: "Randomized P-521 or BIP 340 signatures in P2MR hybrid keys 0x03/0x07 defeat SHRINCS PRF_msg_sf retry safety"
summary: "In bitcoin-dev CheckP2MRSignature (interpreter.cpp:1952-1975), hybrid keys 0x03/0x07 feed sighash || secp256k1_sig || p521_sig to SHRINCS. If P-521 or BIP 340 uses fresh aux randomness (bdk-dev crates/p521/src/lib.rs:199-200), retrying at the same counter causes two-message WOTS+C reuse."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
task: "TASK-031014"
lease: "LSE-037149"
finding_type: "sec"
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: a concrete cryptographic composition / misuse hazard across Tier-1 bitcoin-dev and bdk-dev that silently defeats SHRINCS's deterministic PRF_msg_sf same-message double-sign safety and leads to catastrophic WOTS+C one-time-leaf reuse on retry."
claim: "In shrincsnet/bitcoin-dev (PIN-R3-net-node, src/script/interpreter.cpp L1952-1975), P2MR hybrid keys 0x03 (SHRINCS+P-521) and 0x07 (SHRINCS+P-521+secp256k1) use a sequential combiner where SHRINCS signs msg = sighash || secp256k1_sig || p521_sig. In shrincsnet/bdk-dev (PIN-R3-net-wallet, crates/p521/src/lib.rs L199-202), p521::SecretKey::sign explicitly recommends passing 32 fresh random aux bytes. If a hybrid signer follows that recommendation (or uses randomized BIP 340 aux_rand) and retries signing the identical transaction at the same SHRINCS state counter c, the second attempt produces a different p521_sig' (or secp256k1_sig'), feeding a different message msg' != msg into SHRINCS and causing two-message WOTS+C leaf reuse."
targets: ["CON-sequential-combiner", "SPC-net-node-p2mr-pqc-leaf", "SPC-prfs", "COD-net-wallet-p521-sign"]
assumptions:
  - "A P2MR hybrid signer (0x03 or 0x07) uses fresh aux randomness for P-521 or BIP 340 as recommended by BIP 340 and bdk-dev crates/p521/src/lib.rs:199-200, and retries signing the same transaction at the same SHRINCS counter c after a crash or network retry."
evidence: "Static inspection of bitcoin-dev src/script/interpreter.cpp L1952-1975 (sequential combiner appends secp256k1_sig and p521_sig to msg before VerifyShrincsSignature) and bdk-dev crates/p521/src/lib.rs L199-235 (paraphrased: SecretKey::sign mixes caller-supplied 32-byte aux randomness into the P-521 nonce derivation, explicitly recommending fresh random bytes). Any change in aux changes (r, s) of p521_sig, which changes the SHRINCS message input and breaks PRF_msg_sf idempotence at counter c."
finder_confidence: 0.97
prior_art: "Checked upstream/main findings/: no existing finding documents that non-deterministic P-521 or BIP 340 aux randomness in P2MR hybrid keys 0x03/0x07 defeats SHRINCS PRF_msg_sf double-sign safety via the sequential combiner."
pins: []
links:
  - type: "about"
    target: "CON-sequential-combiner"
  - type: "about"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "about"
    target: "COD-net-wallet-p521-sign"
  - type: "cites"
    target: "PIN-R3-net-node"
  - type: "cites"
    target: "PIN-R3-net-wallet"
---

# Randomized Hybrid ECC Signatures Defeat SHRINCS `PRF_msg_sf` Double-Sign Safety

## What the text says

Stateful SHRINCS uses deterministic `PRF_msg_sf` so that retrying the same message at the same counter produces the identical signature without risking leaf reuse. In `shrincsnet/bitcoin-dev` (`src/script/interpreter.cpp`, lines 1952–1975), hybrid keys `0x03` and `0x07` feed `sighash || secp256k1_sig || p521_sig` as the SHRINCS message. Meanwhile, `shrincsnet/bdk-dev` (`crates/p521/src/lib.rs`, lines 199–202) recommends passing 32 fresh random auxiliary bytes to P-521 signing.

## The issue

If a hybrid `0x03` or `0x07` signer uses fresh randomness for P-521 or BIP 340 and retries signing the same transaction at the same SHRINCS counter `c`, the inner ECC signature changes. Because the sequential combiner hashes the ECC signatures into the SHRINCS message, SHRINCS signs a different message on the retry with the exact same one-time WOTS+C leaf `c`.

## Does it matter

This silently destroys SHRINCS's deterministic retry safety for hybrid keys, turning a same-transaction retry into catastrophic two-message WOTS+C leaf reuse and signature forgery.

## What would fix it

Mandate strictly deterministic ECC signing (all-zero `aux` for P-521 and no auxiliary randomness for BIP 340) in hybrid `0x03`/`0x07` signers whenever stateful SHRINCS is used, and document this requirement in `doc/p2mr-pqc.md` and `crates/p521/src/lib.rs`.

## Words I introduce

None.

## Evidence

- `shrincsnet/bitcoin-dev` @ `d8b78453` (`PIN-R3-net-node`): `src/script/interpreter.cpp` L1952–1975 appends `secp256k1_sig` and `p521_sig` to `msg` before `VerifyShrincsSignature`.
- `shrincsnet/bdk-dev` @ `88a2202a` (`PIN-R3-net-wallet`, paraphrased): `crates/p521/src/lib.rs` L199–235 recommends 32 fresh random `aux` bytes for `SecretKey::sign`, which changes `(r, s)` on every call.
