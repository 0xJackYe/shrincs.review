---
id: "PIN-R4-libshrincs-hgrind"
type: "baseline-pin"
title: "libshrincs 8-byte H_grind padding update (open upstream PR 1)"
summary: "Open author-side pull request on SHRINCS/libshrincs updating WOTS+C H_grind zero padding from 4 bytes (spec 86cfca6) to 8 bytes (transcribing spec f6ec72b) across C, VST proofs, SSProve hashes and KAT vectors."
key: "libshrincs-hgrind"
baseline: "R4"
role: "Formal (Rocq) + C WOTS+C spec-drift branch: 8-byte H_grind padding; open PR 1 by conduition"
repo: "SHRINCS/libshrincs"
branch: "hgrind-padding"
upstream_pr: "SHRINCS/libshrincs PR 1"
upstream_state: "on open upstream PR, unmerged"
commit: "db679c5747bb63d21c9f4e6859b92b4729a0b672"
object_format: "sha1"
paths:
  "README.md": "497c51a8139d5a5840f9fc968bf2ca1cff47dcd7"
  "src/wots.c": "8d81ad3ea14c124067a5d65f4013bf82bd4da92f"
  "proof/spec.v": "978e2269436af7144cd235579a399d9d5c187c5f"
  "proof/schemes.v": "9b814b964fddfb4ca6dd0f62b142fcefa3afa20b"
  "proof/internal/ssprove/hash.v": "5f6c3de954f3a2aeaabb1daae7d400914c1dd0d7"
  "proof/internal/vst/wots/body_shrincs_wots_c_h_grind.v": "3039c1a48e6e2d625d76b539259a85d8f2f91e81"
  "test/spec/gen_vectors.py": "fed7fd171f1d440b4d374bd187cf6f8194394eb1"
  "test/spec/vectors/wots_c.kat": "3c579fbde5bbab5c4477b827ad0aeea3805ef18b"
license: "MIT"
family: "A"
tier: "Tier-1"
bip_window: "f6ec72bce4835a4b881a759c464c34c1aeb6d7a8"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-14"
changed_since_previous: "New pin in R4 (ADR 0046): pins open upstream `SHRINCS/libshrincs PR 1` (`hgrind-padding` at `db679c5747bb63d21c9f4e6859b92b4729a0b672`, transcribing `shrincs-bip` `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8`) so the swarm can verify whether updating `H_grind` from 4 to 8 zero bytes closes all WOTS+C leaf drift against the current BIP."
unverified: []
---

# PIN-R4-libshrincs-hgrind: libshrincs 8-byte H_grind padding update (open upstream PR 1)

Branch `hgrind-padding` (`SHRINCS/libshrincs PR 1` by `conduition`, commit `db679c5747bb63d21c9f4e6859b92b4729a0b672`, 10 files changed against `PIN-R4-libshrincs`) updates `H_grind` zero padding before the 2-byte grinding counter from 4 zero bytes (`86cfca6`) to 8 zero bytes (transcribing `shrincs-bip` `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` in `proof/spec.v` and `test/spec/gen_vectors.py`) across `src/wots.c`, `proof/spec.v`, `proof/schemes.v`, `proof/internal/ssprove/hash.v`, `proof/internal/vst/wots/body_shrincs_wots_c_h_grind.v` and `test/spec/vectors/wots_c.kat`. Pinned so swarm cross-review can verify whether any other WOTS+C or ADRS divergence remains between `libshrincs` and `PIN-R4-bip` / `PIN-R4-net-node` / `PIN-R4-net-wallet`.

## Pin

- Repository: `SHRINCS/libshrincs` (branch `hgrind-padding`)
- Commit: `db679c5747bb63d21c9f4e6859b92b4729a0b672` (SHA-1 object format, 40 hex digits)
- Upstream pull request: `SHRINCS/libshrincs PR 1` (on open upstream PR, unmerged; cited strictly in code spans, protocol F5)
- Role in this review: Formal (Rocq) + C WOTS+C spec-drift branch: 8-byte H_grind padding; open PR 1 by conduition
- Family: A; tier Tier-1
- BIP window: `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` (updates `libshrincs` from `86cfca6` 4-byte `H_grind` padding to transcribe `f6ec72b` 8-byte `H_grind` padding)
- Constant-time claim: `false`

## Paths

| Path | Git blob |
|---|---|
| `README.md` | `497c51a8139d5a5840f9fc968bf2ca1cff47dcd7` |
| `src/wots.c` | `8d81ad3ea14c124067a5d65f4013bf82bd4da92f` |
| `proof/spec.v` | `978e2269436af7144cd235579a399d9d5c187c5f` |
| `proof/schemes.v` | `9b814b964fddfb4ca6dd0f62b142fcefa3afa20b` |
| `proof/internal/ssprove/hash.v` | `5f6c3de954f3a2aeaabb1daae7d400914c1dd0d7` |
| `proof/internal/vst/wots/body_shrincs_wots_c_h_grind.v` | `3039c1a48e6e2d625d76b539259a85d8f2f91e81` |
| `test/spec/gen_vectors.py` | `fed7fd171f1d440b4d374bd187cf6f8194394eb1` |
| `test/spec/vectors/wots_c.kat` | `3c579fbde5bbab5c4477b827ad0aeea3805ef18b` |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/libshrincs/tree/db679c5747bb63d21c9f4e6859b92b4729a0b672
- `src/wots.c`: https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/src/wots.c
- `proof/spec.v`: https://github.com/SHRINCS/libshrincs/blob/db679c5747bb63d21c9f4e6859b92b4729a0b672/proof/spec.v

## License

Upstream license as stated: `MIT`, Copyright (c) 2026 `remix7531`. Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `SHRINCS/libshrincs` at `db679c5747bb63d21c9f4e6859b92b4729a0b672`, MIT, Copyright (c) 2026 remix7531.

## Changed since R2

New pin in R4 (ADR 0046).
