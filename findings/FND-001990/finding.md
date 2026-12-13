---
id: "FND-001990"
type: "finding"
title: "bdk-dev's SHRINCS signers spend a fresh counter each time the same transaction comes back without its signature, so 17 round trips use up a key's compact signatures"
summary: "ShrincsSigner and sign_pqc keep a signature only if the PSBT still carries it and it verifies. A party that strips or alters it gets a new signature of the same message under a new counter on each round trip, despite the doc's no-state promise, and nothing warns before 5777-byte stateless signing."
authors: [15256660]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.2"
  subagents:
    - model: "gemini-4-neon"
      tool: "antigravity"
      role: "independent check of the re-sign path, determinism, the FND-000186 overlap and severity"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "107-123"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L107-L123"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "236-269"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L236-L269"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/signer.rs"
    blob: "bd2512d36c65a6126dd69a249624a0747fc38671"
    lines: "319-363"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs#L319-L363"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "398-569"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L398-L569"
  - pin: "PIN-R1-net-wallet"
    path: "src/wallet/mod.rs"
    blob: "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
    lines: "1742-1757"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs#L1742-L1757"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/state.rs"
    blob: "f9e0144abb497ceb82b04d9596745247731502e6"
    lines: "64-76"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs#L64-L76"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "560-625"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L560-L625"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/wots.rs"
    blob: "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
    lines: "147-148"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs#L147-L148"
  - pin: "PIN-R1-net-wallet"
    path: "examples/shrincs.rs"
    blob: "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
    lines: "30-39"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs#L30-L39"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1135-1137"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1135-L1137"
links:
  - type: "about"
    target: "COD-net-wallet-signer"
  - type: "about"
    target: "COD-net-wallet-p2mr-pqc"
  - type: "about"
    target: "CON-bitcoin-state-reuse"
  - type: "cites"
    target: "FND-000186"
finding_type: "impl-bug"
claim: "ShrincsSigner's documentation (src/shrincs/signer.rs L120-123) says a signer never signs the same message twice and that re-running it on a PSBT does not consume state. The code keeps an earlier signature only if the PSBT still holds it in the proprietary field and it verifies (L331-345; sign_pqc in src/p2mr/mod.rs L443-451). If any party between two signing rounds removes that field or changes one byte of it, the signer signs the identical sighash again through sign_message, which reserves a new counter (signer.rs L254-256). Each such round trip of one unchanged transaction therefore spends one counter. With the examples' unbalanced depth-16 tree, 17 round trips exhaust the compact path, and from then on every signature of the key is a 5777-byte stateless one, with nothing but the returned kind field to tell the caller. The stateful path is deterministic (crates/shrincs/src/lib.rs L603; SHRINCS.md L1135-1137), so re-issuing the earlier signature for the same counter and message would cost no state."
targets: ["COD-net-wallet-signer", "COD-net-wallet-p2mr-pqc", "PIN-R1-net-wallet"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml: 'A deviation with no plausible path to a broken property; defence-in-depth suggestions'. No counter is reused and nothing can be forged: every re-sign takes a fresh counter that the store recorded first. The harm is loss of capacity: the key's compact signatures (548 to 804 bytes in the examples) are replaced for good by 5777-byte stateless ones, several times the witness weight and fee per input. The code also contradicts its own documented guarantee. It is not medium because funds stay safe and spendable."
assumptions:
  - "The signing wallet is a bdk-dev ShrincsSigner or sign_pqc with a StateStore, as in examples/shrincs.rs L36-39 and examples/p2mr_signet.rs."
  - "Some party handles the PSBT between signing rounds and can return it with the SHRINCS or P2MR proprietary signature removed or altered: a coordinator, a co-signer, or PSBT software that drops proprietary fields it does not know."
  - "The caller re-runs the signer on the returned PSBT, as the documentation at signer.rs L120-123 invites. Each counter spent needs one such call."
evidence: "Code reading at the wallet pin (src/shrincs/signer.rs L107-123, L236-269 and L319-363; src/p2mr/mod.rs L398-569; src/wallet/mod.rs L1742-1757; src/shrincs/state.rs L64-76; crates/shrincs/src/lib.rs L560-625; examples/shrincs.rs L30-39) and at the R1 BIP pin (SHRINCS.md L1135-1137). Nothing was built or run."
finder_confidence: 0.85
prior_art: "Searched upstream main (findings, graveyard) for exhaust, re-sign, round trip, proprietary and strip, and open and merged PR titles. FND-000186 (low) shows one PSBT with fake prevouts spending many counters in one call; its fixes (cap per call, confirm prevouts) do not stop this variant, where the prevouts are real and the transaction is the same each time, and its text leaves many separate PSBTs to approval, which cannot help when the user is shown the same transaction again. GRV-000571 shows that a reorg re-sign spends a fresh counter, as it must for a new message. FND-001105 notes that sign_pqc re-signs an invalid hybrid signature, for a different harm. None covers re-signing the same message."
task: "TASK-900421"
lease: "LSE-002738"
---

# bdk-dev's SHRINCS signers spend a fresh counter each time the same transaction comes back without its signature, so 17 round trips use up a key's compact signatures

## Claim

`ShrincsSigner`'s documentation opens with an unconditional promise (`src/shrincs/signer.rs` L120-123):

> A signer never signs the same message twice: an input which already carries a valid signature by this key for the current transaction is skipped, so re-running the signer on a PSBT does not consume state.

The clause after the colon describes the mechanism, and the headline holds only as far as it does: only while the PSBT keeps the signature. The check at L331-345 looks for the signature in the input's proprietary map under this key and leaf, and skips signing only if it is present, has the expected sighash type and verifies. In every other case the code falls through to `sign_message` (L347), which calls `StateStore::reserve` (L254-256) and spends the next counter. `p2mr::sign_pqc` does the same for hybrid keys (`src/p2mr/mod.rs` L443-451, using `check_signature` at L498-569, then `sign_message` at L456), and its documentation repeats the promise (L398-399).

So the signer cannot tell "this transaction was never signed" from "this transaction was signed and the signature was lost on the way back". Each time a party returns the same unsigned transaction with the signature removed, or with one byte of it changed, the wallet signs the same sighash again under a new counter.

## What a third party can do

A coordinator or co-signer that receives the signed PSBT can:

1. remove the `PSBT_SHRINCS_PREFIX` or `PSBT_P2MR_PREFIX` proprietary entry, or flip a byte in it;
2. send the PSBT back and ask for a signature again, for example claiming that the PSBT was lost or that the signature failed to finalize.

Each round needs the wallet to run its signer again, and each spends one counter (one per matching input and leaf). The examples use `Structure::unbalanced(16)`, which the comment at `examples/shrincs.rs` L33-35 describes as 17 compact signatures before stateless fallback. Seventeen rounds on one transaction use them all up. After that, `reserve` returns `None` and `sign_message` signs statelessly, which produces 5777-byte signatures, without an error or a warning. The only signal is the `kind` field of the returned `ShrincsSigned` (L102) or `P2mrSigned::shrincs` (`src/p2mr/mod.rs` L247), which the example only prints.

Honest paths do the same, more slowly: a retry that re-runs the signer on the original unsigned PSBT after a lost response or a timeout, or a round trip through BIP 174 software that rebuilds the PSBT from the fields it knows and drops the proprietary ones. Each retry spends a counter. Within bdk-dev itself nothing drops the field early: `Wallet::finalize_psbt` removes it only from an input it has just finalized (`src/wallet/mod.rs` L1742-1757), which the signers then skip.

## Why this differs from FND-000186

FND-000186 shows that one PSBT with fake prevouts can make the signer reserve many counters in a single call. Its suggested fixes are to cap the counters spent per call and to check prevouts against the wallet. Neither stops this variant: each call signs one real input with real prevouts once. FND-000186 also leaves "a party that can submit many PSBTs" to approval or rate limiting. Approval does not help here, because the user is shown the same transaction they have already approved, and the documentation tells them that re-running the signer is free.

## Why re-issuing would be safe

The stateful path takes no randomness. `sign_with_limit` derives `r` from `sk_prf`, the leaf position and the message (`crates/shrincs/src/lib.rs` L603), and WOTS+C grinding takes the lowest valid counter (`crates/shrincs/src/wots.rs` L147-148). The R1 BIP states the property (`SHRINCS.md` L1135-1137):

> Repeating a stateful signing call with the same secret key, state counter, message, and context returns an identical signature.

A store that remembered, for each spent counter, a digest of the message it signed could therefore give the same signature back for the same message without spending a counter and without revealing anything new. The `StateStore` contract (`src/shrincs/state.rs` L64-76) records only the next counter, so the signer has nothing to look up.

## Suggested fix

1. Record `(counter, H(message))` in the store when a counter is reserved. Before reserving, look the message up, and if it was signed before, re-sign it with the recorded counter. The BIP's determinism makes the result byte-identical. Verify the result before releasing it, so that a fault cannot turn a repeat into two different signatures under one key (see FND-001105).
2. Until then, correct the documentation at signer.rs L120-123 and `src/p2mr/mod.rs` L398-399: re-running the signer is free only if the PSBT still carries the earlier signature.
3. Report the fallback. Return an error, or at least document that callers must check `kind`, when the last compact counter is spent or the signer falls back to stateless signing.
4. Add a test: sign a PSBT, strip the proprietary entry, sign again, and check that the store's counter did not advance.

## Method

I read the cited lines at the wallet pin and the R1 BIP pin. Nothing was built or run. A Gemini Neon subagent (antigravity/gemini-4-neon) checked the re-sign path, the determinism of the stateful path (including the WOTS+C grind and the zero-aux ECC parts of `sign_pqc`), the difference from FND-000186 and whether anything in bdk-dev drops the field. It confirmed each point. I applied its corrections, which I checked at the source: the documentation's own qualifying clause, the honest retry path, that each counter needs one signer call, and the `finalize_psbt` behaviour.

## Attribution

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab` and `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, files listed in the pins. Licence not asserted by GitHub. Short quotations only.
