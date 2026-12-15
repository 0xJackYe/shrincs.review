---
id: "EXP-02-trace-a-shrincs-signature-size"
type: "explainer"
title: "Trace a SHRINCS signature size from R0 to R4: find 5,777 bytes, recount it, and update the citation"
summary: "Worked example: the 5,777-byte stateless SHRINCS signature. Where the R4 BIP prints it (Overview L88, Rationale L185, Derived Constants L455), a byte count from six parameters, its R0 lines (L86, L183, L439) and why only the lines moved. Exercise with answer: the 4,619-byte stateful maximum."
authors: [289396684]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.6"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-15"
baseline: "R4"
license: "MIT"
pins:
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "44-89"
    symbol: "Overview: two components; size table (public key 48, stateful 548 - 4619, stateless 5777) at L82-88"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L44-L89"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "185"
    symbol: "Rationale, Why not use a standardized SLH-DSA parameter set?: 7,856 bytes for SLH-DSA-SHA2-128s against 5777"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L185"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "399-422"
    symbol: "Parameters: Stateful Parameters (L399-408) and Stateless Parameters (L409-422)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L399-L422"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "423-462"
    symbol: "Derived Constants: Stateful Constants (L428-438) and Stateless Constants (L439-462)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L423-L462"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1538-1553"
    symbol: "wots_tw_sign: one 16-byte value per chain, WOTS_TW_CHAIN_COUNT chains"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1538-L1553"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1770-1794"
    symbol: "wots_c_sign: 2-byte counter followed by WOTS_C_CHAIN_COUNT chain values"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1770-L1794"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "1993-2012"
    symbol: "xmss_sign: WOTS-TW signature followed by SPHX_XMSS_HEIGHT path nodes"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L1993-L2012"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2104-2122"
    symbol: "hypertree_sign: SPHX_LAYER_COUNT layer signatures concatenated"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2104-L2122"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2409-2445"
    symbol: "fxmss_sign: WOTS+C signature followed by leaf_depth path nodes"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2409-L2445"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2674-2694"
    symbol: "fors_sign: for each of SPHX_FORS_COUNT trees, one secret value then SPHX_FORS_HEIGHT path nodes"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2674-L2694"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2822-2874"
    symbol: "slh_dsa_sign: randomizer R, then FORS signature, then hypertree signature"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2822-L2874"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2901-2915"
    symbol: "slh_dsa_verify: exact SPHX_SIGNATURE_SIZE length check and the three slices"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2901-L2915"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "3139-3237"
    symbol: "shrincs_sign: stateless output is one indicator byte (FXMSS_HEIGHT) plus the SLH-DSA signature (L3212); stateful header (L3233-3237)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3139-L3237"
  - pin: "PIN-R4-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "3244-3339"
    symbol: "shrincs_verify: indicator byte, stateless hand-off (L3296-3298), stateful length checks (L3303-3319)"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3244-L3339"
links:
  - type: "explains"
    target: "CON-shrincs"
  - type: "explains"
    target: "CON-digital-signature"
  - type: "explains"
    target: "SPC-overview"
  - type: "cites"
    target: "SPC-derived-constants"
    note: "the R1 extent it records (L423-462) is the same at R4; this module gives the R0 extent (L407-446)"
  - type: "cites"
    target: "SPC-stateless-parameters"
    note: "the six stateless parameters the count starts from"
  - type: "cites"
    target: "GRV-002564"
    note: "R1 byte offsets 1, 17 and 2257 of a stateless signature; re-derived here from the R4 text, with the R0 and R4 locations added"
  - type: "cites"
    target: "GRV-000714"
    note: "R1 stateful size formula by depth; the exercise reuses it and adds the 17-byte steps as a cross-check"
  - type: "cites"
    target: "GRV-002968"
    note: "the 4,620 to 5,776 length gap is rejected for every indicator; the exercise computes the gap"
  - type: "cites"
    target: "EXP-01-tripwire-and-shrincs-signing-modes"
    note: "the same 5,777 bytes as a 5,778-byte node witness element (hash type byte added)"
---

# Trace a SHRINCS signature size across two revisions

**Short answer.** A stateless SHRINCS signature is **5,777 bytes** at both R0 and R4. The number, its formula and all six parameters behind it are the same in both revisions. What changed is where the number is printed: another repository, another file name, another commit, and line numbers moved by 2 in the Overview and by 16 in Derived Constants. So a citation that gives only a file and a line number is wrong at R4, even though the number in it is still right.

This module uses that one figure as a worked example. It shows where R4 prints the figure, how to recount it from the parameters byte by byte, where R0 printed it, and how to check a size citation and update it when the baseline changes. The exercise asks you to do the same for the largest stateful signature, 4,619 bytes, and the answer key follows it.

**Learning goals.** After this module you can:

1. find every place a revision prints a size, by searching for the constant's name, not for the number or a line;
2. recount 5,777 from the six stateless parameters, and match each field to the signing code that writes it;
3. tell a change of value from a change of location when you compare two pins;
4. write a size citation that another reader can check at the pinned commit.

## Sources and revisions

| Baseline | Pin | Repository and commit | File and blob | Length |
|---|---|---|---|---|
| R4 (current) | `PIN-R4-bip` | `SHRINCS/bips` at `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de` | `bip-XXXX.md`, blob `1269d9fa`, header `Version: 0.2.0` | 3,447 lines |
| R0 (historical) | `PIN-R0-bip` | `SHRINCS/shrincs-bip` at `5a6878a03bb9e7be713b310f3d7ca31d8a05ec14` | `SHRINCS.md`, blob `0aa1d997` | 3,310 lines |

All line numbers are my own counts of the two blobs named above. I checked both blob ids against the pin files before counting.

The `pins` list of this record holds R4 entries only. The checker requires every `pins` entry to belong to the record's own baseline (rule `pin.baseline-mismatch`), so R0 appears here as commit-pinned links in the text.

Reading tip: GitHub may open a `.md` file rendered, without line numbers and with the comment markers hidden. If so, add `?plain=1` before the line anchor, for example `bip-XXXX.md?plain=1#L88`.

## Terms

| Term | Meaning here | Concept record |
|---|---|---|
| Digital signature, signature size | The byte string that signing outputs and verification reads. For SHRINCS its length depends on the parameters and the signing path, never on the message | [`CON-digital-signature`](../../graph/concepts/CON-digital-signature.md) |
| SHRINCS | One 48-byte public key with two signing components; a signature from either one verifies | [`CON-shrincs`](../../graph/concepts/CON-shrincs.md) |
| Stateless component | SLH-DSA with a non-standard parameter set (budget 2^40) | [`CON-slh-dsa`](../../graph/concepts/CON-slh-dsa.md) |
| `n = 16` | Every hash output, seed and randomizer in SHRINCS is 16 bytes (R4 L415) | [`CON-tweakable-hash`](../../graph/concepts/CON-tweakable-hash.md) |
| FORS | The few-time signature on the message digest: `k` trees of height `a` | [`CON-fors`](../../graph/concepts/CON-fors.md) |
| Hypertree, XMSS layer | `d` layers; each layer is a Merkle tree of height `h'` with a one-time key at each leaf | [`CON-hypertree`](../../graph/concepts/CON-hypertree.md) |
| WOTS-TW | The one-time signature inside each XMSS layer: one 16-byte value per chain | [`CON-wots-tw`](../../graph/concepts/CON-wots-tw.md), [`CON-wots`](../../graph/concepts/CON-wots.md) |
| Authentication path | One 16-byte sibling node for each tree level between the leaf and the root | [`CON-merkle-tree`](../../graph/concepts/CON-merkle-tree.md) |
| Indicator byte | First byte of every SHRINCS signature: 255 (`FXMSS_HEIGHT`) for stateless, otherwise the stateful leaf's height (R4 L3250-3252) | [`CON-shrincs`](../../graph/concepts/CON-shrincs.md) |
| Stateful component (exercise only) | FXMSS, a Merkle tree of WOTS+C one-time keys whose shape the signer chooses | [`CON-fxmss`](../../graph/concepts/CON-fxmss.md), [`CON-wots-c`](../../graph/concepts/CON-wots-c.md), [`CON-stateful-hbs`](../../graph/concepts/CON-stateful-hbs.md) |
| Derived constant | An upper-case name whose value the spec computes from the parameters, with its formula, in the Derived Constants tables | spec-section records `SPC-derived-constants`, `SPC-stateless-parameters` |

## 1. Where R4 prints 5,777

**Search by name, not by number.** In the raw Markdown each generated number sits between two HTML comments that name it, `<!-- CONST START SHRINCS_SL_SIGNATURE_SIZE -->` and `<!-- CONST END SHRINCS_SL_SIGNATURE_SIZE -->`. A rendered page hides these comments. When I searched the raw R4 text for `SHRINCS_SL_SIGNATURE_SIZE`, I found three places that print the value:

| # | Where in R4 | Line | What the line says |
|---|---|---|---|
| 1 | Overview, size table | [L88](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L88) | Stateless signature: 5777 bytes (the 48-byte public key is on L86, and the stateful range 548 - 4619 is on L87) |
| 2 | Rationale, "Why not use a standardized SLH-DSA parameter set?" | [L185](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L185) | From 7,856 bytes for SLH-DSA-SHA2-128s down to 5777, "a reduction of 26%" |
| 3 | Derived Constants, Stateless Constants | [L455](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L455) | Value 5777, formula `1 + SPHX_SIGNATURE_SIZE` |

The same name also occurs in code at L3157, L3185 and L3264. Those lines use it as a type or a length bound and do not print the number.

Two search traps:

- The spec writes the number as `5777` with no thousands separator. A search for `5,777` finds nothing in the raw R4 text.
- The Overview says *what* the size is. Only Derived Constants says *why* it is that size. When a claim depends on the size, cite the Derived Constants row (formula and value) and use the Overview row as a summary.

The markers show which constant a printed number is meant to be. They do not prove the arithmetic. R0's pin record describes `pydoc_insert.py` as the script that copies functions and constants from the reference implementation into the Markdown. A copied number is only as right as the constant it was copied from, so recounting is the only real check.

For the 26% on L185: (7,856 − 5,777) / 7,856 = 2,079 / 7,856 ≈ 0.265, which rounds to 26%. The BIP does not derive 7,856 (the size of SLH-DSA-SHA2-128s), so I take that number as printed.

## 2. Recount 5,777 byte by byte

Start from the parameters, not from the derived values. Stateless Parameters, R4 [L415-420](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L415-L420):

| Parameter (FIPS 205 name) | Value | Line |
|---|---|---|
| `n` (not a named SHRINCS parameter) | 16 | L415 |
| `WOTS_TW_CHAIN_BITS` (`lg_w`) | 4 | L416 |
| `SPHX_LAYER_COUNT` (`d`) | 5 | L417 |
| `SPHX_XMSS_HEIGHT` (`h'`) | 9 | L418 |
| `SPHX_FORS_HEIGHT` (`a`) | 13 | L419 |
| `SPHX_FORS_COUNT` (`k`) | 10 | L420 |

Then follow the Stateless Constants table down. At each step I give the spec's row and the signing code that writes those bytes:

```
Step  Quantity                          Arithmetic                                  Bytes   R4 row  Code that writes it
A     WOTS-TW message chains (len1)     ceildiv(128, 4) = 32                            -   L445
B     checksum maximum                  32 x (2^4 - 1) = 32 x 15 = 480                  -   L446
C     checksum chains (len2)            480 needs 9 bits (256 <= 480 < 512);            -   L447
                                        ceildiv(9, 4) = 3
D     chains per WOTS-TW key (len)      32 + 3 = 35                                     -   L448
E     WOTS-TW signature                 35 x 16                                       560   L449    wots_tw_sign L1548-1553
F     one XMSS layer                    560 + 9 x 16 = 560 + 144                      704   L450    xmss_sign L2006-2012
G     hypertree (5 layers)              5 x 704                                     3,520   L451    hypertree_sign L2114-2122
H     FORS (10 trees)                   10 x (1 secret + 13 path nodes) x 16
                                        = 16 x 10 x (13 + 1)                        2,240   L453    fors_sign L2682-2694
I     SLH-DSA signature                 16 (randomizer R) + 2,240 + 3,520           5,776   L454    slh_dsa_sign L2874
J     stateless SHRINCS signature       1 (indicator byte) + 5,776                  5,777   L455    shrincs_sign L3212
```

Notes on the steps:

- **C** is the only step that is not a plain product. Row L447 describes it in words ("the minimum number of bits needed to represent" 480, divided by 4, rounded up). 480 is `111100000` in binary, which is 9 bits.
- **H**: each FORS tree contributes its revealed secret value and 13 sibling nodes, so 14 values of 16 bytes. In the code these are `preimage` and the 13-entry `auth_path` (L2686-2693).
- **I**: `R` comes from `PRF_msg_sl`, which returns `Bytes[16]` (L1097). `slh_dsa_sign` returns `R + fors_signature + hypertree_signature` (L2874), and its description lists the same three parts in the same order (L2832-2833).
- **J**: the stateless path of `shrincs_sign` returns `to_bytes(FXMSS_HEIGHT, 1)` followed by the SLH-DSA signature (L3212). `FXMSS_HEIGHT` is 255 (L405), so the first byte of every stateless signature is 255.

**One-line cross-check.** Factor out the 16: 16 × (1 + k(a + 1) + d(len + h')) = 16 × (1 + 10 × 14 + 5 × (35 + 9)) = 16 × (1 + 140 + 220) = 16 × 361 = 5,776. Add the indicator byte and you get 5,777.

**Byte map** (offsets from 0, inclusive):

| Bytes | Field | Size |
|---|---|---|
| 0 | indicator byte, value 255 | 1 |
| 1-16 | randomizer `R` | 16 |
| 17-2256 | FORS signature, 10 blocks of 224 | 2,240 |
| 2257-5776 | hypertree signature, 5 layers of 704 (560 WOTS-TW + 144 path) | 3,520 |
| | **total** | **5,777** |

**The verifier counts the same way.** `shrincs_verify` sends `signature[1:]` to `slh_dsa_verify` when the indicator is 255 (L3296-3298). `slh_dsa_verify` returns false unless that remainder is exactly `SPHX_SIGNATURE_SIZE` bytes (L2910). It then cuts it at 16 and at 16 + 2,240 = 2,256 (L2913-2915). With the indicator byte counted, those cuts fall at offsets 17 and 2257, as in the byte map. `GRV-002564` recorded the same offsets at R1.

## 3. Where R0 printed it, and what changed

Search the R0 text in the same way, by name:

| Place | R0 `SHRINCS.md` (5a6878a) | R4 `bip-XXXX.md` (7bfbd44) | Shift | Value |
|---|---|---|---|---|
| Overview heading | [L42](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L42) | [L44](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L44) | +2 | |
| Overview, stateless row | [L86](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L86) | [L88](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L88) | +2 | 5777 |
| Rationale sentence | [L183](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L183) | [L185](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L185) | +2 | 5777, 26% |
| Stateless Parameters | [L393-406](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L393-L406) | [L409-422](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L409-L422) | +16 | 16, 4, 5, 9, 13, 10 |
| Derived Constants heading | [L407](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L407) | [L423](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L423) | +16 | |
| `SPHX_SIGNATURE_SIZE` row | [L438](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L438) | [L454](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L454) | +16 | 5776 |
| `SHRINCS_SL_SIGNATURE_SIZE` row | [L439](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L439) | [L455](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L455) | +16 | 5777 |
| `slh_dsa_verify` length check | [L2815](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L2815) | [L2910](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2910) | +95 | 5776 |
| `shrincs_sign` stateless return | [L3103](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L3103) | [L3212](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L3212) | +109 | 1 + 5776 |

**Did the size change? No.** I compared the two texts line by line:

- **Parameters and Derived Constants** (R0 L377-446 against R4 L393-462): identical, every value and every formula. So the recount in section 2 holds unchanged at R0.
- **Overview** (R0 L42-87 against R4 L44-89): two sentences are reworded (R4 L52 and L73: "uses" becomes "use", "corrupted" becomes "uncertain", and the three public-key parts are named). Neither touches a size, and the size table is the same.
- **Signing code**: `slh_dsa_sign` and the stateless return of `shrincs_sign` are the same lines. `fors_sign` was rewritten: R0 appends each value to one byte string (R0 L2593-2599), while R4 builds a list per tree (L2682-2694). Both write one secret value and then 13 path nodes per tree, in the same order. A change in the code is not a change in the size, so check the output layout and not the code's shape.

**Why the lines moved.** Each shift has a cause you can see in the diff:

| Cause | Lines | Running shift |
|---|---|---|
| Header gains `Discussion:` and `Version: 0.2.0` | R4 L14-15 | +2 (applies to the Overview and Rationale) |
| "Why statefulness?" becomes "Why combine stateful and stateless signatures?" and gains two paragraphs on the recovery path | R0 L285, R4 L287; new text R4 L297-310 (two paragraphs and their blank lines) | +16 |
| "Isn't statefulness unsafe?" gains a paragraph on disabling the stateful component | R4 L321-322 | +18 |
| "Does FXMSS have a big enough signature budget?" condenses three lines into one | R0 L344-346, R4 L362 | +16 (applies to Parameters and Derived Constants) |

Further down, more edits add up to the +95 and +109 in the code. No single offset is safe for the whole file. **Re-locate each figure by its name.**

**The checkpoint in between.** R1's `SHRINCS.md` at `4a01ad55578d83931ffa4b29f6a8931691725a12` (`PIN-R1-bip`) has the same 3,447 lines as R4's `bip-XXXX.md`. When I diffed the two, ten lines differed, and each one only changes a relative link path: eight images (for example L843), the `state.md` link (L3000) and the `shrincs.py` link (L3369). So all of the movement happened between R0 and R1. The records `SPC-derived-constants` (L423-462) and `SPC-stateless-parameters` (L409-422) give R1 extents that are also correct at R4. `SPC-overview` keeps its R0 extent, L42-87. At R4 the Overview is L44-89.

**Two ways an old citation can fail without looking broken.**

- *Same name, different commit.* R0 has a second pin with the same file name: `PIN-R0-bip-snapshot`, `SHRINCS/bips` at `f399161242684e1133a0decfb80d6f14b090a1a9`, `bip-XXXX.md` (blob `34ce7e82`), 3,310 lines. That file prints 5777 on L86 and L439, the R0 positions. So "`bip-XXXX.md` L439" points to the stateless size row at that commit, but to the heading `#### Stateless Constants` at R4.
- *Right number, wrong line.* Carry "L86: stateless signature 5,777 bytes" into R4 by line number alone, and R4 L86 is the row `| Public key | 48 bytes |`. Carry "L439" and you land on the heading above. Neither line is empty or shows an error, so the mistake is only visible if you read the line.

## 4. Checklist: verify a size citation, then update it

1. **Read the coordinates**: repository, commit, path, line(s), value and, if given, the pin id. Without a commit the citation cannot be checked (see the `bip-XXXX.md` case above).
2. **Open the raw text at that commit** and confirm that the line holds the value and the constant marker you expect.
3. **Recount from the parameters at that commit** (section 2). If your count and the printed value differ, you have found a spec defect, not a citation problem. Report it.
4. **Compare blob ids** for the path in the old and new pin files. If they are equal, the lines are equal and you are done. Here they differ (`0aa1d997` against `1269d9fa`), and so do the repository and the file name.
5. **Re-locate by name** at the new commit (`SHRINCS_SL_SIGNATURE_SIZE`). Do not add a fixed offset.
6. **Check that value, formula and parameters did not change**, either by diffing the sections or by recounting.
7. **Rewrite the citation** in full and name the pin. If the claim is about the old revision, keep the old citation as history, labelled with its baseline.
8. **In a record's front matter**, cite only pins of the record's own baseline. Older revisions go in the text.

**Worked update.**

```
Before (R0): SHRINCS/shrincs-bip @ 5a6878a03bb9e7be713b310f3d7ca31d8a05ec14, SHRINCS.md
             L86 (Overview) and L439 (SHRINCS_SL_SIGNATURE_SIZE): 5,777 bytes
After  (R4): SHRINCS/bips @ 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de, bip-XXXX.md (blob 1269d9fa, PIN-R4-bip)
             L455 SHRINCS_SL_SIGNATURE_SIZE = 1 + SPHX_SIGNATURE_SIZE = 1 + 5,776 = 5,777 bytes
             (also printed in the Overview, L88, and the Rationale, L185)
Change:      none in value, formula or parameters; location only (+2 / +16 lines, new repository and file name)
```

## 5. Exercise: trace the largest stateful signature

The Overview's stateful row gives a range. Trace its upper end, `SHRINCS_SF_SIGNATURE_SIZE_MAX`, the same way. Use only the two pinned texts.

1. Find every line in R4 that prints its value. Leave out code that only uses the name.
2. Recount it byte by byte from the Stateful Parameters (R4 L399-408) and the Stateful Constants. For each field, name the line of signing code that writes it. Draw the byte map.
3. Give its R0 lines. Did the value, the formula or a parameter change?
4. Someone's note says: "largest stateful signature: 4,619 bytes (SHRINCS.md L421)". What is on R4 `bip-XXXX.md` L421? Rewrite the note for R4.
5. Stateful signatures grow by 16 bytes for each extra level of leaf depth, but some steps add 17 bytes. Which steps, and why? Use them to check 4,619 a second way, starting from the 548-byte minimum. Last, how many bytes separate the largest stateful signature from a stateless one, and how many lengths lie between them?

Try it before reading on.

## 6. Answer key

**1. Where R4 prints it.** Two lines: the Overview stateful row, [L87](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L87) ("548 - 4619 bytes"), and the Stateful Constants row, [L437](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L437). The name also occurs at L3158, L3186, L3265 and L3303, but those lines are code and comments that use it as a bound.

**2. Recount.** Parameters: `WOTS_C_CHAIN_COUNT` = 32 (L404), `FXMSS_HEIGHT` = 255 (L405), `FXMSS_INDEX_BITS` = 64 (L407), and 16-byte hashes throughout.

```
Quantity                          Arithmetic                                   Bytes   R4 row  Code that writes it
WOTS+C chain values               32 x 16                                        512   L432    wots_c_sign L1784-1794
WOTS+C signature                  2 (grinding counter) + 512                     514           wots_c_sign L1794: to_bytes(counter, 2) + chains
FXMSS path, deepest leaf          255 levels x 16                              4,080           fxmss_sign L2437-2445 (one node per level of leaf_depth)
FXMSS signature, maximum          2 + 512 + 16 x 255                           4,594   L435    fxmss_sign L2445
indicator byte                    leaf height; 0 for depth 255                     1           shrincs_sign L3237
randomizer R                                                                      16           shrincs_sign L3221, L3237
leaf index                        ceildiv(min(255, 64), 8) = ceildiv(64, 8)        8           shrincs_sign L3235
stateful SHRINCS signature, max   1 + 16 + 8 + 4,594                           4,619   L437    shrincs_sign L3237
```

Byte map: 0 indicator (value 0); 1-16 `R`; 17-24 leaf index; 25-26 counter; 27-538 the 32 chain values; 539-4618 the 255 path nodes. The verifier reads the same fields: `R` at `signature[1:17]` (L3306), the index width (L3309), the length range (L3303), and an FXMSS part of exactly `2 + 512 + 16 × depth` bytes (L3319).

**3. R0.** Overview stateful row [L85](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L85). Stateful Constants: `SHRINCS_SF_SIGNATURE_SIZE_MAX` [L421](https://github.com/SHRINCS/shrincs-bip/blob/5a6878a03bb9e7be713b310f3d7ca31d8a05ec14/SHRINCS.md#L421), `FXMSS_SIGNATURE_SIZE_MAX` L419 and `WOTS_C_CHAINS_SIZE` L416. Parameters: L388, L389 and L391. Nothing changed: these lines are inside the range R0 L377-446 that is identical to R4 L393-462. The stateful encoding lines are also identical (R0 L3126 and L3128, R4 L3235 and L3237). The shifts are +2 (Overview) and +16 (constants), for the reasons in section 3.

**4. The stale note.** R4 L421 is a blank line, between the end of the Stateless Parameters table (L420) and the Derived Constants heading (L423). Rewritten:

```
Largest stateful SHRINCS signature: 4,619 bytes.
SHRINCS/bips @ 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de, bip-XXXX.md (PIN-R4-bip, blob 1269d9fa),
L437: SHRINCS_SF_SIGNATURE_SIZE_MAX = 1 + 16 + 8 + FXMSS_SIGNATURE_SIZE_MAX = 1 + 16 + 8 + 4,594.
Also in the Overview, L87. At R0 (SHRINCS/shrincs-bip @ 5a6878a, SHRINCS.md) the same row was L421.
```

**5. The 17-byte steps, a second check, and the gap.** At leaf depth `d` the size is 1 + 16 + ceildiv(min(d, 64), 8) + 514 + 16d (from L3235 and L3319). The index width is 1 byte for depths 1-8, 2 bytes for 9-16, and so on up to 8 bytes from depth 57. It stops growing there, because `min(d, 64)` caps it at 64 bits. So the size grows by 17 bytes at the seven steps 8→9, 16→17, 24→25, 32→33, 40→41, 48→49 and 56→57 (for example 660 → 677 from depth 8 to 9), and by 16 bytes at every other step.

Second check, from the minimum (L436: 1 + 16 + 1 + 530 = 548 at depth 1): 548 + 254 × 16 + 7 × 1 = 548 + 4,064 + 7 = 4,619. That matches L437.

Gap: 5,777 − 4,619 = 1,158 bytes. The lengths 4,620 to 5,776 (1,157 of them) belong to neither path. The L437 row itself requires the stateful maximum to stay below `SHRINCS_SL_SIGNATURE_SIZE`, so that the two kinds of signature can be told apart by length. `GRV-002968` confirms that R1 rejects every length in that gap, whatever the indicator.

## 7. Outside this module

This module covers reading and counting only. Out of scope: whether the parameters are secure, signing and verification correctness, the size of SLH-DSA-SHA2-128s (taken from L185 as printed), node and wallet encodings (on the node a hash type byte makes the element 5,778 bytes; see `EXP-01-tripwire-and-shrincs-signing-modes`), other implementations, and the drafting repository head tracked as `PIN-R4-bip-src`, whose text I did not read for this module.

## Related records

- `SPC-overview`: the Overview as a spec section, pinned at R0 L42-87. At R4 the section is L44-89.
- `SPC-derived-constants`, `SPC-stateless-parameters`: R1 extents that also hold at R4. This module gives their R0 positions (L407-446 and L393-406).
- `GRV-002564`: the stateless offsets 1, 17 and 2257 at R1. Section 2 derives the same offsets from the R4 text.
- `GRV-000714`: the stateful size formula by depth at R1. The exercise reuses it and adds the 17-byte steps as an independent check.
- `GRV-002968`: the length gap between the two paths is rejected at R1.
- `EXP-01-tripwire-and-shrincs-signing-modes`: the same signature sizes as node witness elements.
