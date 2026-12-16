---
id: "PIN-EXT-ext-golditree-bips"
type: "baseline-pin"
title: "ECC Primitives (Decaf448 Draft BIPs): BP-WG/bips golditree Decaf448 Schnorr drafts"
summary: "Exploratory community BIP drafts for Bitcoin Decaf448 Schnorr consensus and signing (bip-schnorr448sf.md, bip-schnorr448util.md, bip-golditree.md) at f0a434df688d."
key: "ext-golditree-bips"
baseline: "EXT"
role: "Exploratory (non-normative) Bitcoin Decaf448 Schnorr BIP drafts for comparative protocol review"
lane: "spec"
repo: "BP-WG/bips"
branch: "golditree"
commit: "f0a434df688dda169b894e5f37ddb7bd65920ae7"
object_format: "sha1"
paths:
  "bip-golditree.md": "669c87d0a9da1c4b1f1fd84786d8416bd8ede51c"
  "bip-schnorr448sf.md": "f0986d9d1f83e722cb301fcee5c70125d835bca6"
  "bip-schnorr448util.md": "3184cfc71e8fcdf87014d2abdae614371c491350"
license: "CC-BY-4.0"
license_paths:
  - "bip-golditree.md"
  - "bip-schnorr448sf.md"
  - "bip-schnorr448util.md"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: false
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
---

# PIN-EXT-ext-golditree-bips: ECC Primitives (Decaf448 Draft BIPs): BP-WG/bips golditree Decaf448 Schnorr drafts

Exploratory community BIP drafts from `BP-WG/bips` branch `golditree` (`bip-schnorr448sf.md`, `bip-schnorr448util.md`, `bip-golditree.md`, CC-BY-4.0) proposing consensus and wallet rules for 112-byte Decaf448 Schnorr signatures in Bitcoin. **Explicitly non-normative:** not part of SHRINCS BIP PR 2407 (`PIN-R4-bip`); pinned strictly for comparative security analysis of P-521 vs. Decaf448 consensus rules, sighash/challenge design, key derivation, and hybrid integration.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `BP-WG/bips` (branch `golditree`)
- Commit: `f0a434df688dda169b894e5f37ddb7bd65920ae7` (SHA-1)
- Role: Exploratory (non-normative) Bitcoin Decaf448 Schnorr BIP drafts for comparative protocol review
- Lane: `spec`
- License: `CC-BY-4.0`
- Verified file blobs: 3
- Constant-time claim: no (timing side-channel claims are out of scope while false, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/BP-WG/bips/tree/f0a434df688dda169b894e5f37ddb7bd65920ae7
- `bip-golditree.md`: https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-golditree.md
- `bip-schnorr448sf.md`: https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448sf.md
- `bip-schnorr448util.md`: https://github.com/BP-WG/bips/blob/f0a434df688dda169b894e5f37ddb7bd65920ae7/bip-schnorr448util.md
