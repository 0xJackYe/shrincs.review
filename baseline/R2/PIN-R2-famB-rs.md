---
id: "PIN-R2-famB-rs"
type: "baseline-pin"
title: "XuJiandong shrincs-rs (Rust, family B)"
summary: "Rust implementation of family B with pass/fail response files. Separate lane."
key: "famB-rs"
baseline: "R2"
role: "separate lane (has pass/fail .rsp)"
repo: "XuJiandong/shrincs-rs"
commit: "f597f7990635e626f0d550fd2ef45decfc6fb2c6"
object_format: "sha1"
paths: {}
license: "CC0-1.0"
family: "B"
bip_window: "n/a"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-famB-rs`. Unchanged: same commit and fields as R1."
unverified: ["paths", "constant_time_claim"]
---

# PIN-R2-famB-rs: XuJiandong shrincs-rs (Rust, family B)

Family B Rust code with `.rsp` vector files.

## Pin

- Repository: `XuJiandong/shrincs-rs`
- Commit: `f597f7990635e626f0d550fd2ef45decfc6fb2c6` (SHA-1 object format, 40 hex digits)
- Role in this review: separate lane (has pass/fail .rsp)
- Family: B
- BIP window (spec commit it targets): n/a
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

No individual paths are pinned; the whole tree at the commit is the reference.

## Permalinks

- Repository at the pinned commit: https://github.com/XuJiandong/shrincs-rs/tree/f597f7990635e626f0d550fd2ef45decfc6fb2c6

## License

Upstream license as stated: `CC0-1.0`. CC0-1.0.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `XuJiandong/shrincs-rs` at `f597f7990635e626f0d550fd2ef45decfc6fb2c6`, CC0-1.0 (no conditions; credited as a courtesy).

## Changed since R1

From `PIN-R1-famB-rs`. Unchanged: same commit and fields as R1.

Fields marked unverified: `paths`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
