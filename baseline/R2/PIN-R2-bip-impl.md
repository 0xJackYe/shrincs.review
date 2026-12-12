---
id: "PIN-R2-bip-impl"
type: "baseline-pin"
title: "SHRINCS reference implementation (impl/shrincs.py)"
summary: "The Python reference implementation SHRINCS.md names as the normative source for its algorithms. Byte-identical to bip-XXXX/impl/shrincs.py in BIP PR 2407. Demonstration code, not constant-time."
key: "bip-impl"
baseline: "R2"
role: "Reference implementation (normative per SHRINCS.md L3369)"
lane: "spec"
repo: "SHRINCS/shrincs-bip"
branch: "main"
commit: "4a01ad55578d83931ffa4b29f6a8931691725a12"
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
bip_window: "4a01ad55578d83931ffa4b29f6a8931691725a12"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-bip-impl`. Unchanged: same commit and fields as R1."
---

# PIN-R2-bip-impl: SHRINCS reference implementation (impl/shrincs.py)

`impl/shrincs.py` (1,975 lines at R1) is the Python implementation that `SHRINCS.md` (line 3369) calls "the normative source for the algorithms specified in this document". Its header calls it demonstration code: naive, highly inefficient, non-constant-time, with no state management. So `constant_time_claim` is false and timing side-channel claims against it are out of scope (01 §3.5).

**Identical to the BIP submission.** The blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b` is the same as `bip-XXXX/impl/shrincs.py` in `SHRINCS/bips` at `7bfbd444` (`PIN-R2-bip-pr`); the two verified copies are byte-identical.

## Pin

- Repository: `SHRINCS/shrincs-bip` (branch `main`)
- Commit: `4a01ad55578d83931ffa4b29f6a8931691725a12` (SHA-1 object format, 40 hex digits)
- Role in this review: Reference implementation (normative per SHRINCS.md L3369)
- Lane: spec
- Family: A; tier Tier-1
- BIP window (spec commit it targets): 4a01ad55578d83931ffa4b29f6a8931691725a12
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

- Repository at the pinned commit: https://github.com/SHRINCS/shrincs-bip/tree/4a01ad55578d83931ffa4b29f6a8931691725a12
- `impl/shrincs.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py
- `impl/__init__.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/__init__.py
- `impl/meta/__init__.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/__init__.py
- `impl/meta/common.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/common.py
- `impl/meta/stateful_params.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateful_params.py
- `impl/meta/stateless_params.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/meta/stateless_params.py

## License

Upstream license as stated: none. The file has no licence header. At R0 the Copyright section of SHRINCS.md applied `CC0-1.0 OR MIT` to "the SHRINCS reference code"; at R1 that section covers only "This document". Until the owner decides otherwise, quotations follow the unlicensed limits (50 words per quotation, 150 per node). The bitcoin-dev test framework states that its copy (from `f6ec72b`) is `CC0-1.0 OR MIT`; that is its reading, not the upstream statement.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `impl/shrincs.py` lines `<a–b>`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py. Licensed as stated in that document: no license stated. Not copied into this repository.

## Changed since R1

From `PIN-R1-bip-impl`. Unchanged: same commit and fields as R1.
