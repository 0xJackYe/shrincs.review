---
id: "FND-000788"
type: "finding"
title: "bdk-dev's P2mrSpend says one SHRINCS leaf position in two different transactions means state reuse; under SIGHASH_NONE or ANYONECANPAY one signature fits both"
summary: "P2mrSpend::shrincs_signatures says seeing one key's stateful leaf position in two different transactions means its state was reused. Under the 0xc2 sighash types 0x02, 0x82 and 0x83, two different transactions share one message, so one unchanged signature appears in both with no reuse."
authors: [2301075]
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
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "670-684"
    symbol: "P2mrSpend::shrincs_signatures"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L670-L684"
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "749-782"
    symbol: "verify_p2mr_input"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L749-L782"
  - pin: "PIN-R1-net-wallet"
    path: "crates/shrincs/src/lib.rs"
    blob: "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
    lines: "288-301"
    symbol: "SignatureKind"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs#L288-L301"
  - pin: "PIN-R1-net-wallet"
    path: "src/shrincs/sighash.rs"
    blob: "7ae0056f1f21b005f37f6477382342f3b8c001c3"
    lines: "49-83"
    symbol: "mux_sighash"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs#L49-L83"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "312-316"
    symbol: "Isn't statefulness unsafe?"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L312-L316"
links:
  - type: "about"
    target: "PIN-R1-net-wallet"
  - type: "about"
    target: "COD-net-wallet-p2mr-witness"
finding_type: "docs"
claim: "At PIN-R1-net-wallet (bdk-dev 88a2202a), the doc comment on P2mrSpend::shrincs_signatures (src/p2mr/mod.rs L679-683) says a stateful signature reveals its one-time key's position, and that seeing the same position twice for one key in different transactions means its state was reused. verify_p2mr_input (L749-782) fills that field with (public key, SignatureKind) and nothing else, without the signature message. The claim fails for every 0xc2 sighash type except SIGHASH_ALL. mux_sighash (src/shrincs/sighash.rs L49-83) is the BIP 341 message with key_version patched in, and the node's 0xc2 rules allow 0x02, 0x03, 0x81, 0x82 and 0x83. Under SIGHASH_NONE (0x02) the message leaves out the outputs. Under NONE|ANYONECANPAY (0x82) it also leaves out the other inputs, and under SINGLE|ANYONECANPAY (0x83) it leaves out all but the input's own output. So two transactions with different txids can share one signature message, and a witness taken from one is valid in the other unchanged. Anyone can do that: the outputs of a 0x82 spend are not signed. verify_p2mr_input then reports the same key and the same Stateful { leaf_height, leaf_index } for both transactions, although the signer made one signature with one counter. The crate's own SignatureKind doc (crates/shrincs/src/lib.rs L293-294) states the right test, two signatures on different messages at one position, and R1 (SHRINCS.md L314-315) defines the hazard as a counter reused under one key. Neither can be checked from P2mrSpend."
targets: ["PIN-R1-net-wallet", "COD-net-wallet-p2mr-witness", "PIN-R1-bip"]
claimed_severity: "informational"
severity_argument: "Informational: the wording is wrong, but no signature, key or coin is put at risk. The effect is a false alarm. A monitor that follows the documented test would report state reuse for a key whose counter was used once, and might retire the key or sweep its coins. It does not hide real reuse. Two signatures on different messages at one position still show up as one position in two transactions."
assumptions:
  - "The spend uses a 0xc2 sighash type other than SIGHASH_ALL (the PSBT input's sighash_type, which sign_pqc honours through psbt_sighash_type)."
  - "An observer applies the documented test across transactions it has seen, for example from the mempool or after a replacement, of which at most one confirms."
evidence: "Reading, plus one script I wrote (evidence/sigmsg_check.py, standard library only). It builds the BIP 341 message with ext_flag 1 and key_version 0x01, the same layout mux_sighash produces, for one P2MR input in three transactions with different txids. A has one input and one output. B keeps that input at index 0 and output 0 and adds an input and an output. C has the same input and a different output. Output (evidence/sigmsg_output.txt): the messages match for A and B under 0x82 and 0x83, for A and C under 0x02 and 0x82, and never under 0x01. A signature valid in A is therefore valid in B or C. verify_p2mr_input reports the same SignatureKind for both, because it is decoded from the SHRINCS bytes alone (check_signature L557-566). Suggested fix: reword the comment to say two different signature messages at one position, and add the message (or the signature bytes) to P2mrSpend, or warn that identical signature bytes in two transactions are not reuse."
finder_confidence: 0.9
prior_art: "Searched findings, graveyard, leads and coverage for P2mrSpend, shrincs_signatures, verify_p2mr_input, ANYONECANPAY and 'same position'. GRV-000001 says a node cannot detect counter reuse but an observer can; it does not discuss sighash types. GRV-000100 covers cross-key-type replay, not this. COD-net-wallet-p2mr-witness lists the code without this claim. No existing record covers it."
task: "TASK-000415"
lease: "LSE-001644"
---

# P2mrSpend's state-reuse test gives false positives under non-ALL sighash types

## The claim in the code

`P2mrSpend` (bdk-dev `src/p2mr/mod.rs` L670-684) is what `verify_p2mr_input` returns. Its `shrincs_signatures` field
lists, for each SHRINCS key that signed, the key and the `SignatureKind`. For a stateful signature that is the leaf
height and index of the one-time key. The field's doc comment says, in short, that a stateful signature reveals
its one-time key's position, and that seeing the same position twice for one key in different transactions means
the state was reused.

The crate-level `SignatureKind` doc (`crates/shrincs/src/lib.rs` L293-294) states the property correctly. Reuse
means two stateful signatures by one key at one position **on different messages**. The `P2mrSpend` comment
replaces "different messages" with "different transactions". Those are the same only under `SIGHASH_ALL`.

## Why different transactions can share a message

`mux_sighash` (`src/shrincs/sighash.rs` L49-83) builds the BIP 341 signature message through rust-bitcoin's
`taproot_encode_signing_data_to` and overwrites the `key_version` byte. The node does the same in
`SignatureHashSchnorr` with `key_version`. So which parts of the transaction a 0xc2 signature commits to is fixed
by BIP 341:

| Hash type | Commits to other inputs | Commits to outputs |
|---|---|---|
| `0x01` ALL | yes | all |
| `0x02` NONE | yes | none |
| `0x03` SINGLE | yes | the one at the input's index |
| `0x81` ALL\|ACP | no | all |
| `0x82` NONE\|ACP | no | none |
| `0x83` SINGLE\|ACP | no | the one at the input's index |

`doc/p2mr-pqc.md` on the node allows all six in 0xc2. `sign_pqc` signs with the PSBT input's `sighash_type`
(through `psbt_sighash_type`), mapping only `SIGHASH_DEFAULT` to `SIGHASH_ALL`.

Under `0x02`, `0x82` and `0x83`, transactions that differ in parts the message does not cover have different txids
but the same message. For `0x82` nobody needs the signer: the outputs are not signed, so anyone who sees the spend
can move its witness into a transaction paying elsewhere. That is what NONE means. Only one of the two can
confirm, since they spend the same outpoint, but both can be seen.

## Reproduction

`evidence/sigmsg_check.py` is a script I wrote with the standard library only. It computes the BIP 341 message
(ext_flag 1, no annex, `key_version` `0x01`, `codesep_pos` `0xFFFFFFFF`) for input 0 of three transactions:

- **A**: our input, one output.
- **B**: our input at index 0 with the same output 0, plus another input and another output.
- **C**: our input, a different output.

Output (`evidence/sigmsg_output.txt`), three distinct txids, then:

```text
type  A==B  A==C
0x01  False False
0x02  False True
0x03  False False
0x81  False False
0x82  True  True
0x83  True  False
```

A SHRINCS signature valid in A is therefore valid, unchanged, in B (types `0x82`, `0x83`) or C (`0x02`, `0x82`).
`verify_p2mr_input` decodes `SignatureKind` from the SHRINCS bytes alone (`check_signature` L557-566), so it reports
the same key and the same `Stateful { leaf_height, leaf_index }` for both transactions. By the documented test that
is state reuse. In fact the signer used one counter once.

## Why it matters, and why only a little

R1 defines the hazard as a state counter reused under one key pair (`SHRINCS.md` L314-315). Identical signature
bytes reappearing reveal nothing new about the one-time key. The documented test therefore raises false alarms:

- A monitor that follows it would flag such a key as compromised.
- A wallet acting on the alarm might retire the key or sweep its coins.

It cannot miss real reuse. Two signatures on different messages at one position still show the same position in
two transactions.

`P2mrSpend` carries no signature message and no signature bytes, so a caller cannot apply the correct test from it.

## Suggested fix

1. Reword the comment to "on two different signature messages" (or "with different signature bytes").
2. Add the signature message, or the SHRINCS signature bytes, to `P2mrSpend` so callers can tell the cases apart.
3. Alternatively, note that under `SIGHASH_NONE`, `SINGLE` or `ANYONECANPAY` one signature can appear in several
   transactions.

## Scope

- Documentation of a wallet library (`bdk-dev`), which is not first party. It is reported here only.
- Live-network testing: not-applicable: no network used. No upstream code was executed.
