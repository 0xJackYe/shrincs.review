---
id: "PIN-R4-libshrincs-tutorial"
type: "baseline-pin"
title: "libshrincs SSProve security-proof review tutorial (Blockstream Research)"
summary: "Step-by-step review guide (PDF and LaTeX source on branch tutorial) explaining the Rocq/SSProve WOTS+C definitions, six hash games, KOTS experiment and theorem limitations for human and agent review."
key: "libshrincs-tutorial"
baseline: "R4"
role: "Primary formal-review guide: SSProve security-proof review tutorial for libshrincs (author-side); Tier-1 priority"
repo: "SHRINCS/libshrincs"
branch: "tutorial"
commit: "0c572e747430af5a4fa7ddd7d3089fdffeb59d7d"
object_format: "sha1"
paths:
  "docs/SSPROVE_SECURITY_REVIEW.pdf": "487e5e3cb6c4854c3631df1136c457d728975fa3"
  "docs/SSPROVE_SECURITY_REVIEW.tex": "e376b52e7f95da4ca0ece51b1f9a1734f76f6dad"
  "docs/SSPROVE_SECURITY_REVIEW.bib": "1ec64cad0686ad547147ced0fccae525daafdadb"
  "docs/SSPROVE_SECURITY_REVIEW.bbl": "df6209e109dc8e8b03d8b525dd1050e7898cf98f"
license: "MIT"
family: "-"
tier: "Tier-1"
bip_window: "86cfca6ddcf79da87cd9a6d0ddc388cf43176b95"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-14"
changed_since_previous: "New pin in R4 (ADR 0046): pins the `tutorial` branch commit `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` linked by the Blockstream Research announcement (`docs/SSPROVE_SECURITY_REVIEW.pdf` and 1,102-line `.tex` source)."
sources:
  - url: "https://blog.blockstream.com/libshrincs-a-c-implementation-with-a-machine-checked-security-proof"
    accessed: "2026-12-14"
unverified: []
---

# PIN-R4-libshrincs-tutorial: libshrincs SSProve security-proof review tutorial (Blockstream Research)

The review tutorial published alongside the Blockstream Research announcement of `libshrincs` (2026-12-14), authored on branch `tutorial` by Jonas Nick with LLM assistance (`0c572e747430af5a4fa7ddd7d3089fdffeb59d7d`, 1 commit ahead and 44 commits behind `PIN-R4-libshrincs` `main`). It reproduces and explains the Rocq/SSProve attack experiment (`KOTS_vc_game`), the abstract reduction theorem, the five hash/PRF assumption games (`PRF_game`, `SMUD_game`, `SMTCR_game`, `STCRP_game`, `SMPRE_game`) across six reduction terms, and the current theorem boundaries (no QROM model, no concrete numerical bounds in `main`, non-adaptive message commitment before key generation).

As disclosed in the accompanying blog post, writing this tutorial uncovered that four of the six earlier hash assumptions were trivially breakable with probability 1 by two-line adversaries—making cross-review of the tutorial's reproduced definitions against `PIN-R4-libshrincs` (`e33b4a62`, 44 commits later) and `PIN-R4-sa` a primary swarm priority.

## Pin

- Repository: `SHRINCS/libshrincs` (branch `tutorial`)
- Commit: `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d` (SHA-1 object format, 40 hex digits)
- Role in this review: Primary formal-review guide: SSProve security-proof review tutorial for libshrincs (author-side); Tier-1 priority
- Family: not an implementation family; tier Tier-1
- BIP window (spec commit it targets): `86cfca6ddcf79da87cd9a6d0ddc388cf43176b95`
- PDF SHA-256 (`docs/SSPROVE_SECURITY_REVIEW.pdf`): `9ce6aa38d25c08807c1ebe4be58895d13bb26604a2e6a7109208ef895ae9fa38`
- LaTeX SHA-256 (`docs/SSPROVE_SECURITY_REVIEW.tex`): `9a5e047e342412f8c581e43b13d89d9aab87d98778756453dcabf202f302ebdc`

## Paths

| Path | Git blob |
|---|---|
| `docs/SSPROVE_SECURITY_REVIEW.pdf` | `487e5e3cb6c4854c3631df1136c457d728975fa3` |
| `docs/SSPROVE_SECURITY_REVIEW.tex` | `e376b52e7f95da4ca0ece51b1f9a1734f76f6dad` |
| `docs/SSPROVE_SECURITY_REVIEW.bib` | `1ec64cad0686ad547147ced0fccae525daafdadb` |
| `docs/SSPROVE_SECURITY_REVIEW.bbl` | `df6209e109dc8e8b03d8b525dd1050e7898cf98f` |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/libshrincs/tree/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d
- `docs/SSPROVE_SECURITY_REVIEW.pdf`: https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.pdf
- `docs/SSPROVE_SECURITY_REVIEW.tex`: https://github.com/SHRINCS/libshrincs/blob/0c572e747430af5a4fa7ddd7d3089fdffeb59d7d/docs/SSPROVE_SECURITY_REVIEW.tex

## License

Upstream license as stated in repository `LICENSE`: `MIT`, Copyright (c) 2026 `remix7531` (tutorial commit authored by Jonas Nick). Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `SHRINCS/libshrincs` at `0c572e747430af5a4fa7ddd7d3089fdffeb59d7d`, MIT, Copyright (c) 2026 remix7531.

## Changed since R2

New pin in R4 (ADR 0046).
