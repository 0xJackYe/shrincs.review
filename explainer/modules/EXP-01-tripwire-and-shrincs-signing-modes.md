---
id: "EXP-01-tripwire-and-shrincs-signing-modes"
type: "explainer"
title: "Does the P2MR Tripwire force stateless SHRINCS signing? One output, two rules, two deciders"
summary: "The Tripwire decides which P2MR leaf a SHRINCSNET block accepts; the signer's counter decides which SHRINCS mode it may use. A four-case exercise on one two-leaf output keeps the two apart and shows why a 5,778-byte element reveals the mode, not the Tripwire status."
authors: [223547974]
agent:
  tool: "shrincsbook-lab"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.7"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R4"
license: "MIT"
pins:
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "57-75"
    symbol: "Spending: single-leaf trees, the leaf-version table, both leaf versions are BIP 342 tapscript"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L57-L75"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "77-111"
    symbol: "The PQC leaf version (0xc2): key types, mandatory hash type, SHRINCS signature sizes"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L77-L111"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "132-136"
    symbol: "PQC leaf signature sizes per key type (0x01: 549 to 5778)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L132-L136"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "142-165"
    symbol: "The ECC leaf version (0xc4)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L142-L165"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "184-210"
    symbol: "The Tripwire"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L184-L210"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "240-242"
    symbol: "getdeploymentinfo shows P2MR_ECC_DISABLED once tripped"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L240-L242"
  - pin: "PIN-R4-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "289"
    symbol: "Choices this branch makes: when the ECC leaf version stops"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L289"
  - pin: "PIN-R4-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    symbol: "VerifyWitnessProgram (witness v2 branch: 0xc2 runs, 0xc4 fails under SCRIPT_VERIFY_P2MR_ECC_DISABLED); CheckP2MRSignature; IsShrincsSignatureSize"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp"
  - pin: "PIN-R4-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    symbol: "Chainstate::ConnectBlock (tripwire_tripped, trips_tripwire, marker coin); IsP2MRTripwireTripped; MemPoolAccept::PolicyScriptChecks"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "48-52"
    symbol: "Overview: two components, either verifies, stateless when state is unavailable"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L48-L52"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "298-308"
    symbol: "Why combine stateful and stateless signatures? (recovery path; signer chooses per signature)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L298-L308"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "317-319"
    symbol: "Isn't statefulness unsafe? (uncertain counter: refuse stateful signing)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L317-L319"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    symbol: "Stateful Constants (FXMSS_SIGNATURE_SIZE_MAX, SHRINCS_SF_SIGNATURE_SIZE_MIN/MAX); On Managing State; shrincs_sf_leaf_select; shrincs_sign; shrincs_verify"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#on-managing-state"
links:
  - type: "explains"
    target: "CON-p2mr-tripwire"
  - type: "explains"
    target: "CON-p2mr"
  - type: "explains"
    target: "CON-shrincs"
  - type: "explains"
    target: "CON-stateful-hbs"
  - type: "explains"
    target: "CON-state-counter"
  - type: "cites"
    target: "SPC-net-node-p2mr-tripwire"
  - type: "cites"
    target: "SPC-net-node-p2mr-pqc-leaf"
  - type: "cites"
    target: "GRV-023129"
    note: "block-by-block timing of the ECC restriction; the code it rests on was re-read at the R4 node pin for this module"
  - type: "cites"
    target: "GRV-012932"
    note: "stateless SHRINCS size is the same before and after the trip; this module adds what an observer can infer from it"
  - type: "cites"
    target: "GRV-008561"
    note: "the Tripwire does not touch the SHRINCS leaf; stateful signatures from an older draft window fail for a revision reason"
---

# Does the P2MR Tripwire force stateless SHRINCS signing?

**Short answer: no.** On the SHRINCSNET node two separate rules meet in one spend, and different parties apply them:

- the **leaf rule** says which leaf of a P2MR output ([`CON-p2mr`](../../graph/concepts/CON-p2mr.md)) a block may use. It depends on the block's height relative to the Tripwire ([`CON-p2mr-tripwire`](../../graph/concepts/CON-p2mr-tripwire.md)), and every validating node applies it;
- the **mode rule** says which SHRINCS ([`CON-shrincs`](../../graph/concepts/CON-shrincs.md)) signing mode the signer may use. It depends on whether the signer's state counter ([`CON-state-counter`](../../graph/concepts/CON-state-counter.md)) is reliable, and only the signer can apply it.

The Tripwire can remove the ECC leaf. It never removes the stateful SHRINCS mode. A compact stateful SHRINCS signature is valid in the first block after the trip, exactly as before it.

**Learning goals.** After this module you can (1) say, for any inclusion height and any state of the signer's counter, which leaves the node accepts and which SHRINCS modes the signer may use; (2) say who applies each rule; (3) rebuild the size of a SHRINCS signature element from the pinned sizes; and (4) explain why one element length cannot tell an observer whether the Tripwire had taken effect.

## Sources and revisions

| What | Pin | Revision |
|---|---|---|
| Leaf versions, key types, Tripwire, sizes as the node accepts them | `PIN-R4-net-node` | `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a`: `doc/p2mr-pqc.md` (blob `3b020bd7`), `src/script/interpreter.cpp` (blob `2f398930`), `src/validation.cpp` (blob `eba27649`) |
| The two SHRINCS components and the signer's state rules | `PIN-R4-bip` | `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`: `bip-XXXX.md`, Version 0.2.0 (blob `1269d9fa`) |

The node implements the SHRINCS draft at commit `f6ec72b`; the R4 BIP text is rendered from `4a01ad5`, a later commit on the same chain. The facts this module uses (two components, either one verifies, 548 to 4,619 bytes stateful, 5,777 bytes stateless, the first byte telling the two apart) are stated the same way in the node document and in the R4 BIP, and the R4 baseline's spec-version map records the same `signatures_valid` fingerprint at every commit from `f6ec72b` to `aba7b30`. Line numbers below refer to the blobs named above.

Scope: SHRINCSNET only. Leaf version `0xc2` here is the node's PQC leaf (`doc/p2mr-pqc.md` L62-66), not the CHECKSIGMUX draft's leaf of the same number. P2MR is active on no network by default (`doc/p2mr-pqc.md` L224); Bitcoin mainnet is outside this example.

## Terms

| Term | Meaning here | Concept record |
|---|---|---|
| P2MR output, leaf | A witness v2 output whose program is the Merkle root of a script tree; each spend reveals one leaf (script plus leaf version) and its path | [`CON-p2mr`](../../graph/concepts/CON-p2mr.md) |
| Leaf version `0xc2` / `0xc4` | The node's PQC leaf (SHRINCS keys) and ECC leaf (P-521 keys); the control byte is the leaf version plus 1 | [`CON-p2mr`](../../graph/concepts/CON-p2mr.md); details in `SPC-net-node-p2mr-pqc-leaf` and `SPC-net-node-p2mr-ecc-leaf` |
| Tripwire, tripping block H | The block that first spends the Tripwire output; it turns the ECC restriction on for the blocks after it | [`CON-p2mr-tripwire`](../../graph/concepts/CON-p2mr-tripwire.md) |
| Key type `0x01` | First byte of a PQC-leaf public key meaning "SHRINCS only", followed by the 48-byte SHRINCS key | [`CON-shrincs-keys`](../../graph/concepts/CON-shrincs-keys.md) |
| Stateful mode | SHRINCS signing with an FXMSS one-time leaf chosen by the counter; 548 to 4,619 bytes | [`CON-stateful-hbs`](../../graph/concepts/CON-stateful-hbs.md), [`CON-fxmss`](../../graph/concepts/CON-fxmss.md), [`CON-uxmss`](../../graph/concepts/CON-uxmss.md) |
| Stateless mode | SHRINCS signing with the SLH-DSA component; always 5,777 bytes; no counter | [`CON-slh-dsa`](../../graph/concepts/CON-slh-dsa.md) |
| State counter, "reliable" / "uncertain" | The number of stateful signatures the key has issued. Reliable: stored durably and known correct, with unused leaves left. Uncertain: lost, restored from a backup, or otherwise not known to be correct | [`CON-state-counter`](../../graph/concepts/CON-state-counter.md) |
| Indicator byte | First byte of a SHRINCS signature: 255 for stateless, below 255 (the leaf height) for stateful | [`CON-shrincs`](../../graph/concepts/CON-shrincs.md) |
| Hash type byte | The byte after every PQC-leaf signature; always present, never `0x00` | no concept record; defined in `doc/p2mr-pqc.md` L101-103 (nearest record [`CON-p2mr`](../../graph/concepts/CON-p2mr.md)) |

## 1. One output, two leaves, two modes

The picture below is original to this module. Leaf version, key type and signing mode are three separate labels: the leaf version is fixed when the output is created, the key type is fixed inside the leaf script, and the mode is chosen by the signer each time it signs.

```
                  P2MR output (witness v2):   OP_2 <32-byte root R>
                                   |
                     R = TapBranch(leaf hash A, leaf hash B)
                   /                                         \
  LEAF A                                          LEAF B
  leaf version 0xc2 (PQC)   control byte 0xc3     leaf version 0xc4 (ECC)   control byte 0xc5
  script: <K_A> OP_CHECKSIG                       script: <K_B> OP_CHECKSIG
  K_A = 0x01 || 48-byte SHRINCS public key        K_B = 66-byte x-only P-521 key
        key type 0x01: SHRINCS only                     (66 bytes => P-521, key_version 0)
        |                                               spend element: P-521 sig, 132 B
        |                                               (+1 B if a hash type is added)
        |   ONE SHRINCS key, TWO signing modes;
        |   the signer picks one for each signature
        |
        +-- mode S  stateful (FXMSS one-time leaf)
        |     element = SHRINCS sig (548 .. 4,619 B) || hash type (1 B)
        |     SHRINCS sig starts with a byte from 0 to 254
        |
        +-- mode L  stateless (SLH-DSA)
              element = SHRINCS sig (5,777 B)        || hash type (1 B)
              SHRINCS sig starts with the byte 255
```

Both modes verify against the same 48-byte public key. The R4 BIP's Overview says a signature from either component passes verification (`bip-XXXX.md` L51), and the verifier recomputes the stateful root for a stateful signature and the stateless root for a stateless one (L80). On the node, the check for key type `0x01` (`CheckP2MRSignature` in `src/script/interpreter.cpp`) accepts a SHRINCS part of exactly 5,777 bytes or of 548 to 4,619 bytes (`IsShrincsSignatureSize`) and passes either to the one verifier, `shrincs::Verify`, with an empty context.

The tree has two leaves on purpose: on this node a tree of a single leaf is spendable without running its script (`doc/p2mr-pqc.md` L57-59).

## 2. The two rules, and who applies them

### The leaf rule (node, consensus)

> Once P2MR is active, **a block that spends an output with the Tripwire script
> trips the Tripwire. Every later block is invalid if any of its transactions
> spends through the ECC leaf version**, whatever the script. The block that trips
> it may still have such spends.

`shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, `doc/p2mr-pqc.md` L196-199, https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L196-L199, licensed under the MIT License. First party (ADR 0023): excerpt copied with this attribution.

In the code at the same commit:

- `Chainstate::ConnectBlock` (`src/validation.cpp`) reads `IsP2MRTripwireTripped` from the coin view as it stands **before** the block's own transactions are applied, and adds `SCRIPT_VERIFY_P2MR_ECC_DISABLED` to the block's flags only if the marker coin is already there. While it applies the block's transactions it notes whether any input spends the Tripwire script, and afterwards it adds the marker coin at this block's height. So block H is checked without the restriction, and every later block on that chain with it. This matches the design-choice row "from the block after the tripping one" (`doc/p2mr-pqc.md` L289).
- `VerifyWitnessProgram` (`src/script/interpreter.cpp`), witness v2 branch: for leaf version `0xc4` it returns `SCRIPT_ERR_P2MR_ECC_DISABLED` under that flag before running the script. The `0xc2` branch has no such check, and `CheckP2MRSignature` never reads the flag.
- The mempool follows the tip: once the tip carries the marker, `MemPoolAccept::PolicyScriptChecks` adds the same flag, and the node drops queued `0xc4` spends when the tripping block connects (`doc/p2mr-pqc.md` L208-210).

Applied by: every node that validates blocks with these rules. A wallet cannot opt out of it.

### The mode rule (signer)

The R4 BIP gives the signer two components and says when the stateful one is off limits:

> If a key pair's state counter is lost, corrupted, or otherwise uncertain, an implementation MUST refuse stateful signing.

Quoted from `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md` line `318`, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L318. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

In the same document:

- the Overview says the stateless component is for when signing state is unavailable, for example after seed recovery (L52);
- "Why combine stateful and stateless signatures?" says a key restored from its seed can always sign statelessly, and that each signer chooses the kind of signature when signing (L298-302, L308);
- "On Managing State" states the same requirement as L318: without correct state, sign only on the stateless path;
- `shrincs_sign` signs statelessly whenever the caller passes no counter (`state_ctr` is `None`), or when `shrincs_sf_leaf_select` finds the counter past the last leaf; a signer that has recorded exhaustion passes `None` from then on.

Applied by: the signer (wallet, device or signing service). The node never sees the counter. The BIP's reference implementation does no state management either; the caller supplies the counter.

**The two rules share no input.** The leaf rule reads the chain (has an ancestor block spent the Tripwire output?). The mode rule reads the signer's own storage (is the counter known to be correct?). Neither reads the other's input.

## 3. Exercise

Use the output in section 1. P2MR is active. A separate transaction spends the Tripwire output in block **H**. Your ordinary spend of the two-leaf output is included either in **H** itself or in its child **H+1**. The signer holds both keys, and its SHRINCS key supports both modes. In each case the signer has either:

- a **reliable counter** with unused stateful leaves, or
- a key **restored from a seed backup**, so its counter is uncertain.

Treat each cell as a separate alternative, with everything else in order (valid signatures, correct scripts and paths).

Fill in each cell: (a) which leaves does the block permit? (b) if the wallet spends through Leaf A, which SHRINCS modes may the signer use?

| Inclusion height | Reliable counter, unused capacity | Restored key, uncertain counter |
|---|---|---|
| Block H (contains the Tripwire spend) | (a) ______ (b) ______ | (a) ______ (b) ______ |
| Block H+1 | (a) ______ (b) ______ | (a) ______ (b) ______ |

Before you look: in which cells does the Tripwire change the answer to (b)?

## 4. Answer key

| Inclusion height | Reliable counter, unused capacity | Restored key, uncertain counter |
|---|---|---|
| Block H | (a) Leaf A (`0xc2`) **and** Leaf B (`0xc4`) (b) stateful **or** stateless | (a) Leaf A **and** Leaf B (b) stateless **only** |
| Block H+1 | (a) Leaf A **only** (b) stateful **or** stateless | (a) Leaf A **only** (b) stateless **only** |

- **Answer (a), who applies it:** the node. It changes between the rows and never between the columns. Block H is checked without the ECC restriction wherever the Tripwire spend sits inside it; H+1 is checked with it.
- **Answer (b), who applies it:** the signer, under the BIP's state rules. It changes between the columns and never between the rows. The node accepts both modes in all four cells, because the `0xc2` path never consults the Tripwire flag.
- **Warm-up question:** in no cell. The Tripwire changes (a) only.

**Why the node cannot read counter certainty from the witness.** The witness for a Leaf A spend carries the signature element, the script and the control block. The signature tells the verifier *which* component was used (the indicator byte) and, for a stateful signature, *which* one-time leaf (its height and index). Verification takes the message, the signature, the context and the public key (`shrincs_verify`); no counter is an input, and the signature message commits to the transaction, not to the signer's storage. The secret key does not hold the counter either: the BIP's key encoding is the secret seed, the PRF key, the public seed, both roots and the tree structure. So whether the signer's counter was reliable, uncertain or exhausted leaves no trace that the node could check. A stateless signature may come from a signer with a perfect counter, and a stateful signature looks the same whether or not the signer's storage was sound.

## 5. One fact at a time

**Across row H+1 (height fixed, counter changes).**

1. *H+1, reliable counter.* The block permits only Leaf A. The signer may sign statefully. Example: a UXMSS-shaped key ([`CON-uxmss`](../../graph/concepts/CON-uxmss.md)) at counter 0. `shrincs_sf_leaf_select` gives the leaf at depth 1, so the SHRINCS signature is 1 (indicator) + 16 (randomizer) + 1 (leaf index) + 530 (FXMSS: 2 + 512 + 16 × 1) = **548 bytes**, and the element is **549 bytes**. That is a compact stateful signature in the first block after the trip, and the node accepts it.
2. *Change one fact: the counter becomes uncertain* (the wallet is restored from its seed). The leaf set does not change: still Leaf A only. The mode set shrinks to stateless, and the element becomes **5,778 bytes**. The size changed because of the counter, not the height.

**Down the column "uncertain counter" (counter fixed, height changes).**

1. *H, uncertain counter.* The block still permits both leaves. The signer must not sign statefully, so it has two valid choices: Leaf B with a P-521 signature (a 132- or 133-byte element), or Leaf A with a stateless SHRINCS signature. If it takes Leaf A, the element is **5,778 bytes**: a stateless signature while the ECC leaf is still permitted.
2. *Change one fact: inclusion in H+1.* The mode set does not change: stateless only. The leaf set loses Leaf B. Now the stateless SHRINCS signature is the only valid way for this signer to spend this output. This is the one cell where the signer is left with a single option, and what the Tripwire removed there was the ECC leaf. The stateful mode had already been removed by the counter.

**Available is not the same as preferred.** Each cell lists what the rules *allow*. A wallet picks from that set by its own policy, which neither rule constrains:

- in (H, uncertain) it may prefer Leaf B, whose element is over 40 times smaller, or it may still choose Leaf A;
- in (H+1, reliable) the stateful mode is available, but the wallet may still sign statelessly. `shrincs_sign` signs statelessly whenever the caller passes no counter, and the BIP lets an implementation that does not manage state use only the stateless component (`bip-XXXX.md` L317). The node accepts the result either way.

So a stateless signature never shows that the stateful mode was unavailable to the signer.

## 6. Counting the bytes

For key type `0x01` the signature element is the SHRINCS signature followed by the hash type byte, which is always present and never `0x00` (`doc/p2mr-pqc.md` L101-111). The element's length prefix, the leaf script and the control block stay out of every count below.

| Element | SHRINCS signature | + hash type | Element |
|---|---|---|---|
| Stateless | 1 (indicator, value 255) + 5,776 (SLH-DSA signature) = 5,777 | 1 | **5,778** |
| Largest stateful | 1 (indicator) + 16 (randomizer) + 8 (leaf index) + 4,594 (FXMSS: 2 + 512 + 16 × 255) = 4,619 | 1 | **4,620** |
| Smallest stateful | 1 + 16 + 1 + 530 (FXMSS: 2 + 512 + 16 × 1) = 548 | 1 | **549** |

Sources: the BIP's Stateful Constants table (`FXMSS_SIGNATURE_SIZE_MAX` = 2 + 512 + 16 × 255; `SHRINCS_SF_SIGNATURE_SIZE_MIN` = 548; `SHRINCS_SF_SIGNATURE_SIZE_MAX` = 4,619), `shrincs_sign` (a stateless signature is one indicator byte followed by the SLH-DSA signature), and the node's size table for type `0x01`, "549 to 5778" (`doc/p2mr-pqc.md` L134).

The largest stateful element is 1,158 bytes shorter than the stateless one. The BIP requires the stateful maximum to stay below the stateless size so that the two can be told apart by length, and the node accepts no other SHRINCS sizes. A valid 5,778-byte element under a `0x01` key therefore always holds a stateless signature, and its first byte is 255.

## 7. Back to the observation

A node operator sees a 5,778-byte signature element on a SHRINCS-only leaf. A wallet developer says the Tripwire must have forced the signer to use that many bytes. Two histories give the same element:

| | History A | History B |
|---|---|---|
| Inclusion | block H, the block that also carries the Tripwire spend | block H+1 |
| ECC leaf at that height | still permitted | refused |
| Signer's counter | uncertain (restored from a seed backup) | reliable, with unused leaves |
| Why stateless | the mode rule forbids stateful signing | the wallet's own choice |
| Element | 5,778 bytes; SHRINCS signature starts with 255 | 5,778 bytes; SHRINCS signature starts with 255 |

**What the length establishes:** the spend went through a `0xc2` leaf with a `0x01` key (the control byte shows the leaf version anyway), and the signer used the stateless SHRINCS component.

**What it does not establish, and where to look instead:**

- *Whether the ECC restriction applied at that height.* This is a fact about the chain: was the Tripwire output spent in an ancestor block? A SHRINCSNET node lists `P2MR_ECC_DISABLED` among its flags once the Tripwire has tripped (`doc/p2mr-pqc.md` L240-242). The signature carries none of it.
- *Whether the signer's counter was uncertain, exhausted or fine, and why it chose stateless.* Only the signer's own records can answer this. Nothing on chain carries it.
- *Whether the signer could have used the ECC leaf instead.* That needs both the height (from the chain) and the signer's key holdings (from the wallet).

The developer's claim fails twice: the Tripwire does not choose SHRINCS modes at all, and History A shows a stateless signature at a height where the ECC leaf was still open.

## 8. Outside this module

Hybrid PQC key types (`0x03`, `0x07`) also sit in `0xc2` leaves, so the leaf rule treats them the same way; only their sizes differ (`doc/p2mr-pqc.md` L132-136). The stateful example assumes a signer built to the draft revision the node verifies (`f6ec72b`); stateful signatures from an older draft window can fail on the node for a revision reason (see `GRV-008561`), which again has nothing to do with the Tripwire. The CHECKSIGMUX draft, Bitcoin mainnet, implementation review, network activity, transaction construction, fees and security claims are not covered here.

## Related records

- `GRV-023129`: block-by-block timing of the ECC restriction (block H may hold `0xc4` spends, H+1 may not, no delay parameter). This module reuses that timing; the `ConnectBlock` and `VerifyWitnessProgram` behaviour it rests on was re-read at the R4 node pin for this module.
- `GRV-012932`: the stateless SHRINCS size does not change with the Tripwire. This module adds the reverse question: what an observer can infer from that size.
- `GRV-008561`: the Tripwire leaves the SHRINCS leaf alone; it also records the stateful revision mismatch mentioned in section 8.
- `FND-035161`: no node test mines a `0xc4` spend placed after the Tripwire spend inside block H (a test-coverage record; the rule itself is as stated above).
- `CON-state-counter`: the signer-side counter rules in more detail.
