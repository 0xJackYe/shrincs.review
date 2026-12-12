---
id: "PIN-R2-libshrincs"
type: "baseline-pin"
title: "libshrincs: Rocq proofs and C implementation of the WOTS+C leaf"
summary: "Author-side Rocq 9.2 proofs and a C implementation of the WOTS+C one-time signature leaf, transcribed from an older BIP commit."
key: "libshrincs"
baseline: "R2"
role: "Formal (Rocq) + C implementation of the WOTS+C leaf (author-side)"
repo: "SHRINCS/libshrincs"
commit: "e33b4a62a686330f68b043e1c75ff70deeb8db71"
object_format: "sha1"
paths:
  "proof/theorem.v": "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e"
  "test/spec/gen_vectors.py": "a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5"
license: "MIT"
family: "A"
tier: "component"
bip_window: "86cfca6ddcf79da87cd9a6d0ddc388cf43176b95"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-libshrincs`. Same commit as R1. BIP window filled in as the full commit `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95` from evidence at the pinned commit (LEAD-D, TASK-000304); 185 commits behind R1's `4a01ad5` on the spec chain (an ancestor)."
unverified: ["constant_time_claim"]
---

# PIN-R2-libshrincs: libshrincs: Rocq proofs and C implementation of the WOTS+C leaf

Rocq 9.2 development (85 `.v` files) covering only the WOTS+C leaf: functional correctness, C refinement and a one-time security bound. Main theorems in `proof/theorem.v` are `shrincs_correct_and_secure` (line 32) and `sha256_c_correct` (line 85). It targets BIP commit `86cfca6`, not R0, and makes no claim about full FXMSS. CompCert/VST parts are excluded from our CI (Q-L3).

## Pin

- Repository: `SHRINCS/libshrincs`
- Commit: `e33b4a62a686330f68b043e1c75ff70deeb8db71` (SHA-1 object format, 40 hex digits)
- Role in this review: Formal (Rocq) + C implementation of the WOTS+C leaf (author-side)
- Family: A; tier component
- BIP window (spec commit it targets): 86cfca6ddcf79da87cd9a6d0ddc388cf43176b95
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `proof/theorem.v` | `f74d3d145ed4472a9127cd96f5d20d1e9fabb43e` |
| `test/spec/gen_vectors.py` | `a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5` |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/libshrincs/tree/e33b4a62a686330f68b043e1c75ff70deeb8db71
- `proof/theorem.v`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/proof/theorem.v
- `test/spec/gen_vectors.py`: https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/spec/gen_vectors.py

## License

Upstream license as stated: `MIT`. MIT, Copyright (c) 2026 remix7531 (a listed BIP author).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `SHRINCS/libshrincs` at `e33b4a62a686330f68b043e1c75ff70deeb8db71`, MIT, Copyright (c) 2026 remix7531.

## Changed since R1

From `PIN-R1-libshrincs`. Same commit as R1. BIP window filled in as the full commit `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95` from evidence at the pinned commit (LEAD-D, TASK-000304); 185 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

Fields marked unverified: `constant_time_claim`. They need checking against upstream before any finding relies on them.

## BIP window evidence (R2)

Position: 185 commits behind R1's `4a01ad5` on the spec chain (an ancestor).

- `test/spec/gen_vectors.py` (blob `a91f8b6f7d60aff34ea68d4fe578d287e63f5ef5`), L26: `PINNED_COMMIT`. https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/test/spec/gen_vectors.py#L26-L26
- `README.md` (blob `8fe03e5f3c9ddaa92320cf58bb24db2ce15b9dc0`), L12: `proof/spec.v` transcribes the WOTS+C part of the reference at `86cfca6`. https://github.com/SHRINCS/libshrincs/blob/e33b4a62a686330f68b043e1c75ff70deeb8db71/README.md#L12-L12

R1 already carried the full ID; R2 adds the evidence and the chain position.
