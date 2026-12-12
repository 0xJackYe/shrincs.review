---
id: "PIN-R2-sa-lean-2"
type: "baseline-pin"
title: "Lean 4 formalisation of the reprogramming note (draft PR 2)"
summary: "An open draft pull request formalising the reprogramming-techniques note in Lean 4. Described by its author as fully AI-generated and not reviewed by a human."
key: "sa-lean-2"
baseline: "R2"
role: "Formal (Lean 4): the reprogramming note; open draft PR 2 by error0024"
repo: "SHRINCS/Security-Analysis"
branch: "lean-reprogramming-note"
upstream_pr: "SHRINCS/Security-Analysis PR 2"
upstream_state: "on open upstream PR, unmerged"
commit: "3c915682f2332b92809ea1cadaa1004485d59e38"
object_format: "sha1"
paths:
  "lean-reprogramming/": "unverified"
license: "CC-BY-4.0"
family: "-"
bip_window: "n/a (targets Reprogramming-Techniques.pdf; base 1507370)"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-sa-lean-2`. Unchanged: same commit and fields as R1."
unverified: ["paths.lean-reprogramming/ (directory; tree hash not given)"]
---

# PIN-R2-sa-lean-2: Lean 4 formalisation of the reprogramming note (draft PR 2)

Branch `lean-reprogramming-note` (base `1507370`) adds a standalone Lean 4 project under `lean-reprogramming/` with 26 `.lean` files. Open draft pull request, unmerged.

## Pin

- Repository: `SHRINCS/Security-Analysis` (branch `lean-reprogramming-note`)
- Commit: `3c915682f2332b92809ea1cadaa1004485d59e38` (SHA-1 object format, 40 hex digits)
- Role in this review: Formal (Lean 4): the reprogramming note; open draft PR 2 by error0024
- Family: not an implementation family
- BIP window (spec commit it targets): n/a (targets Reprogramming-Techniques.pdf; base 1507370)
- Upstream pull request: `SHRINCS/Security-Analysis PR 2` (on open upstream PR, unmerged; cited in a code span, never as a link)
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `lean-reprogramming/` | unverified (facts.json gives no hash) |

## Permalinks

- Repository at the pinned commit: https://github.com/SHRINCS/Security-Analysis/tree/3c915682f2332b92809ea1cadaa1004485d59e38
- `lean-reprogramming/`: https://github.com/SHRINCS/Security-Analysis/tree/3c915682f2332b92809ea1cadaa1004485d59e38/lean-reprogramming

## License

Upstream license as stated: `CC-BY-4.0`. CC BY 4.0 by the repository LICENSE (docs/02 X4). Never paste or adapt its Lean code into MIT files.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template B, docs/02 §3.3)

> Lean 4 formalisation of the reprogramming note by `error0024`, https://github.com/SHRINCS/Security-Analysis/tree/3c915682f2332b92809ea1cadaa1004485d59e38, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (referenced by imported identifier only). This project is not endorsed by the authors.

## Changed since R1

From `PIN-R1-sa-lean-2`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths.lean-reprogramming/ (directory; tree hash not given)`. They need checking against upstream before any finding relies on them.
