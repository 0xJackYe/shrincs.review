---
id: "PIN-EXT-ext-aws-lc-p521"
type: "baseline-pin"
title: "ECC Primitives (P-521): aws/aws-lc Fiat-Crypto-backed constant-time C/C++ P-521"
summary: "Production constant-time C/C++ NIST P-521 (secp521r1) implementation in aws/aws-lc at 3b08e1a90393, backed by Fiat-Crypto p521_64.h/p521_32.h field arithmetic."
key: "ext-aws-lc-p521"
baseline: "EXT"
role: "Primary C/C++ production reference implementation of NIST P-521 (Fiat-Crypto backed)"
lane: "as-deployed"
repo: "aws/aws-lc"
branch: "main"
commit: "3b08e1a903935429bbcaeb7d7f16f137b216406e"
object_format: "sha1"
paths:
  "LICENSE": "84460bca2f5d8d0bd19a6641e4af59ac7f8a8c4e"
  "crypto/fipsmodule/ec/ec.c": "48aa4c00fa08c3c718f8f5919bba796dfbbc16ee"
  "crypto/fipsmodule/ec/ec_test.cc": "aad9d26893a18dffd9643ac5bd9ea52174f43d58"
  "crypto/fipsmodule/ec/internal.h": "89601332cdf4a3365e56f558497679ef0cdbe817"
  "crypto/fipsmodule/ec/p521.c": "de08f4e0f93c86e37b804bd96749efac50917b8f"
  "crypto/fipsmodule/ec/p521_table.h": "db747f2165c1c73a0ca3624307e552dae7416345"
  "third_party/fiat/LICENSE": "70cae03773c68f43a4adc7b1b0421915f5527f13"
  "third_party/fiat/p521_32.h": "591413ad1fff181c8f9dcab9f497ea7456c9ffd2"
  "third_party/fiat/p521_64.h": "914bee4c03e2f9b604a4a6d63cacaf7e5e4eab7a"
license: "Apache-2.0 OR ISC"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
citation:
  kind: "formal-standard"
  title: "NIST SP 800-186 (Elliptic Curve Domain Parameters) & FIPS 186-5 (Digital Signature Standard)"
  url: "https://csrc.nist.gov/publications/detail/sp/800-186/final"
  doi: "https://doi.org/10.6028/NIST.SP.800-186"
  sp_800_186_pdf_sha256: "53c7cf3340528aaa0a7bbeaef947f2099568192367d4341a7d4abceb55f78432"
  fips_186_5_pdf_sha256: "fbb9c7c2ba442f03c57b63b43c888311903c9d0f29f89b06efdebd9b619140c5"
---

# PIN-EXT-ext-aws-lc-p521: ECC Primitives (P-521): aws/aws-lc Fiat-Crypto-backed constant-time C/C++ P-521

AWS-LC's production constant-time C/C++ NIST P-521 (`secp521r1`) implementation (`crypto/fipsmodule/ec/p521.c`, `p521_table.h`, `ec.c`, `ec_test.cc`) wired directly to Coq-verified Fiat-Crypto field arithmetic (`third_party/fiat/p521_64.h`, `p521_32.h`). Pinned read-only for campaign `ecc-primitives` as the primary C/C++ differential oracle against `shrincsnet/bitcoin-dev`'s `src/crypto/p521.cpp` (`PIN-R4-net-node`).

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `aws/aws-lc` (branch `main`)
- Commit: `3b08e1a903935429bbcaeb7d7f16f137b216406e` (SHA-1)
- Role: Primary C/C++ production reference implementation of NIST P-521 (Fiat-Crypto backed)
- Lane: `as-deployed`
- License: `Apache-2.0 OR ISC`
- Verified file blobs: 9
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/aws/aws-lc/tree/3b08e1a903935429bbcaeb7d7f16f137b216406e
- `LICENSE`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/LICENSE
- `crypto/fipsmodule/ec/ec.c`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec.c
- `crypto/fipsmodule/ec/ec_test.cc`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/ec_test.cc
- `crypto/fipsmodule/ec/internal.h`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/internal.h
- `crypto/fipsmodule/ec/p521.c`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521.c
- `crypto/fipsmodule/ec/p521_table.h`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/crypto/fipsmodule/ec/p521_table.h
- `third_party/fiat/LICENSE`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/fiat/LICENSE
- `third_party/fiat/p521_32.h`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/fiat/p521_32.h
- `third_party/fiat/p521_64.h`: https://github.com/aws/aws-lc/blob/3b08e1a903935429bbcaeb7d7f16f137b216406e/third_party/fiat/p521_64.h
