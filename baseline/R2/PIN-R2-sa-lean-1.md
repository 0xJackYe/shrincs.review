---
id: "PIN-R2-sa-lean-1"
type: "baseline-pin"
title: "Lean 4 formalisation of the three earlier analysis papers (draft PR 1)"
summary: "An open, unmerged draft pull request formalising the earlier analysis papers in Lean 4, from a personal fork. AI-generated per its description."
key: "sa-lean-1"
baseline: "R2"
role: "Formal (Lean 4): the three earlier papers; open draft PR 1 by kevaundray"
repo: "kevaundray/SHRINCS-Security-Analysis"
branch: "lean-formalization"
upstream_pr: "SHRINCS/Security-Analysis PR 1"
upstream_state: "on open upstream PR, unmerged"
commit: "70b8733c0252f4f1df34dd5baac0a09eeeb37034"
object_format: "sha1"
paths:
  "lean/": "unverified"
license: "CC-BY-4.0"
family: "-"
bip_window: "n/a (targets the analysis papers; base ef52303)"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-sa-lean-1`. Unchanged: same commit and fields as R1."
unverified: ["paths.lean/ (directory; tree hash not given)", "license intent"]
---

# PIN-R2-sa-lean-1: Lean 4 formalisation of the three earlier analysis papers (draft PR 1)

Branch `lean-formalization` (base `ef52303`) adds a Lean 4 project under `lean/` with 227 `.lean` files. It is an open draft pull request against `SHRINCS/Security-Analysis`, not merged. Review it by Lake import and imported identifiers only (docs/02 §5.4 lane F2).

## Pin

- Repository: `kevaundray/SHRINCS-Security-Analysis` (branch `lean-formalization`)
- Commit: `70b8733c0252f4f1df34dd5baac0a09eeeb37034` (SHA-1 object format, 40 hex digits)
- Role in this review: Formal (Lean 4): the three earlier papers; open draft PR 1 by kevaundray
- Family: not an implementation family
- BIP window (spec commit it targets): n/a (targets the analysis papers; base ef52303)
- Upstream pull request: `SHRINCS/Security-Analysis PR 1` (on open upstream PR, unmerged; cited in a code span, never as a link)
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `lean/` | unverified (facts.json gives no hash) |

## Permalinks

- Repository at the pinned commit: https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034
- `lean/`: https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034/lean

## License

Upstream license as stated: `CC-BY-4.0`. No license file or SPDX header under `lean/`; the branch inherits the repository's CC BY 4.0 LICENSE (docs/02 X4). Whether the contributors intend that is not stated. Never paste or adapt its Lean code into MIT files.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template B, docs/02 §3.3)

> Lean 4 formalisation of the SHRINCS analysis papers by `kevaundray`, https://github.com/kevaundray/SHRINCS-Security-Analysis/tree/70b8733c0252f4f1df34dd5baac0a09eeeb37034, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Used unmodified (referenced by imported identifier only). This project is not endorsed by the authors.

## Changed since R1

From `PIN-R1-sa-lean-1`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths.lean/ (directory; tree hash not given)`, `license intent`. They need checking against upstream before any finding relies on them.
