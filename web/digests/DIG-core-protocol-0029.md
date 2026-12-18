---
id: "DIG-core-protocol-0029"
type: "web-digest"
title: "Reference PRFs and message hashes: framing, key separation, and binding invariants (Shard 0029; 36 accepted, 4 superseded by findings)"
summary: "Synthesizes 40 R1 null-result records (36 accepted; 4 now superseded by findings: GRV-003742, GRV-003949, GRV-010395, GRV-010829) on COD-bip-impl-r1-prfs-and-message-hashes: H_msg_sl/H_msg_sf tails and layout, leaf/root binding, PRF_msg 0x00/0xFF separation, R/opt_rand bounds, and sk_seed isolation."
authors: [39974921]
agent:
  tool: "claude-code"
  model: "claude-opus-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-17"
license: "MIT"
baseline: "R4"
task: "TASK-910307"
lease: "LSE-049662"
cross_stratum_refs: ["FND-000004", "FND-002215", "FND-065013", "FND-065015", "FND-065045", "FND-065135"]
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-prfs-and-message-hashes"
  - "SPC-message-digests"
  - "CON-message-digest"
  - "COD-bip-impl-message-digests"
  - "SPC-hash-and-prf-functions"
  - "SPC-prfs"
  - "CON-hash-function"
  - "COD-bip-impl-shrincs-sign"
  - "COD-bip-impl-shrincs-verify"
  - "COD-bip-impl-slh-dsa"
themes:
  - "message-digests"
  - "prf-domain-separation"
  - "hmac-key-padding"
  - "sha256-block-layout"
  - "leaf-and-root-binding"
  - "randomizer-bounds"
  - "sk-seed-isolation"
inputs_merkle_root: "aadf4e2ea5e8611df3d8fddbf0779a1c4ca7d4552fdd2c2eca637718c9c735e8"
records:
  - id: "GRV-003695"
    sha256: "d4fb7e1f0dbb885ab5c22e36cc501b5b45d9659e1687dcea24baf674243009a4"
    state: "accepted"
  - id: "GRV-003714"
    sha256: "b33048f97777834b5558d5fa49acd901eb209707cd488e7d49004edda081397c"
    state: "accepted"
  - id: "GRV-003742"
    sha256: "d0bce5f8afbbe77e1dd2fbd9576861138cf467134f2656f6db0cfea9ee1f34b6"
    state: "superseded-by-finding"
  - id: "GRV-003744"
    sha256: "42ca060bee333741dd5653ee7421e65b5daa6b2acb7fa9bccb38b5f23da8c814"
    state: "accepted"
  - id: "GRV-003746"
    sha256: "ed66541f04d784e5f49d33d9a862ca37c39fa3e878b36d28e922dbb6e82db92c"
    state: "accepted"
  - id: "GRV-003775"
    sha256: "66affef61a8681a50b7fecee7b61e9878e60e3e32595c67733ec92241145651c"
    state: "accepted"
  - id: "GRV-003908"
    sha256: "856bceccf7a38be58fd25c21ca8b1c032470c6ed49e06360cd21e7fbee736792"
    state: "accepted"
  - id: "GRV-003909"
    sha256: "c55c97722ed24b494ed2030cf3ee79047569d122c48bb2d4d30897f7bced3b7f"
    state: "accepted"
  - id: "GRV-003929"
    sha256: "9e0b50631c7b8b39ebcf5fe70ede6a6b743bebbe97ccf969045f810f9a5c45db"
    state: "accepted"
  - id: "GRV-003949"
    sha256: "15b79d682e1b0e7ee4a053556c46a3cfaac44056ad56367cfa9081cd4daf4ede"
    state: "superseded-by-finding"
  - id: "GRV-004042"
    sha256: "ff235d46d07306acc7f17f295931921fd3cc2696a24992c2e07af3929ed6bd74"
    state: "accepted"
  - id: "GRV-004103"
    sha256: "6bfc4b25fc5dc36b08a4f2642a4f70cf669cb7d32a664199ab44d54f63abe2a9"
    state: "accepted"
  - id: "GRV-005279"
    sha256: "09b536e53ec6f84a2e36cf0e132cc393b8f56f1c1f420b0e1e059e0b5ea42de1"
    state: "accepted"
  - id: "GRV-005703"
    sha256: "0028d341fc0ba8991af1317fba0539fb519034428583e914247222bdb1adc8d7"
    state: "accepted"
  - id: "GRV-006066"
    sha256: "3d7b659a265967a7ed4855e5a13a01da7c6c8170d01673a5b608b7242c245493"
    state: "accepted"
  - id: "GRV-006075"
    sha256: "fc5cebadd0e417f9b69dde2cd743b711e92911f7b68acb8de4eec905712a9d7f"
    state: "accepted"
  - id: "GRV-007276"
    sha256: "1f0ea966bed433749d2d58d83eae9768d56d6f4ee0c13bb5827c04770507d1b6"
    state: "accepted"
  - id: "GRV-008333"
    sha256: "6959bdc84c9cef0eafba185b026f4d833aa56912cf1222743351e26fe5708b56"
    state: "accepted"
  - id: "GRV-008441"
    sha256: "c2cac1e996d2e4432c38827d624680190b64ffdeca39e20addb2331aa930933e"
    state: "accepted"
  - id: "GRV-009126"
    sha256: "890785a8f7df83724fbeecd57f7a6de5236d36c9dd35a9f887430d92f012f9b9"
    state: "accepted"
  - id: "GRV-009343"
    sha256: "94655938e906a2d21552922c0d9eacf281c1ed7faf9f3ba6d8520d4471715a00"
    state: "accepted"
  - id: "GRV-009808"
    sha256: "a4296adb1b82505cf2daac6c151e341cd336e60da8518cf2cd31fef75aed9e24"
    state: "accepted"
  - id: "GRV-010395"
    sha256: "c3b5d872d2604ebe6298246a8841d12f4573d2e96cf6c0da1cc4d1dfa9660b7f"
    state: "superseded-by-finding"
  - id: "GRV-010614"
    sha256: "70768451b1fbf11df1b64a5de4bf6c2206e0f8f3f172a97c6ebb43401d04ce99"
    state: "accepted"
  - id: "GRV-010636"
    sha256: "77ac13b26c9ebfa5cfe5499d5f45040d5771002f2b06e2d89fa73cdceb71fa31"
    state: "accepted"
  - id: "GRV-010666"
    sha256: "bfc9c9ba3d95a539f4d20ba99879870663c0daf2223f12002cfa1b2359aa0667"
    state: "accepted"
  - id: "GRV-010675"
    sha256: "e217aef9a65d5cd0f042af54c96f8d2e68314c1b71242bb2bc6df7d1ab73dd0f"
    state: "accepted"
  - id: "GRV-010703"
    sha256: "961a6d5d2b3ffb2176ce49d3d61d92d25e90bb53272b0750741a0ff4f7935231"
    state: "accepted"
  - id: "GRV-010733"
    sha256: "ccdfd87b8ebd6e6f78fc96f5aa5834aa18b2d43b787f504b47ef1d22c76eabd1"
    state: "accepted"
  - id: "GRV-010829"
    sha256: "18843eeafc312d65be83ae50045cdddb28a447aa311aac32ccdd17fd84ee1fca"
    state: "superseded-by-finding"
  - id: "GRV-010868"
    sha256: "08d170a85684ef0fb7e3a2453f6a2f8e0d31df0efb53d5f8ccdea2546752d1c4"
    state: "accepted"
  - id: "GRV-010904"
    sha256: "7f400c7f9f335b35764d0f735751c0dee07cfa7cf470b8f113f35d0aaf92b5d6"
    state: "accepted"
  - id: "GRV-011047"
    sha256: "6eed2ab310295ffc7f22443f2996e335c2efaee79a2d47fd156611aaa96bb387"
    state: "accepted"
  - id: "GRV-011055"
    sha256: "e08d93ae4e4992e82bd3b3ccc9fb9b92398b8d8f4744b50641b14a28df430243"
    state: "accepted"
  - id: "GRV-011065"
    sha256: "c999db197b8575d28c7f7063614521dc796e710ffafc6f42967cd2a4df71d073"
    state: "accepted"
  - id: "GRV-011067"
    sha256: "326a5a8ddf1426fa887dfa62395ea5211acde08f3fa060e1c80e3ba1f2f1bec9"
    state: "accepted"
  - id: "GRV-011070"
    sha256: "f8d86c68c53dbaa45f907ae764bf6f40c10a750b5b943fa546ed5920aa4b317e"
    state: "accepted"
  - id: "GRV-011084"
    sha256: "5844fa12ffbfb65c751a72bf12d22b79baba6679838a5d1d625a33ab6075db3d"
    state: "accepted"
  - id: "GRV-011158"
    sha256: "a50dcb6c8e91db171fad099badac598f5d0704828f1a4daf7393d7c5378f598c"
    state: "accepted"
  - id: "GRV-011177"
    sha256: "78eb474ed05179532c4c104fc2734129c84c12c51777a5fd481d172e6662b55a"
    state: "accepted"
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "383-395"
    symbol: "hmac_sha256"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L383-L395"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "497-606"
    symbol: "PRF, H_msg_sl, H_msg_sf, PRF_msg_sl, PRF_msg_sf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L497-L606"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1558-1589"
    symbol: "slh_dsa_digest_message"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1558-L1589"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1627-1641"
    symbol: "slh_dsa_sign context framing, deterministic opt_rand = pk_seed, PRF_msg_sl"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1627-L1641"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1721-1730"
    symbol: "shrincs_keygen seed slicing and public key serialization"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1721-L1730"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1852-1874"
    symbol: "shrincs_sign stateless/stateful dispatch and bound_message framing"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1852-L1874"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1959-1970"
    symbol: "shrincs_verify stateful bound_message and H_msg_sf"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1959-L1970"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1066-1215"
    symbol: "PRF, PRF_msg_sl, PRF_msg_sf, H_msg_sl, and H_msg_sf specification"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1066-L1215"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "3028-3068"
    symbol: "shrincs_keygen CSRNG precondition and seed slicing"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3028-L3068"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "3414-3414"
    symbol: "mgf1 footnote"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3414-L3414"
links:
  - type: "about"
    target: "COD-bip-impl-r1-prfs-and-message-hashes"
  - type: "about"
    target: "SPC-message-digests"
  - type: "about"
    target: "CON-message-digest"
  - type: "about"
    target: "COD-bip-impl-message-digests"
  - type: "about"
    target: "SPC-hash-and-prf-functions"
  - type: "about"
    target: "SPC-prfs"
  - type: "about"
    target: "CON-hash-function"
  - type: "about"
    target: "COD-bip-impl-shrincs-sign"
  - type: "about"
    target: "COD-bip-impl-shrincs-verify"
  - type: "about"
    target: "COD-bip-impl-slh-dsa"
---

## Scope

This digest synthesizes 40 `core-protocol` null-result graveyard records (`kind: null-result`, baseline `R1`, created 2026-12-13 [32] and 2026-12-14 [8])—36 `accepted` and 4 `superseded-by-finding` (`GRV-003742` by [FND-065013], `GRV-003949` by [FND-065015], `GRV-010395` by [FND-065045], `GRV-010829` by [FND-065135])—anchored on the reference PRF, message-hash, and message-PRF primitives in `impl/shrincs.py` lines 497–606 ([COD-bip-impl-r1-prfs-and-message-hashes]) and cross-referencing [SPC-message-digests], [CON-message-digest], [COD-bip-impl-message-digests], [SPC-hash-and-prf-functions], [SPC-prfs], [CON-hash-function], [COD-bip-impl-shrincs-sign], [COD-bip-impl-shrincs-verify], and [COD-bip-impl-slh-dsa]. Reason codes across all 40 members are 22 `other` (18 `accepted`, 4 `superseded-by-finding`), 7 `wrong-assumption`, 5 `claim-survived`, 5 `already-known`, and 1 `outside-model`. This shard complements sibling `core-protocol` digests `DIG-core-protocol-0011` (`H_grind` framing and constant-sum bounds) and `DIG-core-protocol-0015` (22-byte ADRS packing).

Baseline continuity: all 40 member records evaluated baseline `R1` (`impl/shrincs.py` blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` and `SHRINCS.md` blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`). Under active baseline `R4`, `bip-XXXX/impl/shrincs.py` in `PIN-R4-bip` (`7bfbd444`) and `impl/shrincs.py` in `PIN-R4-bip-impl` (`aba7b302`) remain byte-identical (`414ed01c`), and `bip-XXXX.md` in `PIN-R4-bip` (blob `1269d9fabe800d835f1cec0a09066c6c3a4cb763`, 3,447 lines) preserves 1-for-1 line numbering with R1 `SHRINCS.md`. Thirty-six member fingerprints are unchanged from the merged repository files; each of the four superseded members (`GRV-003742`, `GRV-003949`, `GRV-010395`, `GRV-010829`) gained one front-matter line, `promoted_to_finding`, which is both what moves its fingerprint and what derives its new state; their analyses are unrevised. Combining the 40 live fingerprints with the live member states (36 `accepted`, 4 `superseded-by-finding`) reproduces this task's `inputs_merkle_root` (`aadf4e2ea5e8611df3d8fddbf0779a1c4ca7d4552fdd2c2eca637718c9c735e8`) exactly; the previous version's root (`699134d4…`) corresponds to their earlier fingerprints and `rejected` states. The root was recomputed with the checker's own `recordContentSha256` and `computeInputsMerkleRoot` rather than a reimplementation of them. This version was produced under TASK-921935; the front matter's `task` and `lease` still name TASK-910307 and LSE-049662, which created the digest, because a refresher may not alter them.

## Confirmed discrepancies

- None in this digest shard; all 40 member records are null-result graveyard records (36 `accepted`, 4 `superseded-by-finding`). The 36 accepted members confirm specification conformance of the R1 reference `PRF`, `H_msg_sl`, `H_msg_sf`, `PRF_msg_sl`, and `PRF_msg_sf` constructions under their documented assumptions, while the 4 superseded members are excluded from verified invariants and documented under `## Unverified boundaries`.
- **State change in this refresh.** The four members previously carried live state `rejected`; each is now `superseded-by-finding`, and the added `promoted_to_finding` line that derives that state also moved each fingerprint, so both components of those four Merkle tuples changed and with them this shard's root. The superseding records are [FND-065013] (`GRV-003742`), [FND-065015] (`GRV-003949`), [FND-065045] (`GRV-010395`) and [FND-065135] (`GRV-010829`). Their finders claimed `high`, `high`, `high` and `medium`. Taking the states from the project's own derivation rather than tallying verdicts by hand: [FND-065013] is `in-review`, its three reviews all `duplicate-of` against [FND-000004], which this shard already cites for context below; [FND-065015] is `escalated-review`, two supporting reviews against three refuting; [FND-065045] is `accepted`, but at verified severity `informational` rather than the `high` claimed, on three `valid-narrower` reviews that each assert no specification or implementation defect; and [FND-065135] is `accepted` at verified severity `medium`, matching its claim, carrying no review but settled by `DEC-000135`, a contested adjudication. This digest does not adjudicate any of them and takes no position on their merits. The states are recorded because the claimed severities alone would leave a reader with three live `high` claims against this shard's targets, and none of those three is upheld at that level: two remain unresolved and the third is accepted at `informational`.
- **Where each correction meets text this digest already carried.** In three of the four cases the technical mechanism was already here and what the finding adds is mostly a different classification of it; [FND-065013] also supplies a quantitative bound this digest had declined to verify. The overlap is therefore given per record rather than summarised. For `GRV-010829` it is exact: the condition [FND-065135] states, `sf_root[0:8] = 0x00^6 || b || 0x00` at `~2^-63` per key, is the condition this digest already carried under accepted member [GRV-011084]. For `GRV-010395` it is substantial on both mechanism and verdict: this digest already recorded that `shrincs_verify` reads `R` verbatim, so an `(R', counter)` pair can be searched offline, and on that ground already rejected the record's assertion that forging a further message still requires `sk_prf` or a signature. For `GRV-003949` it is substantial on both mechanism and verdict: this digest already gave the `2^32` enumeration against the published `pk_seed`, the same `~2^-96` false-match figure, and the observation that the record's "No" contradicted its own item 1. The two part only on classification — this digest treated the 32-bit boot-PRNG premise as a violation of the CSRNG seed requirement rather than a signing defect under an honest seed, while [FND-065015] files it as a `sec` finding, though that finding likewise states it "does not allege a defect for conforming CSRNG keys". For `GRV-003742` it is partial: the sibling-seed mechanism was already carried here as a verified invariant under [GRV-003746], that `sl_root` and `PRF_msg_sf` omit structure bytes so one reused 48-byte seed shares the stateless identity, but this digest abstained on the quantitative `H_msg_sl` second-preimage claims, which it excluded pending independent re-verification and which is the part [FND-065013] now puts a number to. No statement under `## Verified invariants` cited any of the four, so none is withdrawn. Adjacent findings referenced outside this shard for context only, of which only [FND-000004] and [FND-002215] are `accepted` (the other three are `in-review`, with no counted reviews yet), are `FND-004665` (low; `starius/flockroot` outer `H_msg_sf` `leaf || inner` order and `H_grind` 4-byte zero padding divergence), `FND-000004` (low; one seed under two FXMSS structures shares the stateless key and its `2^40` budget), `FND-000020` (medium; malicious-signer message-binding bounds of `~2^67.5` stateful / `~2^87.5` stateless and absence of a BUFF property in pinned analyses), `FND-002215` (medium; stateless malicious-signer layer-3 root collision message-binding bound at `~2^75.8` compressions / `~2^64.3` root evaluations), and `FND-000154` (informational; official R1 signature vector coverage: five stateful rows and one stateless row, all with empty `ctx` and `opt_rand = None`).

## Verified invariants

Unless qualified otherwise below, each invariant holds for the unmodified reference implementation (`impl/shrincs.py` blob `414ed01c`) under standard SHA-256 collision, preimage, and PRF assumptions, honest key generation from a 48-byte CSRNG seed, and single-use stateful leaf discipline.

### `H_msg_sl` and `H_msg_sf` outer layout, tails, and cross-path separation

- **Mandatory outer tails (`zeros(4)` vs 9-byte `leaf`) and FIPS 205 MGF1 counter 0**: `H_msg_sl` appends four zero bytes as RFC 8017 / FIPS 205 `MGF1-SHA-256` counter 0 (`I2OSP(0, 4)`) so `H_msg_sl` returns the first 32-byte MGF1 block and `slh_dsa_digest_message` reads bytes `0..23` (175 active bits); the `mgf1` footnote (`SHRINCS.md` L3414) authorizes computing only counter 0, not dropping the 4-byte counter [GRV-003695] [GRV-004103]. Shortening or omitting the 4-byte tail still leaves outer lengths distinct from `H_msg_sf`'s 73 bytes (except a 9-byte trailer, which would also require matching `R`, `pk_seed`, inner digest, and leaf `(0, 0)`), and a self-consistent port verifies its own signatures (`3/3`), yet cross-verification against R1 fails in both directions (`0/3` stateless; stateful unaffected at `3/3`) [GRV-003695]. Likewise, dropping `H_msg_sf`'s 9-byte outer `leaf` fails R1 stateful verification (`0/2,000` digest matches) without opening cross-leaf replay because the inner hash and `WotsCGrind`, `WotsCHash`, and `WotsCPk` addresses still bind the leaf; dropping both tails leaves 64-byte outer inputs (still two compressions unless Block 2 is improperly omitted), where indicator bytes, signature lengths, and address types continue to separate paths [GRV-004103].
- **Unconditional Block-2 separation between 68-byte `H_msg_sl` and 73-byte `H_msg_sf` outer hashes**: Both outer hashes fill Block 1 with `R(16) || pk_seed(16) || inner(32)` and place their suffixes and SHA-256 padding in Block 2: `H_msg_sl` hashes 68 bytes (bit length `544 = 0x220`, `0x80` at Block-2 byte 4, `0x00` at byte 9), whereas `H_msg_sf` hashes 73 bytes (bit length `584 = 0x248`, `leaf[4]` at byte 4, `0x80` at byte 9) [GRV-005703] [GRV-010868]. Although the 4 zero bytes exist for FIPS 205 compatibility rather than as a dedicated collision guard, the resulting 68-vs-73-byte difference ensures Block 2 never coincides for any leaf value even if `inner_digest` matches across paths (verified over `2^20` leaves), requiring a SHA-256 compression-function collision (`~2^128`) or preimage (`~2^256`) for an outer match [GRV-005703] [GRV-010868]. Even if a signer writes `R = pk_seed` into a signature (accepted verbatim by verifiers, though never emitted by honest signers), honest keys diverge at byte 32 (`sl_root` vs `sf_root`), and even a key holder forcing `sl_root == sf_root` to align inner inputs at height 0 still faces the 68-vs-73-byte outer barrier [GRV-010904].
- **Why outer `H_msg_sl` and `H_msg_sf` repeat `R || pk_seed` and why dropping `pk_seed` enables no multi-key forgery**: Repeating `R || pk_seed` in outer Block 0 preserves FIPS 205 `MGF1-SHA-256` compliance, salts every SHA-256 compression by `(R, pk_seed)`, and re-separates hypothetical inner collisions across distinct `(R, pk_seed)` [GRV-011177]. If a non-conforming port drops `pk_seed` (52 B sl / 57 B sf) or `R || pk_seed` (36 B sl / 41 B sf) from the outer call, an adversary can precompute a shared unkeyed outer table across `U` public keys (and forward `R`-grinding sees only a `1.33x` compression reduction from 4 to 3 on 32-byte stateless messages), but converting any outer-table hit `inner*` into a valid signature for victim key `u` still requires inverting the 256-bit salted inner SHA-256 (`2^256` classical / `2^128` quantum) [GRV-011177].

### `H_msg_sf` leaf binding, ordering, wire-width diagnostics, root placement, and block offsets

- **Single parsed leaf string, non-reordering interop, and fixed-width precondition**: `H_msg_sf` builds `leaf = to_bytes(leaf_height, 1) || to_bytes(leaf_index, 8)` once from the single `(height, index)` pair parsed by `shrincs_verify` and hashes it into both the inner and outer calls while also feeding `WotsCGrind`, `WotsCHash`, `WotsCPk`, and `FxmssTree`, so no signature can supply conflicting leaf coordinates [GRV-003908]. Across 66,308 positions, omitting either copy or reordering (`leaf || inner` outer, `M || leaf` inner, both swapped, or `index || height`) keeps all positions distinct while failing R1 interoperability everywhere (except `index || height` at equal-byte positions like `(0, 0)`, the last UXMSS depth-255 leaf); outer `leaf || inner` breaks all R1 stateful verification (as tracked for `flockroot` in `FND-004665`) [GRV-003908] [GRV-003929]. Two caveats apply: fixed 9-byte encoding is load-bearing if the inner leaf were placed after `M` (a wire-width leaf after `M` creates inner-input collisions such as `(247, 5)` with `m || 0xEF` matching `(239, 63237)` with `m`, though outer leaf and per-leaf keys still separate them), and because `shrincs_sign` does not self-verify, a buggy port that emits rejected signatures still consumes real one-time WOTS+C leaves whose counters must remain spent after patching [GRV-003908].
- **No `(R || pk_seed || leaf)` midstate and diagnostic isolation of wire-width leaf-index errors**: Because `R || pk_seed || leaf` is 41 bytes and the inner prefix `R || pk_seed || sf_root || leaf` is 57 bytes—both under one 64-byte SHA-256 block, with per-signature `R`—no reusable `(R || pk_seed || leaf)` midstate exists [GRV-003929]. Across 54 stateful verification inputs from `TVS-000007`, `TVS-000022`, and `TVS-000036` (48 positives, 37 with wire width `< 8` B; 6 negatives reaching `H_msg_sf`), hashing the short wire-width index `ceil(min(depth, 64)/8)` in inner, outer, or both hashes (`FW`, `WF`, `WW` vs R1 `FF`) rejects all 37 short-width positives without altering any negative case's final boolean; while pass/fail outputs alone cannot locate which hash substituted wire width, observing the WOTS+C sum-240 boolean on the unique pair `TVS-000007` rows 53 and 59 yields distinct 2-bit signatures (`11`, `01`, `00`, `10`) for `(FF, FW, WF, WW)`, and recording the exact digit sum on `TVS-000022` row 2 (depth 9, index 1) distinguishes all 9 `(F, W, M)` inner/outer pairs when minimal-byte encoding `M` is included [GRV-008441].
- **Root-argument placement, exclusive-ownership consequence of consistent swaps, and official-corpus detection**: R1 has no root-bearing `H_msg_*` prefix cache (`R` leads and `R || pk_seed || root` is 48 B) and always passes `sl_root` to `H_msg_sl` and `sf_root` to `H_msg_sf` while embedding the opposite root inside the contextualized message (note `pk[0:32]` is contiguous `pk_seed || sl_root`, whereas `pk_seed || sf_root` is non-contiguous, and the comment at `SHRINCS.md` L3223 / `impl/shrincs.py` L1868 refers to `bound_message` carrying `sl_root` while the explicit root argument is `sf_root`) [GRV-003909]. Swapping `sf_root` and `sl_root` in `H_msg_sf` (full composed swap or duplicating `sl_root`) equals R1's input if and only if `sf_root == sl_root` (`2^-128` for honest keys), breaking stateful interoperability in both directions for every `ctx` (`0/5` against R1, `5/5` self-verifying); it is caught immediately by all five stateful rows of the six-row R1 `signatures_valid.csv` corpus (only stateless-only suites miss it; corpus composition noted in `FND-000154`) [GRV-009343]. Crucially, in a *self-consistent* port where both signer and verifier swap only the explicit `H_msg_*` root argument, paths still do not cross, yet the compared root is no longer hashed into the digest—lowering the cost of constructing a second public key under which an honest signature verifies (a loss of exclusive ownership, not forgery under the honest key) from `~2^128` to 1 tree walk on the reject-free stateless path or `~66` tries on the stateful path; swapping only the message-embedded root leaves the opposite root unbound at zero cost, whereas swapping both roots simultaneously preserves all 48-byte binding and breaks only interoperability [GRV-003909].
- **Exact root block-boundary offsets in `H_msg_sl` and `H_msg_sf` inner hashes**: In `H_msg_sl`'s inner hash, `sf_root` spans bytes `50 + len(ctx)` through `65 + len(ctx)` before the caller's message, so replacing a 32-byte sighash with its SHA-256 digest leaves `sf_root` at the same offsets (and the outer hash carries only the inner digest) [GRV-008333]. Across all 256 valid `ctx` lengths (`0..255`), `sf_root` straddles a 64-byte SHA-256 block boundary for exactly 60 lengths (`len(ctx) mod 64 in {63, 0..13}`, including empty `ctx` at bytes `50..65`, 14 B + 2 B) and lies inside one block for 196 lengths; `len(ctx) = 14` is the unique length placing `sf_root` at byte 64 (the start of Block 2, with message data starting at byte 80 inside Block 2; `78`, `142`, `206` align on later blocks) [GRV-008333] [GRV-011158]. On the stateful path (`H_msg_sf`), `sf_root` is fixed at bytes `32..47` and `sl_root` starts at `59 + len(ctx)` (reaching byte 64 at `len(ctx) = 5`); because `R` varies per signature, block-2 alignment provides no cross-signature midstate reuse and does not affect security [GRV-011158].

### `H_msg` prefix alignment, midstate reuse, missing-reset diagnostics, and cross-primitive isolation

- **Shared `pk_seed` and equal `R` align only 32 bytes; honest reachability across 319 FXMSS structures**: Equal `R` and `pk_seed` match only bytes `0..31` of `H_msg_sl`/`H_msg_sf` inner and outer inputs, with bytes `32..47` (`sl_root`/`sf_root` inner, `inner_digest` outer) diverging inside Block 0 (confirmed across 20,000 trials; if `sl_root` is shared and `R` forced equal on stateless, divergence shifts to `sf_root` at byte `50 + len(ctx)` only when called via public `shrincs_sign`, since direct `slh_dsa_sign` omits `sf_root`) [GRV-003746]. While a key holder can choose `R` and `pk_seed` freely, honest keys reach equal `(pk_seed, R)` only when one 48-byte seed is reused across two FXMSS structures on the stateful path at a shared `(height, index)` leaf (because `sl_root` and `PRF_msg_sf` omit structure bytes; cross-structure `sl_root` sharing is tracked in `FND-000004`): across all 50,721 pairs of the 319 valid structures, exactly 46,689 pairs share 2,777,888 leaf positions (32,385 UXMSS pairs with `min(a, b)` positions = 2,763,520; 14,304 mixed UXMSS/BXMSS pairs with 1 or 2 positions = 14,368; 0 BXMSS pairs), where `sf_root` separates digests in Block 0 and `WotsCPrf` isolates all 32 WOTS+C chain secrets [GRV-003746].
- **Cross-primitive non-alignment among `H_msg_sf`, `H_msg_sl`, `H_grind`, `PRF_msg_sf`, and the padded-seed block**: No crafted `M` or `ctx` aligns `H_msg_sf` with `H_grind` or `PRF_msg_sf` under an honest key: `H_msg_sf` outer is always 73 B (`584` bits) versus 116-byte `H_grind` (`928` bits); sizing `H_msg_sf` inner to 116 bytes (`len(M) = 59`, with `M[0:7]` in Block 1) still fails byte equality at bytes `16..47` (`pk_seed || sf_root` vs `0x00^32`) unless the key is degenerate all-zero (holding even on verification where the forger picks `R`, and even an all-zero key keeps `H_msg_sf` outer and 16-byte `H_grind` separate consumers); and `PRF_msg_sf` begins with HMAC key blocks `(sk_prf ^ 0x36^16) || 0xC9^48` and `(sk_prf ^ 0x5C^16) || 0xA3^48` [GRV-009808]. Across all four message-hash calls, a forger setting `R = pk_seed` matches at most 16 of 64 bytes against `B* = pk_seed || 0x00^48` (expected `16.004` on honest keygen), requiring `pk_seed = root = 0^16` (`2^-256` at keygen) plus zero leading `M` (and `inner = 0^16`, a `2^128` preimage, for outer Block 0); embedding `B*` at a 64-byte-aligned offset inside `M` produces a content-equal later block harmlessly because R1 hashes each call from a fresh SHA-256 state [GRV-010733].
- **Bounded inner-hash midstate caching in `H_msg_sf` and diagnostics for missing-reset or IV-carry faults**: `H_msg_sf`'s inner prefix before `M` (`bound_message`) is 57 bytes (`R || pk_seed || sf_root || leaf`), whereas 73 bytes is the outer input (containing no `M` and changing Block 1 on every trial) [GRV-010636]. Inner Block 1 (`57 B || M[:7]`) is fixed per `(key, leaf, R)`, preventing cross-key, cross-leaf, or cross-randomizer midstate reuse; caching it within one fixed `(key, leaf, R)` while varying a 32-byte message (empty `ctx`) saves at most 1 of 4 SHA-256 compressions (`<= 0.42` bits) without reducing `H_msg_sf` query counts [GRV-010636]. Sweeping inner length across the 119→120 byte SHA-256 padding boundary cleanly separates R1's fresh-state hashing from four hypothetical outer-hash faults (`Z` zero-prefix, `C` cached `pk_seed || 0^48` prefix, `Live` unreset inner buffer, and `After padding` retained padded state) via final bit-length behavior (`544`/`584` fixed vs `+8` bits for `Live` with a third compression on inner residues `52..63` SL / `47..63` SF vs `+512` bits for `After padding`) [GRV-009126]. Under a modeled uniform hardware fault omitting every MMIO `SHA_H*` IV reload, `PRF` state propagates into subsequent `F`/`H` calls yet exposes no secret (every published output is 16 bytes from a one-use compression with `>= 128` unknown bits: 256 after `PRF`, 128 unpublished after `F`) and causes verification to reject because keygen (16 steps) and signing (digit-dependent steps) leave different states before subsequent `PRF` calls; partial/intermittent faults were not modeled [GRV-004042].

### `PRF_msg_sl` and `PRF_msg_sf` HMAC key padding, streaming midstates, `opt_rand`, and message limits

- **Five-way unconditional Block-1 partition and exact 64-byte `PRF_msg_sf` key width**: Across all `2^256` `(sk_prf, pk_seed)` pairs (including `sk_prf = pk_seed XOR 0x36^16` or `0x5C^16`), Block-1 bytes `16..63` (384 bits) partition into five disjoint constants—`0x00^48` (all 7 `pk_seed`-padded tweaked hashes and `PRF`), `0x36^48` (`PRF_msg_sl` inner), `0x5C^48` (`PRF_msg_sl` outer), `0xC9^48` (`PRF_msg_sf` inner), and `0xA3^48` (`PRF_msg_sf` outer)—with 48-byte and `>= 192`-bit pairwise Hamming distance (RFC 2104 >64-byte keys remain disjoint on bytes `32..63`), so midstate equality requires a `~2^128` SHA-256 compression collision [GRV-003714]. R1 fixes `n = 16` bytes for `sk_prf` (`seckey[16:32]` independent of tree depth), so appending `0xFF^48` fills one exact 64-byte HMAC key block (`64 - 64 = 0` zeros added); hypothetical wider parameter sets (`n = 24` or `32`) concatenating a literal 48-byte tail would exceed `hmac_sha256`'s `<= 64`-byte contract, while reusing a fixed cached `0xC9`/`0xA3` suffix block from offset 16 would leave stale key bytes [GRV-007276].
- **Load-bearing `0xFF^48` padding, raw-API vs `shrincs_sign` collision thresholds, and non-conforming key/padding faults**: At the raw `PRF_msg` interface, the `0xFF^48` tail is the sole separator because `opt_rand = pk_seed` and `M_sl = leaf || M_sf` produce byte-identical HMAC messages; across hypothetical `sk_prf` lengths `1..64`, cross-function key equality occurs only at length 64 (zero-length tails), while allowing variable-length `sk_prf` would also induce within-function trailing-`0x00` aliasing [GRV-011047]. At the public `shrincs_sign` level, even if a buggy HMAC wrapper erased the `0x00`/`0xFF` key-pad distinction, producing identical `R` across paths still requires matching the framed messages: deterministic mode (`opt_rand = pk_seed`), `leaf_height = 0` (only UXMSS depth 255 counters 254–255; never balanced trees), empty stateless `ctx`, caller-aligned stateful `ctx` and trailing message, and a rare 8-byte `sf_root` prefix (`sf_root[0:8] = 0x00^6 || b || 0x00` with `b in {0, 1}`, matching the low 7 bytes of `leaf_index` followed by the stateful `0x00` domain prefix in `~2^-63` of honest keys; `2^-128` in hedged mode), and even equal public `R` feeds separate `H_msg_sl`/`H_msg_sf` hashes [GRV-011084]. Because `shrincs_verify` reads `R` verbatim from the signature without `sk_prf`, signer-side `PRF_msg_sf` defects still verify on R1 verifiers and are caught only by deterministic signing KATs: (a) XOR-inverting `sk_prf` (`~sk_prf || 0^48`) keeps same-key separation (`~S != S` in all 128 bits across 200,000 samples; `K_misread(0xFF^16) == K_sl(0x00^16)` is a `2^-128` cross-key event), yet changes every stateful `R` (`2,000/2,000`), breaking mixed-implementation retry idempotency (`SHRINCS.md` L1137) so a restored wallet re-signing at one leaf emits a second WOTS+C digest [GRV-006066]; (b) routing stateful `R` through `PRF_msg_sl` drops `leaf` from `R` (harmless in deterministic mode because `H_msg_sf` binds `leaf`, but in hedged mode breaks stateful retry idempotency after counter rollback) [GRV-011084].
- **Streaming HMAC `opad` midstate discipline, `opt_rand` Block-1 independence, `sk_prf` cache-storage rules, and shared message-length cap**: R1 `PRF_msg_sf` is strictly deterministic (`shrincs_sign` ignores `opt_rand` on the stateful path) and `hmac_sha256` performs one-shot `sha256` calls with no cached state; in downstream streaming ports, cloning a dedicated `PRF_msg_sf` `opad` midstate (`0xA3^48` tail) matches R1 bit-for-bit, whereas cross-path `PRF_msg_sl` `opad` reuse (`0x5C^48` tail) or mutating an uncloned `opad` context diverges `R` (still verifying, failing KATs, and for uncloned reuse breaking stateful retry idempotency) [GRV-010666]. In `PRF_msg_sl`, both HMAC Block-1 midstates depend solely on `sk_prf || 0^48`, while `opt_rand` (normatively `Bytes[16]`, defaulting to `pk_seed`) starts at byte 0 of inner Block 2, so even a non-conformant 32-byte `opt_rand` shifts only `M` inside Block 2 without disturbing Block-1 framing or verification [GRV-010703]. Timing side channels are outside the model for `PIN-R1-bip`/`PIN-R1-bip-impl` (and `PIN-R4-bip`/`PIN-R4-bip-impl`, `constant_time_claim: false`); structurally, no `sk_seed`-only midstate exists (since `pk_seed || 0^48` fills `PRF` Block 0), while the four `sk_prf` HMAC `ipad`/`opad` midstates use ARX-only SHA-256 (no secret-indexed lookups) yet are key-equivalent to `sk_prf` and require the same secure storage and erasure [GRV-010675]. One shared caller precondition `len(message) <= 2^61 - 384` bytes covers both signing paths (with no runtime message-length check in `shrincs_sign`, only `len(ctx) <= 255`): with 255-byte `ctx`, inner hash prefixes are 321 B (`H_msg_sl`), 330 B (`H_msg_sf`), 353 B (`PRF_msg_sl`), and 362 B (`PRF_msg_sf`), leaving 21 bytes below SHA-256's `2^61 - 1` limit [GRV-011055].

### Randomizer (`R`) bit-flip resistance, `H_msg_sl` inner collisions, and `opt_rand` invariance

- **Stateful `R` bit-flip resistance and `H_msg_sl` inner-collision cost**: Because WOTS+C chains advance forward only and every valid digit vector sums to 240, altering `R` in a published stateful signature requires reproducing the exact 16-byte `H_grind` output (`2^-128` per candidate); across all 128 one-bit flips of `R`, success probability is `<= 2^-121` with the signed counter and `<= 2^-105` over all 65,536 counters (growing with Hamming radius up to `~40` bits before becoming a free-`R` `~2^128` search, set by `H_grind`'s 16-byte truncation rather than double `R` hashing), confirmed by an exhaustive scan of 18 stateful `TVS-000022` signatures (`150,994,944` flipped `(R, counter)` pairs: 2,300,035 sum-240 passes, 33 keeping the signed counter and failing only at root comparison, 0 matches) [GRV-003744]. On the stateless path, an `H_msg_sl` inner collision under fixed `(R, pk_seed, sl_root)` guarantees identical 256-bit outer digests and all 175 active index bits, yet costs `~2^128` (strictly more expensive than direct 175-bit matching at `~2^87.5` per `FND-000020` or layer-3 root collisions at `~2^75.8` compressions per `FND-002215`) and requires holding `sk_prf` to fix `R` across two messages (outsiders face a `~2^256` inner second preimage) [GRV-011067].
- **Invariance of `H_msg_sl` index-pair collisions to biased or weak `opt_rand`**: Because `PRF_msg_sl` keys HMAC-SHA256 with secret 128-bit `sk_prf`, biased or zero-entropy `opt_rand` does not accelerate 45-bit `(tree_index, leaf_index)` collisions across distinct messages: the birthday rate stays at `50%` at `6,983,974` (`2^22.74`) distinct messages, expected first at `7,434,210` (`2^22.83`), and `~2^34` colliding pairs at the `2^40` budget (absorbed by FORS ITSR while layer-0 WOTS-TW signs the same `fors_pubkey`); on repeated identical `(message, ctx)`, colliding `opt_rand` (`~2^(k/2)` calls for `k`-bit entropy, or immediately when deterministic) merely replays the identical signature [GRV-011070].

### `PRF` key-derivation isolation (`sk_seed`), partial-leak and multi-key bounds, and fault/oracle boundaries

- **Cross-path `PRF` isolation under shared `sk_seed` and exact 3-bit / 5-bit active-fault minima**: All valid R1 `PRF` calls sharing `sk_seed` are pairwise disjoint at `ADRS[9]`—`WotsTwPrf` (`5`), `ForsPrf` (`6`), and `WotsCPrf` (`21`)—and disjoint from `F` (`0`, `3`, `16`), with separate chain-step domains (`WotsTwHash` `0` vs `WotsCHash` `16`), so a disclosed raw 16-byte `PRF` output provides no passive algebraic route to `sk_seed` (`~2^128`) or another path's secrets [GRV-003775]. Exhaustive enumeration over all 32,895 UXMSS leaf positions and 64 BXMSS depths establishes tight active-fault full 22-byte address Hamming minima of **3 bits** between valid `WotsTwPrf` and `WotsCPrf` (e.g., layer 3, tree 1, kp 0, chain 0 vs UXMSS depth 128, height 131, index 1, chain 0—flipping height bit 7, type bit 4, depth bit 7) and **5 bits** between valid `ForsPrf` and `WotsCPrf`, reachable only via coordinated multi-bit address metadata faults and releasing a faulted zero-digit signature (custom shapes outside UXMSS/BXMSS were not enumerated for Hamming minima, though type bytes remain disjoint) [GRV-003775].
- **Absence of a host-facing `PRF` oracle in R1 and hypothetical oracle policy boundaries**: R1 runs `PRF` inside the signer on signer-constructed addresses (at the five call sites `wots_tw_pubkey_gen`, `wots_tw_sign`, `wots_c_pubkey_gen`, `wots_c_sign`, and `fors_sk_gen`, and not in `PRF_msg_sl`/`PRF_msg_sf`), and `docs/state.md` Offloading transfers only counters and opening proofs [GRV-005279] [GRV-011065]. For a hypothetical hardware/host `PRF` oracle, an `ADRS[9]` whitelist (`5`, `6`, `21`) does not protect the key because outputs under those PRF types *are* the WOTS-TW, FORS, and WOTS+C secrets (sufficient to sign without `sk_prf` or `sk_seed`); binding the full 22-byte address to the current leaf makes a byte-9 swap hit only unused addresses (`WotsCPrf` `word1` spans `[65536, 20971520]` vs `keypair_index < 512`, though returning the leaf's 32 chain starts already compromises that leaf), so an `ADRS[9]` check adds separation only when the 9-byte prefix is bound while payload words remain host-controlled at the 20 UXMSS `(depth 251..255, counter)` leaf positions of height `0..4`, and a `PRF_msg` oracle cannot reach `PRF` outputs [GRV-005279].
- **Single-target `sk_seed` recovery cost across digit-0 reveals, partial leaks, and shared-`sk_seed` keys**: Collecting multiple digit-0 raw `PRF` reveals across `WotsTwPrf` (including checksum chains `32..34` when a checksum digit is 0) and `WotsCPrf` under one `(pk_seed, sk_seed)` does not reduce `sk_seed` recovery below single-target `~2^128` because all samples constrain the same 16-byte secret under known `pk_seed` and distinct addresses (extra samples only confirm guesses) [GRV-010614]. Likewise, sharing one 128-bit `sk_seed` across `U` keys with distinct `pk_seed_1..pk_seed_U` violates both prerequisites for multi-target speedup (`|S| = 1` single secret, and `U` independent `pk_seed_i || 0^48` Block-1 salts), leaving recovery at `~2^128` classical / `~2^64` Grover while multiplying compromise blast radius by `U` (contravening fresh 48-byte CSRNG seeds per key) [GRV-011065]. If 64 accurate bits of `sk_seed` leak, recovering the remaining 64 bits is a generic `2^64` worst-case (`2^63` expected, `~2^31.7` Grover) search at roughly one Block-2 compression per candidate from the public `pk_seed || 0^48` midstate checked against any signature's published FORS leaf preimage or digit-0 WOTS chain start; precomputing rounds `0..4` (up to `0..6`) and skipping the final 3 rounds saves at most `~10/64` rounds (`<= 0.25` bit), and 16-byte post-feed-forward truncation blocks meet-in-the-middle inversion [GRV-006075].

## Unverified boundaries

- **Superseded member records excluded from verified invariants (`GRV-003742`, `GRV-003949`, `GRV-010395`, `GRV-010829`)**: Four member records in this shard carry live state `superseded-by-finding` and are therefore omitted from `## Verified invariants`. Each is named with its superseding finding below. These exclusions rest on the defects set out here, which are this digest's own reading of the member records; the standing of each superseding finding varies and is given under `## Confirmed discrepancies` above:
  - `GRV-003949` (`superseded-by-finding`, by [FND-065015], overturned by promoted misalignment `MIS-000238` and non-member cross-check `GRV-024395`): its title and summary answered "No" to `TASK-020944`, contradicting its own item 1 and pinned `shrincs_keygen` (`impl/shrincs.py` L1721–1730; `bip-XXXX.md` L3058–3067). Under `TASK-020944`'s shared 32-bit boot PRNG premise, enumerating `2^32` PRNG states against published `pk_seed = seed[32:48]` recovers `sk_seed`, `sk_prf`, and the subsequent `opt_rand` (expected `~2^-96` false matches); that premise violates the CSRNG seed requirement (`bip-XXXX.md` L3029) rather than indicating a signing defect under an honest CSRNG seed.
  - `GRV-010829` (`superseded-by-finding`, by [FND-065135], overturned by promoted misalignment `MIS-000479` and non-member cross-check `GRV-027023`): under a hypothetical wrapper bug erasing the `0x00`/`0xFF` HMAC key pad, it misstated the required `sf_root` prefix as 7 zero bytes (`~2^-56` per key), overlooking offset 25 (`sf_root[7]` against the stateful `0x00` domain prefix). The exact 8-byte height-0 condition `sf_root[0:8] = 0x00^6 || b || 0x00` (`b in {0, 1}`, `~2^-63` per key, plus context and message alignment) is verified separately under accepted `[GRV-011084]` above.
  - `GRV-010395` (`superseded-by-finding`, by [FND-065045]): its body mischaracterizes deterministic stateless `slh_dsa_sign` as "substituting `pk_seed` for the randomizer" to permit offline grinding—whereas `impl/shrincs.py` L1629–1632 sets `opt_rand = pk_seed` inside `PRF_msg_sl(sk_prf, opt_rand, contextualized_msg)`, keeping `R` keyed by secret `sk_prf`—and asserts that forging a third message after two-message stateful leaf reuse still requires knowing `sk_prf` or obtaining a signature, whereas `shrincs_verify` (`impl/shrincs.py` L1943–1970) reads `R` verbatim from the signature so an adversary can search `(R', counter)` offline against the revealed component-wise minimum digit vector. Re-verifying the exact online pre-grinding vs. offline post-rollback bounds remains open for future leases.
  - `GRV-003742` (`superseded-by-finding`, by [FND-065013]): its multi-user and deterministic-vs-hedged `H_msg_sl` second-preimage resistance claims (`Q * max_u T_u / 2^175 <= Q / 2^135` classical, `~2^67.2` Grover) are excluded from `## Verified invariants` pending independent re-verification.
- **Downstream C, Rust, and as-deployed port parity**: All 40 member records audit R1 `SHRINCS.md` and `impl/shrincs.py` (matching `PIN-R4-bip` and `PIN-R4-bip-impl`); verifying parity of `H_msg_sl`/`H_msg_sf` outer tails and byte ordering, 8-byte big-endian `leaf_index` in both `H_msg_sf` hashes, `PRF_msg_sf` `0xFF^48` key padding, streaming HMAC `opad` cloning, and inner-to-outer SHA-256 context resets across `PIN-R4-libshrincs` (`main`), `PIN-R4-libshrincs-hgrind` (`hgrind-padding`), `PIN-R4-net-node`, `PIN-R4-net-wallet`, and other non-reference ports remains open. Because verifiers read `R` verbatim from the signature without `sk_prf`, deterministic signing known-answer tests—not verify-only suites—are required to catch signer-side `PRF_msg_sf` padding, XOR, or streaming-`opad` defects (`GRV-006066`, `GRV-010666`, `GRV-011084`).
- **Caller-enforced preconditions and direct internal-helper boundaries**: The shared `len(message) <= 2^61 - 384` byte cap is an unchecked caller precondition in R1 `shrincs_sign` (only `len(ctx) <= 255` has a runtime guard; `GRV-011055`), and direct calls to `slh_dsa_sign` or raw `PRF_msg_sl`/`PRF_msg_sf` bypass `shrincs_sign`'s cross-root `sf_root`/`sl_root` framing (`GRV-003746`, `GRV-011047`). Downstream bindings exposing lower-level primitives directly must enforce message-length, `Bytes[16]` `opt_rand`/`sk_prf` fixed-width, and root-framing preconditions explicitly.
- **Constant-time implementations and `sk_prf` midstate erasure**: Timing side-channel claims remain outside the review model for `PIN-R1-bip` and `PIN-R1-bip-impl` (unchanged in `PIN-R4-bip` and `PIN-R4-bip-impl`, `constant_time_claim: false`; `GRV-010675`). Any constant-time implementation or hardware engine caching the four `sk_prf` HMAC `ipad`/`opad` midstates must audit constant-time handling and zeroize those key-equivalent 32-byte states identically to `sk_prf`.
- **Intermittent hardware faults, custom FXMSS shapes, and extended vector coverage**: The IV-carry hardware fault analysis (`GRV-004042`) models only uniform every-call IV-reload omission rather than intermittent faults, and the 3-bit/5-bit cross-path `PRF` address Hamming minima (`GRV-003775`) cover only the 319 prescribed UXMSS/BXMSS shapes rather than custom FXMSS shapes. Official R1 signature vectors exercise only empty `ctx` and deterministic `opt_rand = None` (`FND-000154`), leaving non-empty `ctx` block boundaries (`len(ctx) = 5`, `14`, `255`), hedged `PRF_msg_sl`, and stateful retry-idempotency checks to extended cross-implementation test suites.
