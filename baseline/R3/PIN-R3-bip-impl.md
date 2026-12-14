---
id: "PIN-R3-bip-impl"
type: "baseline-pin"
title: "SHRINCS reference implementation (impl/shrincs.py)"
summary: "The Python reference implementation named by the BIP as the normative source for its algorithms, pinned at SHRINCS/shrincs-bip aba7b30. Byte-identical (414ed01c) to bip-XXXX/impl/shrincs.py in PIN-R3-bip. Demonstration code, not constant-time."
key: "bip-impl"
baseline: "R3"
role: "Reference implementation (normative per bip-XXXX.md L3369)"
lane: "spec"
repo: "SHRINCS/shrincs-bip"
branch: "main"
commit: "aba7b302fbd97059a52f06c3feb2acde9d3f56e0"
object_format: "sha1"
paths:
  "impl/shrincs.py": "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
  "impl/__init__.py": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
  "impl/meta/__init__.py": "eb2ec2cc94b333d84eb7ec0bffa072390adb47b3"
  "impl/meta/common.py": "3f459567217102c53b6778f91086ca083ec665f6"
  "impl/meta/stateful_params.py": "e068dca0460b7ecc8f4a23d71c2a31e3a3c92747"
  "impl/meta/stateless_params.py": "6e3d4d0cd8d97ebdbac76b4baa942e643c795673"
license: "none stated"
family: "A"
tier: "Tier-1"
bip_window: "aba7b302fbd97059a52f06c3feb2acde9d3f56e0"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-14"
changed_since_previous: "From `PIN-R2-bip-impl` (`4a01ad5`): commit advanced 7 commits to `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (current `SHRINCS/shrincs-bip` `main`). Every `impl/**` blob is unchanged (`impl/shrincs.py` remains `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, byte-identical to `bip-XXXX/impl/shrincs.py` in `PIN-R3-bip`)."
---

# PIN-R3-bip-impl: SHRINCS reference implementation (impl/shrincs.py)

`impl/shrincs.py` (1,975 lines) is the Python implementation that `bip-XXXX.md` (line 3369) calls "the normative source for the algorithms specified in this document". Its header calls it demonstration code: naive, highly inefficient, non-constant-time, with no state management. So `constant_time_claim` is false and timing side-channel claims against it are out of scope (01 §3.5).

**Identical to the BIP submission.** All six `impl/**` blobs are unchanged between `4a01ad5` and `aba7b30`, and `impl/shrincs.py` (`414ed01cf03ab909cc4c3e1e248b890a33d9b04b`) is byte-identical to `bip-XXXX/impl/shrincs.py` in `PIN-R3-bip` (`SHRINCS/bips` at `7bfbd444`). This pin also includes `impl/meta/*.py`, which live in `SHRINCS/shrincs-bip` outside the 11-file BIP submission.

## Pin

- Repository: `SHRINCS/shrincs-bip` (branch `main`)
- Commit: `aba7b302fbd97059a52f06c3feb2acde9d3f56e0` (SHA-1 object format, 40 hex digits)
- Role in this review: Reference implementation (normative per `bip-XXXX.md` L3369)
- Lane: spec
- Family: A; tier Tier-1
- BIP window (spec commit it targets): `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `impl/shrincs.py` | `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` |
| `impl/__init__.py` | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` |
| `impl/meta/__init__.py` | `eb2ec2cc94b333d84eb7ec0bffa072390adb47b3` |
| `impl/meta/common.py` | `3f459567217102c53b6778f91086ca083ec665f6` |
| `impl/meta/stateful_params.py` | `e068dca0460b7ecc8f4a23d71c2a31e3a3c92747` |
| `impl/meta/stateless_params.py` | `6e3d4d0cd8d97ebdbac76b4baa942e643c795673` |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/shrincs-bip/tree/aba7b302fbd97059a52f06c3feb2acde9d3f56e0
- `impl/shrincs.py`: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py
- `impl/__init__.py`: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/__init__.py
- `impl/meta/__init__.py`: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/__init__.py
- `impl/meta/common.py`: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/common.py
- `impl/meta/stateful_params.py`: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateful_params.py
- `impl/meta/stateless_params.py`: https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/meta/stateless_params.py

## License

Upstream license as stated: none. The file has no licence header. At R0 the Copyright section of `SHRINCS.md` applied `CC0-1.0 OR MIT` to "the SHRINCS reference code"; from R1 on that section covers only "This document". Until the owner decides otherwise, quotations follow the unlicensed limits (50 words per quotation, 150 per node).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> Quoted from `SHRINCS/shrincs-bip` at commit `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`, `impl/shrincs.py` lines `<a–b>`, https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py. Licensed as stated in that document: no license stated. Not copied into this repository.

## Changed since R2

From `PIN-R2-bip-impl` (`4a01ad5`): commit moved 7 commits ahead to `aba7b302fbd97059a52f06c3feb2acde9d3f56e0`. All six `impl/**` blobs are byte-identical to R1 and R2, and `impl/shrincs.py` remains byte-identical to `bip-XXXX/impl/shrincs.py` in `PIN-R3-bip`.
