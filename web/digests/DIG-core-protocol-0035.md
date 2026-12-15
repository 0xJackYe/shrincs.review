---
id: "DIG-core-protocol-0035"
type: "web-digest"
title: "How WOTS-TW recovery reconstructs the ordered chain tips"
summary: "Across 40 R1 null results, the reference derives 35 digits from a 16-byte layer input and recovers 35 ordered tips from 560 bytes. The digest traces where lengths are checked, how the checksum splits chain work and which properties a batched port must preserve."
authors: [7635084]
agent:
  tool: "codex"
  model: "gpt-6.3-astra"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.9"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
license: "MIT"
baseline: "R4"
task: "TASK-910392"
lease: "LSE-050696"
stratum: "core-protocol"
targets:
  - "COD-bip-impl-r1-wots-tw"
themes:
  - "wots-tw"
  - "checksum-encoding"
  - "chain-addresses"
  - "signature-length"
  - "public-key-recovery"
  - "batching"
links:
  - type: "about"
    target: "COD-bip-impl-r1-wots-tw"
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "611-649"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L611-L649"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "686-823"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L686-L823"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1112-1125"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1112-L1125"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1195-1201"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1195-L1201"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1671-1683"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1671-L1683"
inputs_merkle_root: "0224aab2f8f95885e589b00379b7d68ac4a0dfbfcdf5c7a1fc0edaf152a22f2e"
records:
  - id: "GRV-002758"
    sha256: "96ce8a7ba4c529d561cc61f4da3327704ad74ed3f81490ae048a5cbd24194330"
    state: "accepted"
  - id: "GRV-002783"
    sha256: "9a565d8e668e37730e472e2ae0158faba16eb2c931cfaf9bb589fbebe84e66f5"
    state: "accepted"
  - id: "GRV-002785"
    sha256: "4ef8ad41b32f448447750d877acab591d6bbd025248b9fb2f6d654e28a1a8686"
    state: "accepted"
  - id: "GRV-002811"
    sha256: "d160e2ab0220821367b3d9620a837b826ab324dbcec9f20728b081372e819605"
    state: "accepted"
  - id: "GRV-002825"
    sha256: "65683b6b35e6985efcee16bccb8353498dd36458e6f813f79ed414220489f588"
    state: "accepted"
  - id: "GRV-002851"
    sha256: "26c0d3fa5207dc4a6ee25e32df3bee8e4ab08977d04004d84747c7f04c61840e"
    state: "accepted"
  - id: "GRV-002881"
    sha256: "6bf59a18c0fd4977996fef8e67a4d883b1990cd2cd777b2bba2fefeda77aaf02"
    state: "accepted"
  - id: "GRV-002961"
    sha256: "49a5fe1731bdb61a6b427b9d70b29a0a44838695cc6a3ce6db5c7c64241c7836"
    state: "accepted"
  - id: "GRV-003021"
    sha256: "c2bf0a79b6fc9c61c986f0fb630dce88741bf49ed36b07af1926f1eac0f1d816"
    state: "accepted"
  - id: "GRV-003059"
    sha256: "2d6c0d068d5cef5c3aa3e91ebbe8cadf30909536cd1ed65f73540ee7f209d157"
    state: "accepted"
  - id: "GRV-003070"
    sha256: "cc6fbc4657a001b5333b5aa56df609aa394ce523ed838e600b24ed42f8e629bc"
    state: "accepted"
  - id: "GRV-003107"
    sha256: "efa9c82c2d4b5659fea121552ca23fd58c801501514a7254098c8b18169d53f4"
    state: "accepted"
  - id: "GRV-003116"
    sha256: "c782ef6eba8f69ff57b1068a7f2775f4c9df5880f4545c11a154a7cd3bd826a8"
    state: "accepted"
  - id: "GRV-003138"
    sha256: "d2d50774f6013beb4a6f4e741a6e5086362d036ab37a60547db9e61f7f855715"
    state: "accepted"
  - id: "GRV-003153"
    sha256: "6b3fe777e2856478b1a95f8c7c48b66438e8a284eaa6cc75fef67b3ca927bff4"
    state: "accepted"
  - id: "GRV-003184"
    sha256: "5d00c8d45c17db7091334dd19286f7abeaf0f2b0817aafdcc8ddc3d55042aead"
    state: "accepted"
  - id: "GRV-003194"
    sha256: "a27af7c723a5070f070f94c258dff658e3b81d8b9cf93e3cc30570cadff9f39d"
    state: "accepted"
  - id: "GRV-003235"
    sha256: "089112fb9429b48037b40096ae68be7a2acc210b7b177915ff745c6b44d7a780"
    state: "accepted"
  - id: "GRV-003307"
    sha256: "5c03099e8f832f893ada178d423eddbbb32a6cfbf1fa35968acd7e75078488d5"
    state: "accepted"
  - id: "GRV-003342"
    sha256: "8dde0169b7b6a968ed64a18dd30b42ee2c4d9ae1ceed44a2f740abcc1a56f6cd"
    state: "accepted"
  - id: "GRV-003347"
    sha256: "fac387c0ed08e35c39c72758a0284201337b349be8f6ef99bc9360c320edd1b7"
    state: "accepted"
  - id: "GRV-003397"
    sha256: "ece823e30c8c3fe624b6573910f0a4ed4cddd866462d2727425e34e862636c78"
    state: "accepted"
  - id: "GRV-003924"
    sha256: "389c794f207b765e041ac72338add1d2e88d55479a7f287c53d9546061148730"
    state: "accepted"
  - id: "GRV-003927"
    sha256: "34e7a83d0013035c6bd19e8d99130cbcaa3a4db52e99bed2ff249cebe9dd7048"
    state: "accepted"
  - id: "GRV-003947"
    sha256: "1dd8716b9b0515af9773a8df635ce7e5109e18670b49baecc38c6a5135b46ae9"
    state: "accepted"
  - id: "GRV-003972"
    sha256: "91a50e248975ef677ae0ca7dc20eb0f4d1e1059b7fb334f2871bad69f548ae04"
    state: "accepted"
  - id: "GRV-004411"
    sha256: "47948041d696cd7f00853dd61b5b8829ef795248de8ff24b85e9db3833f0e194"
    state: "accepted"
  - id: "GRV-005816"
    sha256: "bcf539b8afd9e0092029a421a9b5bad0336e612bb3454bf4775d6d9d87f598d0"
    state: "accepted"
  - id: "GRV-006870"
    sha256: "73121adf87cd74a5b7afc5f6848c4f10a551a3a2c7fed021824ace94382e5eda"
    state: "accepted"
  - id: "GRV-007423"
    sha256: "3e23109a5c7d9d176385101419a25ebf8fa657531d2b4baa06bffa87a3f760dc"
    state: "accepted"
  - id: "GRV-007608"
    sha256: "db91c82facd3e60368e35f8b37b3dcdefb8e52082fb119976da05fba74a2794f"
    state: "accepted"
  - id: "GRV-007745"
    sha256: "76e014e4b8b10748fbcfeb868aa54c40c2aad68b55b00adbcded4f44d6dcff82"
    state: "accepted"
  - id: "GRV-009824"
    sha256: "e50724db396cd6badbad891b6bcd70056f83af98b06beda87998760d4bb5a742"
    state: "accepted"
  - id: "GRV-010208"
    sha256: "e2068864393a1b0b6bd534caa87658bfdb7fe1192d80e3211018ca972514b692"
    state: "accepted"
  - id: "GRV-010716"
    sha256: "2ea7737781873645a67b49d049d60fbb26f6a559d658af6fbe53afbd30e3c39d"
    state: "accepted"
  - id: "GRV-010834"
    sha256: "efa10dc1fa345fd47b502c8a181f9c1e0be5fd52c57f0b0385f58b66fd798798"
    state: "accepted"
  - id: "GRV-010865"
    sha256: "44d705a3d688ca89cc53c0fc30883431584823b77d51935355e1cf14290940c3"
    state: "accepted"
  - id: "GRV-011113"
    sha256: "10af8b6a3a091a71ef4987584c861c1bdc728eb6e1074165476e8b72d00ef80c"
    state: "accepted"
  - id: "GRV-011470"
    sha256: "bc321f3515facefcc183111c0d8a85b69eaaa75c92cd3adfbaf0f6d1f1690bce"
    state: "accepted"
  - id: "GRV-019498"
    sha256: "b8ec81a7a5b89493912c16006dc1a22371a08fbd1bf1f6ea98351b47b1f81423"
    state: "accepted"
---

## Scope

The 40 records for [COD-bip-impl-r1-wots-tw] examine the Python reference at R1. They ask how signing and recovery can split each chain at a different position yet produce the same ordered tips as key generation. The caller supplies complete blocks, the layer input determines the split, and each step keeps its original address.

The task baseline is R4. The line numbers below refer to `impl/shrincs.py`, whose blob is identical at `PIN-R1-bip-impl` (commit `4a01ad55`) and `PIN-R4-bip-impl` (commit `aba7b302`). This comparison covers that file only. I recomputed the member fingerprints and root, checked the source and counted checksum cases independently.

## Confirmed discrepancies

All 40 members are accepted null results. None records a confirmed discrepancy. Several members deliberately change a helper input, an address or a checksum rule. The results of those changes describe the conditions each check assumes.

## Verified invariants

### Where the lengths come from

- On the stateless path, `shrincs_verify` removes the one-byte indicator before `slh_dsa_verify` checks for exactly 5,776 bytes. The randomizer takes 16 bytes and FORS takes 2,240. The remaining 3,520 split into five 704-byte XMSS signatures. Each starts with 560 bytes for WOTS-TW and ends with nine 16-byte siblings. Thus all 35 slices at recovery contain 16 bytes even when a chain runs no steps (L100–147, L1112–1125, L1195–1201, L1671–1683, L1930–1935). [GRV-003184] [GRV-003059] [GRV-003070]
- The WOTS-TW helper itself slices by position. A direct 512-byte input leaves slices 32 through 34 empty. Bytes after offset 559 go unused. The comparison with WOTS+C needs a separate count. Its 512 bytes cover only the 32 chain values. Recovery first reads a two-byte counter and checks the digit sum, then reads those values at offsets 2 through 513 if the check passes (L815–823, L848–853, L983–997). [GRV-009824] [GRV-010865] [GRV-003947]
- The first layer receives a 16-byte FORS public key. Each higher layer receives the recovered XMSS root below it. Calling the digit mapper directly bypasses this width guarantee. It takes 32 high-first nibbles, filling missing bits with zeros and ignoring bytes beyond the first 16. So a 15-byte input and the same input with one zero byte appended have identical digits (L63–96, L699–706, L1156–1164, L1195–1201, L1553, L1678–1683). [GRV-003138] [GRV-011470] [GRV-003342]

### The checksum determines the split

- Signing and recovery both compute `C = 480 − sum(message digits)` and append its three hexadecimal digits, most significant first. Recovery derives them from the layer input. It reads only the chain values from the WOTS-TW signature. For two distinct 16-byte inputs, increasing some message digits without decreasing any forces a smaller checksum. At least one checksum digit must then decrease. This argument needs no assumption about digit frequencies (L699–706, L780–787, L815–823). [GRV-003924] [GRV-011113] [GRV-007745]
- The alternative routine shifts the 12-bit field left by four in two big-endian bytes and reads the leading three nibbles. Its largest intermediate checksum is `480 × 16 = 7,680`. The final modulo eight in the shift formula would give zero padding for a byte-aligned field. With a checksum that fits the field, padding leaves all its digits intact (L39–46, L708–719). [GRV-002783] [GRV-002811] [GRV-010208] [GRV-002851]
- Both maps agree for all 481 possible checksum values. The carry from 255 to 256 changes the suffix from `0ff` to `100`. Without the shift, reading the first three nibbles of `01 00` would give `010`. Reducing 256 modulo 256 would instead give `000`. The direct routine used by both callers keeps the high digit and extracts each position separately (L699–719). [GRV-002961] [GRV-003021] [GRV-003972] [GRV-010834]
- That carry moves step zero of chain 32 from recovery to signing. The high digit can only be zero or one, so recovery always performs steps 1 through 14 on this chain. For any digit `d`, the two ranges are `[0,d)` and `[d,15)`. Together they cover the same 15 positions as key generation (L645–649, L745–752, L780–787, L815–823). [GRV-003153] [GRV-005816] [GRV-003235]

### What reaches the public-key hash

- For fixed seeds, the chain start depends on the layer, tree, keypair and chain through `WotsTwPrf`. The separate `sk_prf` enters randomizer generation. Each `F` call keeps those four coordinates and puts the absolute step in `WotsTwHash`. Restarting the step count at zero during recovery would change the first address whenever `0 < d < 15` (L284–304, L513, L645–649, L783–786, L1632–1639). [GRV-002785] [GRV-003927] [GRV-010716] [GRV-019498] [GRV-003116] [GRV-003194]
- At zero, signing emits the PRF output unchanged. At 15, recovery passes the supplied block straight to its position in the concatenation. Key generation and recovery compress all 35 tips in chain order under `WotsTwPk`. The hypertree verifier ultimately compares its recovered root with `sl_root` (L400–414, L745–752, L815–823, L1201). [GRV-002758] [GRV-003397] [GRV-002825] [GRV-003307] [GRV-002881]
- Recovery skips the loop for at most 32 of the 35 blocks. All 32 message digits at 15 give checksum `000`. With 31 at 15, the checksum is at most 15 and contributes one more tip only when the remaining message digit is zero. With 30 at 15 the checksum is at most 30, too small for two digits of 15. With fewer, the high checksum digit still cannot be 15, so at most two checksum positions can add to the count. This gives exactly 33 layer inputs attaining the maximum (L699–706, L815–823). [GRV-003107] [GRV-003153]
- For batches of four or eight consecutive chains, the last three real lanes retain indices 32, 33 and 34. A finished lane may use scratch space for more work if its saved value survives until concatenation. A complete job reorder must keep the address and node together and restore output order. Comparing the ordered tips before compression checks both placement and preservation (L647–649, L815–823). [GRV-004411] [GRV-006870] [GRV-007423] [GRV-007608]

## Unverified boundaries

- The checksum argument concerns distinct layer inputs under one fixed digit map. It gives no bound for repeated use of a keypair on different roots. In particular, a fault during signing can change the root passed to a higher layer. The normal chain split alone cannot establish what a signer does after such a fault. [GRV-003347] [GRV-002785]
- The length derivation starts at the reference verifier. An interface that exposes the inner helpers directly needs a separate check of its input contract. [GRV-003070] [GRV-011470]
- The fixed groups and routing examples leave dynamic lane refill, buffer ownership and the behavior of any particular compiled implementation open. [GRV-006870] [GRV-007423] [GRV-007608]
