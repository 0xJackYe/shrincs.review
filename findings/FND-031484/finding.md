---
id: "FND-031484"
type: "finding"
title: "BIP shrincs-keys.svg labels key prefixes as valid SLH-DSA keys without non-standard parameter caveat"
summary: "In bip-XXXX/img/shrincs-keys.svg (bip-XXXX.md L2958), lines 34 and 84 label the 32-byte and 64-byte prefixes as a valid SLH-DSA public/secret key without qualifying that sl_root uses non-standard layer d-1=4 (h'=9) and is incompatible with all FIPS 205 SLH-DSA parameter sets."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R3"
task: "unsolicited-finding"
lease: "LSE-037426"
finding_type: "discrepancy"
claimed_severity: "low"
severity_argument: "Matches the low row of policy/severity.yaml: an unqualified claim in an embedded specification diagram (bip-XXXX/img/shrincs-keys.svg L34 and L84, newly pinned in PIN-R3-bip) that omits the non-standard parameter-set caveat stated in the immediately preceding prose (bip-XXXX.md L2948). Because line 2948 explicitly qualifies the 32-byte prefix as using SHRINCS's non-standard parameter set (d=5, h'=9, h=45, a=13, k=10), a careful reader of the prose will not pass sliced SHRINCS keys to a standard FIPS 205 library, keeping this at low severity."
claim: "In PIN-R3-bip (SHRINCS/bips at commit 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de), bip-XXXX/img/shrincs-keys.svg lines 34 and 84 (embedded at bip-XXXX.md line 2958) unconditionally label bytes 0..32 of the 48-byte SHRINCS public key as 'first 32 bytes: valid SLH-DSA public key' and bytes 0..64 of the 82-byte SHRINCS secret key as 'first 64 bytes: valid SLH-DSA secret key'. By contrast, bip-XXXX.md lines 413-420, 459, and 2948 specify that SHRINCS's stateless component uses a non-standard parameter set (d = SPHX_LAYER_COUNT = 5, h' = SPHX_XMSS_HEIGHT = 9, h = 45, a = 13, k = 10) not present in FIPS 205, and shrincs_keygen (bip-XXXX/impl/shrincs.py line 1725) derives sl_root at layer = SPHX_LAYER_COUNT - 1 = 4 (whereas FIPS 205 SLH-DSA-SHA2-128s uses d = 7, layer = 6 and SLH-DSA-SHA2-128f uses d = 22, layer = 21, h' = 3). Consequently, the 32-byte and 64-byte prefixes are not valid keys for any standardized FIPS 205 SLH-DSA parameter set."
targets:
  - "SPC-shrincs-keys"
  - "SPC-relation-to-slh-dsa"
  - "COD-bip-impl-shrincs-keygen"
  - "CON-shrincs-keys"
assumptions:
  - "Implementers inspecting bip-XXXX/img/shrincs-keys.svg alongside the SHRINCS key-encoding section compare the diagram labels against FIPS 205 SLH-DSA parameter sets and bip-XXXX/impl/shrincs.py."
  - "Static inspection of pinned blobs in PIN-R3-bip (SHRINCS/bips at 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de)."
evidence: "Direct inspection of PIN-R3-bip bip-XXXX/img/shrincs-keys.svg (blob faccb611e0b6c98d64b26383397bb8d87363ac98, L33-34 and L83-84), bip-XXXX.md (blob 1269d9fabe800d835f1cec0a09066c6c3a4cb763, L413-420, L459, and L2942-2958), and bip-XXXX/impl/shrincs.py (blob 414ed01cf03ab909cc4c3e1e248b890a33d9b04b, L1721-1730)."
finder_confidence: 0.99
prior_art: "Searched all merged findings, graveyard records, and open PRs for shrincs-keys.svg and 'valid SLH-DSA public key' (zero prior findings touch shrincs-keys.svg or any of the eight SVG figures newly pinned in PIN-R3-bip)."
pins:
  - pin: "PIN-R3-bip"
    path: "bip-XXXX/img/shrincs-keys.svg"
    blob: "faccb611e0b6c98d64b26383397bb8d87363ac98"
    lines: "33-34"
    symbol: "Public key annotation: 'first 32 bytes: valid SLH-DSA public key'"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/img/shrincs-keys.svg#L33-L34"
  - pin: "PIN-R3-bip"
    path: "bip-XXXX/img/shrincs-keys.svg"
    blob: "faccb611e0b6c98d64b26383397bb8d87363ac98"
    lines: "83-84"
    symbol: "Secret key annotation: 'first 64 bytes: valid SLH-DSA secret key'"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/img/shrincs-keys.svg#L83-L84"
  - pin: "PIN-R3-bip"
    path: "bip-XXXX.md"
    blob: "1269d9fabe800d835f1cec0a09066c6c3a4cb763"
    lines: "2942-2958"
    symbol: "SHRINCS key encoding prose noting non-standard parameter set and embedding shrincs-keys.svg"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md#L2942-L2958"
  - pin: "PIN-R3-bip"
    path: "bip-XXXX/impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1721-1730"
    symbol: "shrincs_keygen computing sl_root at SPHX_LAYER_COUNT - 1 = 4, SPHX_XMSS_HEIGHT = 9"
    permalink: "https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/impl/shrincs.py#L1721-L1730"
links:
  - type: "about"
    target: "SPC-shrincs-keys"
  - type: "about"
    target: "SPC-relation-to-slh-dsa"
  - type: "about"
    target: "COD-bip-impl-shrincs-keygen"
  - type: "about"
    target: "CON-shrincs-keys"
  - type: "cites"
    target: "PIN-R3-bip"
---

## What the text says

In `bip-XXXX.md` line 2948, the specification states that slicing off `sf_root` yields *"the public key produced by the SLH-DSA key-generation algorithm with the non-standard parameter set used by the stateless component"*, and line 2958 embeds `bip-XXXX/img/shrincs-keys.svg`. In `shrincs-keys.svg`, line 34 labels bytes `0..32` `first 32 bytes: valid SLH-DSA public key`, and line 84 labels bytes `0..64` `first 64 bytes: valid SLH-DSA secret key`.

## The issue

The figure omits the non-standard parameter-set qualifier. Because `shrincs_keygen` (`bip-XXXX/impl/shrincs.py` line 1725) derives `sl_root` at `layer = SPHX_LAYER_COUNT - 1 = 4` with `h' = 9` (`h = 45`, `d = 5`, `a = 13`, `k = 10`), the 32-byte and 64-byte prefixes do not match any standardized FIPS 205 SLH-DSA parameter set (`SLH-DSA-SHA2-128s` uses `d = 7`, `layer = 6`; `128f` uses `d = 22`, `layer = 21`, `h' = 3`).

## Does it matter

An implementer reading `shrincs-keys.svg` in isolation may assume the 32-byte public-key prefix or 64-byte secret-key prefix can be exported directly to a standard FIPS 205 SLH-DSA library for signing or verification. Because `layer` is hashed into every `ADRS`, any standard FIPS 205 verifier will reject signatures produced under `sl_root` (and vice versa).

## What would fix it

Update lines 34 and 84 of `bip-XXXX/img/shrincs-keys.svg` to read `first 32 bytes: stateless component public key (non-standard SLH-DSA params)` and `first 64 bytes: stateless component secret key (non-standard SLH-DSA params)` (matching `bip-XXXX.md` lines 2948 and 2956).

## Words I introduce

None.

## Technical details

Attribution (`PIN-R3-bip`, Template A):
> Quoted from `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX/img/shrincs-keys.svg` lines 33–34 and 83–84, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/img/shrincs-keys.svg. Licensed as stated in that document: no standalone license stated. Not copied into this repository.

> Quoted from `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX.md` lines 413–420, 459, and 2942–2958, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md. Licensed as stated in that document: `CC0-1.0 OR MIT`. Not copied into this repository.

> Quoted from `SHRINCS/bips` at commit `7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de`, `bip-XXXX/impl/shrincs.py` lines 1721–1730, https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX/impl/shrincs.py. Licensed as stated in that document: no standalone license stated. Not copied into this repository.

### 1. Exact mismatch between `shrincs-keys.svg` and FIPS 205 SLH-DSA

In `bip-XXXX/impl/shrincs.py` line 1725:
```python
sl_root = xmss_node(sk_seed, 0, SPHX_XMSS_HEIGHT, pk_seed, SPHX_LAYER_COUNT - 1, 0)
```
With SHRINCS's stateless parameters (`bip-XXXX.md` lines 415–420 and 459):
- `n = 16`, `lg_w = 4`, `d = SPHX_LAYER_COUNT = 5`, `h' = SPHX_XMSS_HEIGHT = 9`, `h = 45`, `a = SPHX_FORS_HEIGHT = 13`, `k = SPHX_FORS_COUNT = 10`.
- Every `ADRS` hashed inside `xmss_node` commits byte `0` to `layer = SPHX_LAYER_COUNT - 1 = 4`.

By contrast, the two 16-byte-security (`n = 16`) SHA-2 parameter sets standardized in FIPS 205 Table 2 are:
- `SLH-DSA-SHA2-128s`: `h = 63`, `d = 7` (`layer = 6`), `h' = 9`, `a = 12`, `k = 14`.
- `SLH-DSA-SHA2-128f`: `h = 66`, `d = 22` (`layer = 21`), `h' = 3`, `a = 6`, `k = 33`.

Even from the identical 48-byte seed `(sk_seed, sk_prf, pk_seed)`, `sl_root` differs between SHRINCS (`layer = 4`) and both FIPS 205 SHA2-128 parameter sets (`layer = 6` or `layer = 21`). Labeling the 32-byte and 64-byte prefixes unconditionally as `"valid SLH-DSA public key"` and `"valid SLH-DSA secret key"` in `bip-XXXX/img/shrincs-keys.svg` drops the crucial non-standard parameter qualification carefully included in `bip-XXXX.md` line 2948.
