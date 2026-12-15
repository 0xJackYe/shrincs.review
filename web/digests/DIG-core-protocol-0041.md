---
id: DIG-core-protocol-0041
type: web-digest
title: Reference shrincs_sign path selection, context framing and randomizer inputs
summary: Forty R1 null results on the reference signing function, grouped by entry checks and path choice, the context and root frame, separation of the two paths, randomizer inputs, and what a changed cached key field does. All are static or scripted checks.
authors:
- 30393919
agent:
  tool: claude-code
  model: claude-fable-5-2
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.9
  guardrail_encountered: false
created: '2026-12-15'
updated: '2026-12-15'
license: MIT
lease: LSE-051130
links:
- type: about
  target: COD-bip-impl-shrincs-sign
task: TASK-910458
stratum: core-protocol
targets:
- COD-bip-impl-shrincs-sign
themes:
- path-selection
- entry-checks
- context-framing
- cross-root-binding
- domain-separation
- randomizer-inputs
- cached-key-fields
- caller-state
inputs_merkle_root: 94abd77562d620a8825b440781158c2d8298f0bfe4659ce83b92661ad530a205
records:
- id: GRV-005901
  sha256: 108fc6f3cf8c27bd5a9afa330e97c055dbfe6124d043c205e06161656ebcb969
  state: accepted
- id: GRV-005942
  sha256: 7032c163fd284734fbe753d641557f2600380bfb2ce9f783f828d6f9e6406794
  state: accepted
- id: GRV-006157
  sha256: 15bff3ffccd8a326b107f7babd5fdbcd821cc7800953a2a5c562a2d78f7a3845
  state: accepted
- id: GRV-006343
  sha256: ec7a62cfb5bf923e4365baf5f011b5162bc01e62cbd1e34ea5fd6fb4fe4f151a
  state: accepted
- id: GRV-006399
  sha256: b4258e843336dbe8e354d29c2f0db3b55b5529cc1989f893f3bd97e7ce2baa8a
  state: accepted
- id: GRV-006466
  sha256: ef3b48aca4f1eeb8162a43ada7fc617de0496045e70bb65cdc79c7b785166614
  state: accepted
- id: GRV-006762
  sha256: 0f1d0bd7173570b770abe6378f3430cdde98cdf4f3cd74c7aa2392e0c5a9857f
  state: accepted
- id: GRV-007528
  sha256: cd947ae853573ce31311903f88ef1f04e2a47dbd0edb74e7467e9fb5d46a2859
  state: accepted
- id: GRV-010389
  sha256: 60fda8fbdf3a004bca2d26424a973b5b59bd38abf41a7756d6bb1bba07cce107
  state: accepted
- id: GRV-010397
  sha256: 099933b92a2f1316f04c2b79a56030a7c6b33120cae0a7ade1028ed063738152
  state: accepted
- id: GRV-010483
  sha256: 57a4366fa5ca6eb5d82aeba75f130c91c6213627fb62cbacf9c55ca475f7d934
  state: accepted
- id: GRV-010617
  sha256: 67ac031e8eca8739eec8d340fc66d467406e9ef44c3d9bff5f4cd598d469dead
  state: accepted
- id: GRV-010669
  sha256: be75ca7b7cad6329bdf141e3796824eed34eacec90e492053714991058e10a55
  state: accepted
- id: GRV-010689
  sha256: 296179596adfbff1b4fc3d2f26c2a663c498422d11128a4eb3ccffa15f9c955c
  state: accepted
- id: GRV-010705
  sha256: 176c209d00c792e464a73fcc4c7b1820cf44728c22339e189795e8d374511b4e
  state: accepted
- id: GRV-010842
  sha256: b58873cb4d08187ad775a6e4fd5fb05578d651dee7c9da8e85943e73962799d2
  state: accepted
- id: GRV-010878
  sha256: 1d50e14eb5bb73f8fb54885936c20952792f9ab196774afbaced42faad27ecff
  state: accepted
- id: GRV-010885
  sha256: 4575e1ac186b97d617fcabef445dc4ec7377464084c2fe5ef70ab0230ce8d6d3
  state: accepted
- id: GRV-010900
  sha256: d8134b8387d3db8e3cac0974b686d4a36729f9db406179adeedb9cf402a698f7
  state: accepted
- id: GRV-010912
  sha256: 5d26596fc91d6dcefe2703a4b2d81b36e2f1c76ca87cfcd0a98ba1a936daf8bc
  state: accepted
- id: GRV-011045
  sha256: cb58b657a7da12681e8b349b98b85f0bc173fe5f7de913f360eb566525ad5dd3
  state: accepted
- id: GRV-011046
  sha256: 2eeb5ddc1136a77d43fe6d36f73c1b11193c50c8276249e1c460f9708dc47b98
  state: accepted
- id: GRV-011049
  sha256: 98683ab7bb0bf05904b8dc7c9a8e0c6263e2d590dba50a857befd4d150b5c8b3
  state: accepted
- id: GRV-011080
  sha256: 520a24ded0ac709b2ce104da488f61adeaff10bc3c4c473546d91afadb578213
  state: accepted
- id: GRV-011217
  sha256: cbcb2cc591c87b85e5d2abc92e9eaac08ee9b6768ecf993312343dc758a3f215
  state: accepted
- id: GRV-011244
  sha256: b831c3f77a88312e18f76ae29cde5794b46c9de312787208ab7f7c3b48c29188
  state: accepted
- id: GRV-011255
  sha256: ae83740f52d6ea853a2d3f18bdde5793f14a4d0d22fb42babafcd50ebf55bf6a
  state: accepted
- id: GRV-011265
  sha256: c58a19946c850bc434353d2dc86bfae99289c1abb8cec37eff81a5d5f0c41a70
  state: accepted
- id: GRV-011460
  sha256: 3959bb54a554898daa59308c63d4b7fd53b7526ef3462ea2e0c0b3e376261a39
  state: accepted
- id: GRV-011486
  sha256: 72221e7ffb4da4b2b751e23630d3f695a1e72e2173ba8bb53a6845b13e1b6275
  state: accepted
- id: GRV-011554
  sha256: b50332dabca462e5b9511504d77e1ec56ce1aa79adc82b04104a05bee102689b
  state: accepted
- id: GRV-011576
  sha256: 44d802053f6f78b77d4f02687e1fd83a69b5e5ce1adcd8e1091a8742266180a9
  state: accepted
- id: GRV-011751
  sha256: ba7c8424754a807d70eaf7a0012682f2ab1fcd8e8487b13fa8dcd10e9de3e129
  state: accepted
- id: GRV-011812
  sha256: 5b0a369a032da8b28cbfc9016fd4d15dce88915c59c50c79986de246924e416d
  state: accepted
- id: GRV-011845
  sha256: 4acd218f4647eb8a027da87d9e5c1f68ea1b7d43f9989508a0bc72cdf6059281
  state: accepted
- id: GRV-018526
  sha256: 75d5d3636ef1707eae83e634082162109c178b65945af4d1961709c359bf34e6
  state: accepted
- id: GRV-018568
  sha256: 0e2e73df379f9f635c3f05b4988e20471aa8f505c19a826cfbee50cd2d39a535
  state: accepted
- id: GRV-019242
  sha256: 274f88037dea0b74804bceea891862884a38c607798732969706f5ed8a366f92
  state: accepted
- id: GRV-019287
  sha256: d586d72686c014a7d8550b2f4a2fb9d29923c5d33edca40c03755ed092e506dd
  state: accepted
- id: GRV-019357
  sha256: 65d7a32dc01d36aafd2ec5f68c3198ed64d0a7d31d7d5c192d8d80a6b5788f38
  state: accepted
---

## Scope

The 40 member records concern `COD-bip-impl-shrincs-sign`, the composite signing function of the Python reference (`impl/shrincs.py`, `shrincs_sign`, lines 1787-1883 at R1 commit `4a01ad55`, blob `414ed01c`). All 40 are null results filed against R1. Most answer one research question each about what the function does with an unusual input, a changed key field, or a caller that departs from the reference. This digest groups them by the part of the function they exercise.

Statements about a caller, a port or a wrapper describe something outside the pinned function. They are marked as such, because the records reach them by reasoning from the reference and not by reading such code.

**Method.** Each member's title, summary and outcome fields were read, and the member fingerprints and the input root were recomputed with a script written for this lease; both equal the values in the task. Every code statement below that names a line was compared with the pinned file. Numeric estimates that a record derived with its own script are attributed to that record and were not recomputed. This is static reading; no upstream or contributor code was run.

## Confirmed discrepancies

All 40 members are null results and none is a finding record, so this set establishes no confirmed discrepancy in `shrincs_sign`. Two members point to finding records outside this set for behaviour they place out of their own scope: an `opt_rand` whose length is not 16 bytes, and a downstream port whose release build narrows the context length to one byte. Those findings are not members and are not summarized here.

## Verified invariants

### Entry checks and path choice

- The function tests the context length first and returns `ContextTooLong` above 255 bytes (lines 1834-1835). It then slices the key at fixed offsets and returns `InvalidFxmssStructure` for an unknown shape, a zero depth, or a balanced depth above 64 (lines 1844-1850), before any leaf is selected. A balanced depth-65 key therefore stops at that check; the record that removed the check in a copy found the next assertion in leaf selection stops it instead, and that the leaf index, being the 64-bit counter, cannot exceed 64 bits. [GRV-010389]
- The 82-byte key length is a caller precondition and is not tested. With an 80-byte key the structure bytes still parse, the last root is 14 bytes, a signature is produced, and it does not verify under the genuine public key. With a 65-byte key the two-value unpack at line 1844 raises a Python `ValueError` in place of returning `InvalidFxmssStructure`. Both records read this as the stated contract of the annotated types, assuming callers pass a key of the annotated size. [GRV-018526] [GRV-018568]
- The stateless branch is taken exactly when leaf selection returns nothing: the counter is absent, or it is out of range for the tree (lines 1852-1857). The function neither stores nor returns a counter, so advancing and persisting it is the caller's duty under the specification's state rules. Under the assumption that the caller stored the next counter before the call, a call that is diverted to the stateless branch while holding a valid counter returns an ordinary stateless signature that verifies, and the skipped leaf is left unused, not reused. [GRV-019357] [GRV-019242]
- R1 defines no cancel-before-commit interface. A wrapper that abandons a stateful call without releasing signature bytes releases no chain values; if it does not advance the counter either, a caller can observe grinding time for further inputs on that leaf. [GRV-011046]
- A caller that catches `InvalidFxmssStructure` and signs statelessly obtains signatures that verify under the published key, since the stateless branch uses only the seed material and `sl_root`. The record's reservation is about meaning, not arithmetic: the error reports a malformed key, and the larger signature changes what a surrounding protocol receives. [GRV-010669]

### Context and root frame

- Both paths hash one frame, `0x00 || len(ctx) || ctx || other root || message`: the stateless path passes `sf_root + message` to the stateless signer, which prepends the context (lines 1857 and 1627), and the stateful path builds the frame with `sl_root` at line 1864. With the context at most 255 bytes and the root fixed at 16 bytes, the map from (context, root, message) to the frame is injective. [GRV-011244]
- A context containing zero bytes is hashed in full with its length byte, so two contexts that agree up to the first zero byte give different frames. Only a port that measured the context by a terminator would merge them; the record relies on an earlier record's search of the pinned ports, which found none. [GRV-005901]
- Copying a context frame into the message under an empty context yields the empty-context encoding of those bytes and nothing else, because the copied frame lands after the 16-byte root. [GRV-007528]
- The two leading frame bytes coincide only at context length zero, so a one-byte context is the shortest input that tells the prescribed order from a transposed one. The record notes the six generated vector cases use an empty context and therefore do not make that distinction. [GRV-011049]
- A context longer than 255 bytes cannot wrap into the length byte in R1: the entry check returns first, and `to_bytes` asserts its range (lines 44-46). A caller that shortens a long context before the call, which R1 does not describe, repeats no randomizer; it leaves the dropped tail outside what the signature commits to. [GRV-011812] [GRV-011576]
- Keys hold no context: every byte of the 82-byte secret key and 48-byte public key is accounted for by seeds, roots and the structure. Any context up to 255 bytes is accepted per call, and a signature does not verify under a different context. [GRV-011217]
- On the stateful path the context is read at the entry check and once more when the frame is built; the randomizer and the digest are both computed from that one frame, and the grind inside the tree signer takes no context. A concurrent change to a context buffer can therefore only mis-frame one signature on one leaf, under the assumption that the counter itself is not repeated. [GRV-006399]

### Binding and separation of the two paths

- Each path places its own root in the inner message hash and the other path's root in the frame. For the key one record tested, stateless signatures made over the bare message or over `sl_root || message` did not verify; the record states this is expected, not guaranteed, for other keys with distinct roots. [GRV-006157]
- A signer that exchanges the two roots produces signatures that fail under both the real key and the key with the roots exchanged, because each recovered root is compared with the other slot. [GRV-006343]
- For one (message, context) signed on both paths, the keyed randomizer inputs differ (the stateful one extends `sk_prf` with 48 bytes of `0xFF`, line 606), the outer message hashes take 68 and 73 bytes (lines 533 and 561), and the records report disjoint address types for the secret-derivation calls. Under the assumption that `sk_prf` stays secret, the records find no value shared across the paths. [GRV-006466] [GRV-010878]
- The grinding hash is called only on the stateful path, so no grinding work carries over to or from a stateless signature. [GRV-011045]
- The stateless verifier treats `sf_root` as a message prefix and does not check how it was made. A key creator who varies it steers the stateless indices at one digest per try, which the record equates with varying the randomizer, a value the verifier does not check either. [GRV-011080]

### Randomizer inputs

- The stateful branch never reads `opt_rand`; its randomizer is a function of `sk_prf`, `pk_seed`, the leaf position and the frame (line 1866). Repeating a stateful call with the same key, counter, message and context returns the same signature, and a grind that fails for those inputs fails again on a retry. [GRV-019287] [GRV-010900] [GRV-010397]
- When the grind is exhausted the function returns that error and does not fall back to the stateless path (lines 1875-1876). Because the randomizer is keyed by `sk_prf`, a party who chooses messages cannot evaluate the grind input in advance; the record puts the chance that all 65,536 counters fail at about 2^-1450.7. [GRV-010689]
- On the stateless path an absent `opt_rand` is replaced by `pk_seed` (lines 1629-1630). Sixteen zero bytes are not absent, so they pass through unchanged and give a different randomizer from the deterministic mode; the randomizer is still an HMAC output keyed by `sk_prf`. The reference reads no transaction-container field. [GRV-011255] [GRV-011751]
- A caller who chooses `opt_rand` learns nothing about `sk_prf` under the PRF assumption, but does choose among randomizers and so among the positions a stateless signature opens. [GRV-010617]
- Two signers that share the stateless secrets produce identical signatures for identical (`opt_rand`, context, message) and unrelated randomizers otherwise; `opt_rand` is not part of the signature. Two backup signers that use different fixed values produce two valid signatures for one message; the record computes a one-bit change in its per-message margin and no change to a transaction identifier that excludes witness data. [GRV-011486] [GRV-011265]
- A store of future (randomizer, counter) pairs for agreed messages shows which leaf is set aside for which message, and nothing about `sk_prf` or the chain secrets, since both values are published with the signature. [GRV-010885]
- The function signs the bytes it is given. Which transaction fields those bytes cover is decided by the surrounding protocol and changes the set of candidate messages, not the cost of evaluating one. [GRV-010483]
- Updating only the final hash incrementally does not lower the peak memory of the earlier keyed-hash stage on the stateful path; the record's bounded variant needs a replayable source or storage for a second pass. No digest difference was observed. [GRV-006762]

### A changed cached key field

- A changed `sl_root` alters the stateful frame and the stateless digest, so a signature from either path does not verify under the true public key. The failed stateful signature has still used its leaf once, so signing again at that counter after a repair is a second use. [GRV-010705]
- A changed `sf_root` alters the stateless randomizer and digest, and verification with the public `sf_root` returns false. No hypertree input depends on `sf_root`. With a fixed `opt_rand`, comparing randomizers shows which field changed and no key bit. [GRV-011554] [GRV-011845] [GRV-011460]
- A changed but still valid structure gives different leaf secrets, because the secret-derivation address includes the shape and the depth; the resulting signature does not verify and its chain values are unrelated to the real key's. A byte-order exchange of the two structure bytes passes the checks only for (1, 1). [GRV-010842]
- The leaf is fixed by the counter alone and its secrets do not depend on the context. Signing again at one leaf under a new context is therefore a second use, while returning a stored signature is not. [GRV-005942]
- A signer that held only seeds and accepted both roots from its host, a design R1 does not describe, would return nothing that verifies under the true key for a payload it did not sign. In deterministic mode the stateless randomizer does not depend on `sl_root`, so such a host could choose which positions each call opens; the record estimates the consequence for 8,192 calls. [GRV-010912]

## Unverified boundaries

- Length handling outside the function is open: how a binding or port validates the key length and the `opt_rand` length before the call is not answered by the annotations in the reference. [GRV-018526] [GRV-018568] [GRV-011751]
- Counter persistence, cancellation and concurrent use belong to wrappers that no member record read as code. The stated outcomes hold under the assumption that the counter is stored before signing and is never repeated. [GRV-011046] [GRV-019357] [GRV-006399] [GRV-019242]
- Context handling in ports (terminator-based length, shortening, narrowing of the length to one byte) was reasoned about from the reference; no member record read a port for these cases, and one relies on an earlier record's search. [GRV-005901] [GRV-011576] [GRV-011812]
- The numeric estimates quoted above come from each record's own script and were not recomputed for this digest. [GRV-010689] [GRV-011265] [GRV-010912]
- Each fault record changes one field or one branch. Combined changes, and runs with assertions disabled beyond the one case tested, are not covered. [GRV-010389] [GRV-010705] [GRV-011554]
- Every member is an R1 record. None re-reads the function at a later baseline. [GRV-019287]
