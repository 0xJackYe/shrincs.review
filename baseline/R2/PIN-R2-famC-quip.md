---
id: "PIN-R2-famC-quip"
type: "baseline-pin"
title: "hashsigs-rs (family C, AGPL-3.0, inventory only)"
summary: "Family-C Rust code under AGPL-3.0. Inventory only: never vendored or run."
key: "famC-quip"
baseline: "R2"
role: "inventory only (AGPL-3.0; out of review/CI scope)"
repo: "QuipNetwork/hashsigs-rs"
commit: "2aee878ffbe50e43779f0f5b1e2a0af7388a8eee"
object_format: "sha1"
paths: {}
license: "AGPL-3.0"
family: "C"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-famC-quip`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-famC-quip: hashsigs-rs (family C, AGPL-3.0, inventory only)

Family C: inventory only. Copyleft, so it is incompatible with this MIT-only repository.

## Pin

- Repository: `QuipNetwork/hashsigs-rs`
- Commit: `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` (SHA-1 object format, 40 hex digits)
- Role in this review: inventory only (AGPL-3.0; out of review/CI scope)
- Family: C
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/QuipNetwork/hashsigs-rs/tree/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee

## License

Upstream license as stated: `AGPL-3.0`. AGPL-3.0 (copyleft): never vendored, never run, short quotations only.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template D, docs/02 §3.3)

> `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, GNU Affero General Public License 3.0. Courtesy credit only. No files from it are included in this repository.

## Changed since R1

From `PIN-R1-famC-quip`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
