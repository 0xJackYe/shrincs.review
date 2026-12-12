---
id: "PIN-R2-sa"
type: "baseline-pin"
title: "SHRINCS security analysis (author-side research drafts)"
summary: "Four research-draft PDFs analysing the scheme, written author-side and not peer reviewed. Pinned by PDF SHA-256; the PDFs are not stored here."
key: "sa"
baseline: "R2"
role: "Security analysis (author-side, research drafts)"
repo: "SHRINCS/Security-Analysis"
commit: "1507370cb408d53e527c4411de88079adf7f2972"
object_format: "sha1"
paths:
  "SHRINCS-Security-Analysis.pdf": "3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138"
  "ITSR-Classical.pdf": "8cbbcbf987be9a1a648c9b6e507dfafce79fc45185685477b6857e8cc0ca43b3"
  "Undetectability.pdf": "ef86e199f441dd98d6d2364e138ca6a3bab0a1962eb487e8fdb1f46813714afc"
  "Reprogramming-Techniques.pdf": "ad88d36154817c849d0ae743a2d385d230e7ab62012cb788a8b7592ffca7fff0"
license: "CC-BY-4.0"
family: "-"
bip_window: "spec accessed 2026-11-03 (as stated in the PDFs)"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-sa`. Unchanged: same commit and fields as R1."
unverified: []
---

# PIN-R2-sa: SHRINCS security analysis (author-side research drafts)

Four PDFs: the main security analysis, a classical-ROM ITSR analysis, an undetectability note and a reprogramming-techniques note. They are review targets (Q-B8), including the QROM-versus-classical gap and the BUFF bounds that are in launch scope (01 §3.5).

## Pin

- Repository: `SHRINCS/Security-Analysis`
- Commit: `1507370cb408d53e527c4411de88079adf7f2972` (SHA-1 object format, 40 hex digits)
- Role in this review: Security analysis (author-side, research drafts)
- Family: not an implementation family
- BIP window (spec commit it targets): spec accessed 2026-11-03 (as stated in the PDFs)
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `SHRINCS-Security-Analysis.pdf` | `3ca0b8632197e0dcf1d180ae31c595f9064e74f9ae6e999cd5d68fcfb2ba4138` |
| `ITSR-Classical.pdf` | `8cbbcbf987be9a1a648c9b6e507dfafce79fc45185685477b6857e8cc0ca43b3` |
| `Undetectability.pdf` | `ef86e199f441dd98d6d2364e138ca6a3bab0a1962eb487e8fdb1f46813714afc` |
| `Reprogramming-Techniques.pdf` | `ad88d36154817c849d0ae743a2d385d230e7ab62012cb788a8b7592ffca7fff0` |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972
- `SHRINCS-Security-Analysis.pdf`: https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/SHRINCS-Security-Analysis.pdf
- `ITSR-Classical.pdf`: https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/ITSR-Classical.pdf
- `Undetectability.pdf`: https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/Undetectability.pdf
- `Reprogramming-Techniques.pdf`: https://github.com/SHRINCS/Security-Analysis/blob/1507370cb408d53e527c4411de88079adf7f2972/Reprogramming-Techniques.pdf

## License

Upstream license as stated: `CC-BY-4.0`. CC BY 4.0 (LICENSE file; the API reports CC-BY-4.0). Quotations: 50 words each, 150 per node, Template B.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template B, docs/02 §3.3)

> SHRINCS security-analysis research drafts by the authors named in the repository README, https://github.com/SHRINCS/Security-Analysis/tree/1507370cb408d53e527c4411de88079adf7f2972, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (cited by hash; not copied). This project is not endorsed by the authors.

## Changed since R1

From `PIN-R1-sa`. Unchanged: same commit and fields as R1.
