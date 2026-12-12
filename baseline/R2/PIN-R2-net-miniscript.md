---
id: "PIN-R2-net-miniscript"
type: "baseline-pin"
title: "SHRINCSNET descriptors: rust-miniscript-dev mr() and CHECKSIG multiplexer (as deployed)"
summary: "The rust-miniscript fork behind SHRINCSNET wallets: mr() descriptors, SHRINCS / P-521 / secp256k1 hybrid keys, P2MR PSBT fields, and mux.rs, a CHECKSIGMUX flag-byte form of leaf 0xc2."
key: "net-miniscript"
baseline: "R2"
role: "As deployed: descriptors, hybrid keys, P2MR PSBT fields (Tier-2)"
lane: "as-deployed"
repo: "shrincsnet/rust-miniscript-dev"
branch: "p2mr"
commit: "5365f5e14b8cd98ed564e226441faf93ed03565c"
object_format: "sha1"
paths:
  "src/descriptor/mr.rs": "0c4f5d64599007ab1430218d594e7534c4b8be5a"
  "src/descriptor/mux.rs": "30c328b506f74a5de3cf6f6a0468747a2bf729ad"
  "src/descriptor/key.rs": "a343a82c57763069d32664134a1aad17271e18da" # gitleaks:allow (public git blob id)
  "src/descriptor/mod.rs": "258589b54074038be4c67f9edf8e6d81bf2ef988"
  "src/descriptor/tr.rs": "d7c9c4556a94a61ffcddbe29c937e94e03e65a89"
  "src/miniscript/satisfy.rs": "174d997ca366b47d6f5a84566074bb4e42537ba0"
  "src/miniscript/astelem.rs": "7b738b9c97b73204af88302a3cf6707f3d407fd5"
  "src/miniscript/lex.rs": "101be27f275df28e72157fd992df683f0822fc9e"
  "src/miniscript/mod.rs": "aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2"
  "src/psbt/mod.rs": "9f57a3dc1693fd8447c52ba7198b9eb49b76bd27"
  "src/psbt/finalizer.rs": "09a92efde269cf0e2e97b9d30bd95602b57f3bac"
  "src/plan.rs": "ce731cc6722bca63dd177c05cc49c5b3b0b9564f"
  "bitcoind-tests/tests/test_desc.rs": "26b7cddebacd5f7949214baeada0baeba174959f"
license: "CC0-1.0"
family: "-"
tier: "Tier-2"
bip_window: "n/a (no SHRINCS algorithms; script and descriptor layer)"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-net-miniscript`. Unchanged: same commit and fields as R1."
---

# PIN-R2-net-miniscript: SHRINCSNET descriptors: rust-miniscript-dev mr() and CHECKSIG multiplexer (as deployed)

Branch `p2mr` of `shrincsnet/rust-miniscript-dev`, 59 commits and 32 files ahead of `master` (merge base `8f54b5e3fb7129ed9fbed53f1cb9e6e62ea4c151`), on miniscript 12.3.8. `src/descriptor/mr.rs` adds `mr()` descriptors; `src/descriptor/mux.rs` implements leaf `0xc2` as a "CHECKSIG multiplexer" with scheme flag `0x01` SHRINCS and `0x02` BIP340, the CHECKSIGMUX form, which differs from the node's bitmask key types (`PIN-R2-csm`, LEAD-C).

## Pin

- Repository: `shrincsnet/rust-miniscript-dev` (branch `p2mr`)
- Commit: `5365f5e14b8cd98ed564e226441faf93ed03565c` (SHA-1 object format, 40 hex digits)
- Role in this review: As deployed: descriptors, hybrid keys, P2MR PSBT fields (Tier-2)
- Lane: as-deployed
- Family: not an implementation family; tier Tier-2
- BIP window (spec commit it targets): n/a (no SHRINCS algorithms; script and descriptor layer)
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `src/descriptor/mr.rs` | `0c4f5d64599007ab1430218d594e7534c4b8be5a` |
| `src/descriptor/mux.rs` | `30c328b506f74a5de3cf6f6a0468747a2bf729ad` |
| `src/descriptor/key.rs` | `a343a82c57763069d32664134a1aad17271e18da` |
| `src/descriptor/mod.rs` | `258589b54074038be4c67f9edf8e6d81bf2ef988` |
| `src/descriptor/tr.rs` | `d7c9c4556a94a61ffcddbe29c937e94e03e65a89` |
| `src/miniscript/satisfy.rs` | `174d997ca366b47d6f5a84566074bb4e42537ba0` |
| `src/miniscript/astelem.rs` | `7b738b9c97b73204af88302a3cf6707f3d407fd5` |
| `src/miniscript/lex.rs` | `101be27f275df28e72157fd992df683f0822fc9e` |
| `src/miniscript/mod.rs` | `aa92b72bdf38b63058ebc0a5cdcb6de7bb0bbed2` |
| `src/psbt/mod.rs` | `9f57a3dc1693fd8447c52ba7198b9eb49b76bd27` |
| `src/psbt/finalizer.rs` | `09a92efde269cf0e2e97b9d30bd95602b57f3bac` |
| `src/plan.rs` | `ce731cc6722bca63dd177c05cc49c5b3b0b9564f` |
| `bitcoind-tests/tests/test_desc.rs` | `26b7cddebacd5f7949214baeada0baeba174959f` |

## Permalinks

- Repository at the pinned commit: https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c
- `src/descriptor/mr.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs
- `src/descriptor/mux.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mux.rs
- `src/descriptor/key.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/key.rs
- `src/descriptor/mod.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs
- `src/descriptor/tr.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/tr.rs
- `src/miniscript/satisfy.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/satisfy.rs
- `src/miniscript/astelem.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/astelem.rs
- `src/miniscript/lex.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/lex.rs
- `src/miniscript/mod.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/miniscript/mod.rs
- `src/psbt/mod.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/mod.rs
- `src/psbt/finalizer.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/psbt/finalizer.rs
- `src/plan.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/plan.rs
- `bitcoind-tests/tests/test_desc.rs`: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/bitcoind-tests/tests/test_desc.rs

## License

Upstream license as stated: `CC0-1.0` (GitHub API).

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template C, docs/02 §3.3)

> `shrincsnet/rust-miniscript-dev` at commit `5365f5e14b8cd98ed564e226441faf93ed03565c`, https://github.com/shrincsnet/rust-miniscript-dev/tree/5365f5e14b8cd98ed564e226441faf93ed03565c, dedicated to the public domain under CC0-1.0. Not copied into this repository.

Every path value was checked against the operator's verified inputs (`/work/inputs/r1`, fetched 2026-12-11T00:02:07Z).
