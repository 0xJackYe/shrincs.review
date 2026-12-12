---
id: "PIN-R2-bip-vectors"
type: "baseline-pin"
title: "SHRINCS official test-vector generator and fingerprints"
summary: "The upstream vector generator (now tools/gen_test_vectors.py) and the committed fingerprint files vectors/*.fp, plus the SHA-256 fingerprints of the generated CSVs. The CSVs are never committed here."
key: "bip-vectors"
baseline: "R2"
role: "Official test vectors (fingerprints only; the CSVs are generated)"
lane: "spec"
repo: "SHRINCS/shrincs-bip"
branch: "main"
commit: "4a01ad55578d83931ffa4b29f6a8931691725a12"
object_format: "sha1"
paths:
  "tools/gen_test_vectors.py": "2dfbbec79496aa958a73889410961f10d1c263a5"
  "vectors/keygen.csv.fp": "b60cb27aa990692acf250ded00cc9eac8ac2995c"
  "vectors/signatures_valid.csv.fp": "c1401ce51e4cd6f9beed1f08954dfecf9602a181"
  "vectors/keygen.csv": "bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a" # gitleaks:allow (public fingerprint)
  "vectors/signatures_valid.csv": "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a"
license: "none"
family: "A"
bip_window: "4a01ad55578d83931ffa4b29f6a8931691725a12"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-bip-vectors`. Unchanged: same commit and fields as R1."
---

# PIN-R2-bip-vectors: SHRINCS official test-vector generator and fingerprints

`tools/gen_test_vectors.py` and the two `vectors/*.fp` files are git blob IDs. `vectors/keygen.csv` and `vectors/signatures_valid.csv` are the generator's outputs, identified by the SHA-256 of their content; the values equal the content of the committed `.fp` files at R1 (checked against the verified copies). The trusted image build regenerates the CSVs and checks these fingerprints (docs/02 §6.1).

Fingerprint history (audit F3): `keygen.csv` is `bb95274a…` at all four spec commits in use. `signatures_valid.csv` is `25e48a0e…` (truncated in the inputs) at `ab78e53`, the commit the bdk-dev wallet crate pins, and `d63891b6…` from upstream commit `d3222f3b` (2026-12-07, deep-leaf vectors for leaves deeper than 64 levels) on, so at `f6ec72b`, `5a6878a` and R1.

## Pin

- Repository: `SHRINCS/shrincs-bip` (branch `main`)
- Commit: `4a01ad55578d83931ffa4b29f6a8931691725a12` (SHA-1 object format, 40 hex digits)
- Role in this review: Official test vectors (fingerprints only; the CSVs are generated)
- Lane: spec
- Family: A
- BIP window (spec commit it targets): 4a01ad55578d83931ffa4b29f6a8931691725a12
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `tools/gen_test_vectors.py` | `2dfbbec79496aa958a73889410961f10d1c263a5` |
| `vectors/keygen.csv.fp` | `b60cb27aa990692acf250ded00cc9eac8ac2995c` |
| `vectors/signatures_valid.csv.fp` | `c1401ce51e4cd6f9beed1f08954dfecf9602a181` |
| `vectors/keygen.csv` | `bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a` |
| `vectors/signatures_valid.csv` | `d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a` |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/shrincs-bip/tree/4a01ad55578d83931ffa4b29f6a8931691725a12
- `tools/gen_test_vectors.py`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py
- `vectors/keygen.csv.fp`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/vectors/keygen.csv.fp
- `vectors/signatures_valid.csv.fp`: https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/vectors/signatures_valid.csv.fp

## License

Upstream license as stated: `none`. The generator script carries no licence statement. Generated `V-up` rows are never committed (C17, REQ-334).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> Quoted from `SHRINCS/shrincs-bip` at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, `tools/gen_test_vectors.py` lines `<a–b>`, https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/tools/gen_test_vectors.py. Licensed as stated in that document: no license stated. Not copied into this repository.

## Changed since R1

From `PIN-R1-bip-vectors`. Unchanged: same commit and fields as R1.
