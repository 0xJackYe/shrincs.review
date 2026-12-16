---
id: "PIN-EXT-ext-fiat-crypto"
type: "baseline-pin"
title: "ECC Primitives (P-521 & Decaf448): mit-plv/fiat-crypto formally verified C field arithmetic"
summary: "Rocq/Coq-synthesized constant-time C field arithmetic for both NIST P-521 (2^521-1) and Curve448/Goldilocks (2^448-2^224-1) in mit-plv/fiat-crypto at 321c4f02cdf4."
key: "ext-fiat-crypto"
baseline: "EXT"
role: "Formal C field arithmetic reference for both NIST P-521 (2^521-1) and Curve448/Decaf448 (2^448-2^224-1)"
lane: "as-deployed"
repo: "mit-plv/fiat-crypto"
branch: "master"
commit: "321c4f02cdf48c55be224410468810315a126455"
object_format: "sha1"
paths:
  "COPYRIGHT": "7a4ccde9b54a313146c4116bfc31dcac9e1f1433"
  "fiat-c/src/p448_solinas_32.c": "6cb486f5e4c4b6eae3939761af8522f70a72d49d"
  "fiat-c/src/p448_solinas_64.c": "2601f44bcf5ca2315a3bb26206c7471234eb2a41"
  "fiat-c/src/p521_32.c": "7b1250690e4216d5e4c0a8adb8ded9a36131fed5"
  "fiat-c/src/p521_64.c": "43b049c20a78211563048490dcdfa0a04bd7a333"
license: "MIT OR Apache-2.0 OR BSD-1-Clause"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
citation:
  kind: "standards-bundle"
  nist_sp_800_186_url: "https://csrc.nist.gov/publications/detail/sp/800-186/final"
  nist_sp_800_186_doi: "https://doi.org/10.6028/NIST.SP.800-186"
  nist_sp_800_186_pdf_sha256: "53c7cf3340528aaa0a7bbeaef947f2099568192367d4341a7d4abceb55f78432"
  nist_fips_186_5_url: "https://csrc.nist.gov/publications/detail/fips/186/5/final"
  nist_fips_186_5_doi: "https://doi.org/10.6028/NIST.FIPS.186-5"
  nist_fips_186_5_pdf_sha256: "fbb9c7c2ba442f03c57b63b43c888311903c9d0f29f89b06efdebd9b619140c5"
  rfc_9496_url: "https://www.rfc-editor.org/rfc/rfc9496.txt"
  rfc_9496_txt_sha256: "d875c6e703827da487eae8f0656fd25e4a278f1dcb0f06041669adad27c03ff3"
---

# PIN-EXT-ext-fiat-crypto: ECC Primitives (P-521 & Decaf448): mit-plv/fiat-crypto formally verified C field arithmetic

Formally verified (Rocq/Coq) constant-time C field arithmetic synthesized by MIT PLV `fiat-crypto` for **both** candidate Bitcoin/SHRINCS upgrade curves: NIST P-521 (`fiat-c/src/p521_64.c`, `p521_32.c`) and Curve448/Goldilocks (`fiat-c/src/p448_solinas_64.c`, `p448_solinas_32.c`). Pinned read-only for campaign `ecc-primitives` (`campaigns/ecc-primitives/campaign.yaml`) to benchmark formal-verification readiness and differential correctness for Bitcoin Core C/C++ integration.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `mit-plv/fiat-crypto` (branch `master`)
- Commit: `321c4f02cdf48c55be224410468810315a126455` (SHA-1)
- Role: Formal C field arithmetic reference for both NIST P-521 (2^521-1) and Curve448/Decaf448 (2^448-2^224-1)
- Lane: `as-deployed`
- License: `MIT OR Apache-2.0 OR BSD-1-Clause`
- Verified file blobs: 5
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/mit-plv/fiat-crypto/tree/321c4f02cdf48c55be224410468810315a126455
- `COPYRIGHT`: https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/COPYRIGHT
- `fiat-c/src/p448_solinas_32.c`: https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p448_solinas_32.c
- `fiat-c/src/p448_solinas_64.c`: https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p448_solinas_64.c
- `fiat-c/src/p521_32.c`: https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_32.c
- `fiat-c/src/p521_64.c`: https://github.com/mit-plv/fiat-crypto/blob/321c4f02cdf48c55be224410468810315a126455/fiat-c/src/p521_64.c
