---
id: "PIN-R2-net-wallet"
type: "baseline-pin"
title: "SHRINCSNET wallet: bdk-dev with its own Rust SHRINCS crate (as deployed)"
summary: "The bdk fork behind the SHRINCSNET web and example wallets. crates/shrincs is an independent Rust SHRINCS implementation in the signing path, following spec commit ab78e53, with P-521 and state handling."
key: "net-wallet"
baseline: "R2"
role: "As deployed: wallet signer with an independent SHRINCS implementation (crates/shrincs); Tier-1 differential target"
lane: "as-deployed"
repo: "shrincsnet/bdk-dev"
branch: "feat/p2mr"
commit: "88a2202a87c4cce92db474c5c0c4997ada2d4cab"
object_format: "sha1"
paths:
  "crates/p521/Cargo.toml": "8b232ea1990c2a2dd298f6c92c1583d352d62d07"
  "crates/p521/README.md": "23bb4fcd7e755a7a373ea6f58477f858d16cd5a8"
  "crates/p521/src/lib.rs": "0e7cdea5cb02f43d247fb92470c5d188d0f1167b"
  "crates/p521/tests/vectors.json": "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
  "crates/p521/tests/vectors.rs": "cc2dfe85c57691c9ceb3b987583122f02bbd453b"
  "crates/shrincs/Cargo.toml": "3fa0ed93b4472eebaf529f2714be66d28b17f9d1"
  "crates/shrincs/README.md": "cb6583e87daa56650ef800c12413b3a87be66d97"
  "crates/shrincs/src/fxmss.rs": "70de6a3649260fe929f92c6db19471be0de6dc6c"
  "crates/shrincs/src/hash.rs": "12023b83558dad81d2de04f46b3ab829cfb35bd2"
  "crates/shrincs/src/lib.rs": "c5267090cc03f4cbd3c64c1db4fcd3c5fb138258"
  "crates/shrincs/src/stateless.rs": "54200a8982b0dfc4144072e2091a06c1ded0d79d"
  "crates/shrincs/src/wots.rs": "3b0d213eefd015cb38d0e433f6d4969aacf0a25b"
  "crates/shrincs/tests/properties.rs": "1aa0c404bb13eb8275ace2b882eb8fafeabcef1a"
  "crates/shrincs/tests/upstream_vectors.rs": "18214c4b60d3ba4dc7bd3828e59f9485129aad6c"
  "examples/p2mr_signet.rs": "31dd1b092a5ea646e38bfa31f990ca9b59903115"
  "examples/shrincs.rs": "a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee"
  "src/p2mr/mod.rs": "12f145413f5d8f2e7dcca5eb236260eee36381f1"
  "src/shrincs/mod.rs": "0eeab3a3b5d69661575eb517de06d19e8496aac3"
  "src/shrincs/sighash.rs": "7ae0056f1f21b005f37f6477382342f3b8c001c3"
  "src/shrincs/signer.rs": "bd2512d36c65a6126dd69a249624a0747fc38671"
  "src/shrincs/state.rs": "f9e0144abb497ceb82b04d9596745247731502e6"
  "src/shrincs/verify.rs": "65cf6b778df5f0a9b7d2ba64efe7195a052230d5"
  "tests/data/p2mr_hybrid_secp256k1_vectors.json": "8edc966210718e40727c6b632dbd650adea97970"
  "tests/p2mr.rs": "20a45da687b8c78f278cbf6606bbb69c8d7f517b"
  "tests/p2mr_regtest.rs": "7468687ee416dae94a2fc656b3147955fb796af4"
  "tests/p2mr_vectors.rs": "56decfc13a80948afb3e2e1c296dad4d4510f785"
  "tests/shrincs.rs": "94b3afdafff0b9832b9d8654c88d91b197fc64dd"
  "tests/shrincs_regtest.rs": "95bd759ba296ec5d919f0ebccec40686bc997ea0"
  "src/wallet/tx_builder.rs": "6a1ab40796e481416528f9042deca892b236aa26"
  "src/wallet/mod.rs": "4c8fa002cf9702d5083f42ec304a3e9823705ce6"
license: "NOASSERTION"
family: "A"
tier: "Tier-1"
bip_window: "ab78e53e09736576adc53a76a0e6aa0efbc8b6b7"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-net-wallet`. Unchanged: same commit and fields as R1."
unverified: ["license (GitHub reports NOASSERTION)", "constant_time_claim"]
---

# PIN-R2-net-wallet: SHRINCSNET wallet: bdk-dev with its own Rust SHRINCS crate (as deployed)

Branch `feat/p2mr` of `shrincsnet/bdk-dev`, 10 commits and 34 files ahead of `master` (merge base `a34ca30c173fdeb945035c229526ddc7d410f721`). It adds P2MR receive and spend, the `bdk_shrincs` and `bdk_p521` signers, secp256k1 hybrid signing, state handling (`src/shrincs/state.rs`) and the `p2mr_signet` example. **`crates/shrincs` is a separate, independent SHRINCS implementation in Rust that signs for real SHRINCSNET wallets**: it is in the signing path, not only a test.

**Spec commit it implements:** `ab78e53e09736576adc53a76a0e6aa0efbc8b6b7` (`ab78e53`, 2026-11-30, "Limit BXMSS depth to 64"), stated in the crate README and `crates/shrincs/tests/upstream_vectors.rs`. That commit is 39 commits before the node's `f6ec72b` and predates upstream `d3222f3b` (deep-leaf vectors): the crate pins the old `signatures_valid.csv` fingerprint `25e48a0e…` (LEAD-B). The crate README also says the spec publishes no negative vectors (LEAD-E).

## Pin

- Repository: `shrincsnet/bdk-dev` (branch `feat/p2mr`)
- Commit: `88a2202a87c4cce92db474c5c0c4997ada2d4cab` (SHA-1 object format, 40 hex digits)
- Role in this review: As deployed: wallet signer with an independent SHRINCS implementation (crates/shrincs); Tier-1 differential target
- Lane: as-deployed
- Family: A; tier Tier-1
- BIP window (spec commit it targets): ab78e53e09736576adc53a76a0e6aa0efbc8b6b7
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `crates/p521/Cargo.toml` | `8b232ea1990c2a2dd298f6c92c1583d352d62d07` |
| `crates/p521/README.md` | `23bb4fcd7e755a7a373ea6f58477f858d16cd5a8` |
| `crates/p521/src/lib.rs` | `0e7cdea5cb02f43d247fb92470c5d188d0f1167b` |
| `crates/p521/tests/vectors.json` | `b7e2538f9e42af02f2ecfc4106abf69eb37e7239` |
| `crates/p521/tests/vectors.rs` | `cc2dfe85c57691c9ceb3b987583122f02bbd453b` |
| `crates/shrincs/Cargo.toml` | `3fa0ed93b4472eebaf529f2714be66d28b17f9d1` |
| `crates/shrincs/README.md` | `cb6583e87daa56650ef800c12413b3a87be66d97` |
| `crates/shrincs/src/fxmss.rs` | `70de6a3649260fe929f92c6db19471be0de6dc6c` |
| `crates/shrincs/src/hash.rs` | `12023b83558dad81d2de04f46b3ab829cfb35bd2` |
| `crates/shrincs/src/lib.rs` | `c5267090cc03f4cbd3c64c1db4fcd3c5fb138258` |
| `crates/shrincs/src/stateless.rs` | `54200a8982b0dfc4144072e2091a06c1ded0d79d` |
| `crates/shrincs/src/wots.rs` | `3b0d213eefd015cb38d0e433f6d4969aacf0a25b` |
| `crates/shrincs/tests/properties.rs` | `1aa0c404bb13eb8275ace2b882eb8fafeabcef1a` |
| `crates/shrincs/tests/upstream_vectors.rs` | `18214c4b60d3ba4dc7bd3828e59f9485129aad6c` |
| `examples/p2mr_signet.rs` | `31dd1b092a5ea646e38bfa31f990ca9b59903115` |
| `examples/shrincs.rs` | `a7e6b06c20b87982db3fdc7dcb243ffabd9a77ee` |
| `src/p2mr/mod.rs` | `12f145413f5d8f2e7dcca5eb236260eee36381f1` |
| `src/shrincs/mod.rs` | `0eeab3a3b5d69661575eb517de06d19e8496aac3` |
| `src/shrincs/sighash.rs` | `7ae0056f1f21b005f37f6477382342f3b8c001c3` |
| `src/shrincs/signer.rs` | `bd2512d36c65a6126dd69a249624a0747fc38671` |
| `src/shrincs/state.rs` | `f9e0144abb497ceb82b04d9596745247731502e6` |
| `src/shrincs/verify.rs` | `65cf6b778df5f0a9b7d2ba64efe7195a052230d5` |
| `tests/data/p2mr_hybrid_secp256k1_vectors.json` | `8edc966210718e40727c6b632dbd650adea97970` |
| `tests/p2mr.rs` | `20a45da687b8c78f278cbf6606bbb69c8d7f517b` |
| `tests/p2mr_regtest.rs` | `7468687ee416dae94a2fc656b3147955fb796af4` |
| `tests/p2mr_vectors.rs` | `56decfc13a80948afb3e2e1c296dad4d4510f785` |
| `tests/shrincs.rs` | `94b3afdafff0b9832b9d8654c88d91b197fc64dd` |
| `tests/shrincs_regtest.rs` | `95bd759ba296ec5d919f0ebccec40686bc997ea0` |
| `src/wallet/tx_builder.rs` | `6a1ab40796e481416528f9042deca892b236aa26` |
| `src/wallet/mod.rs` | `4c8fa002cf9702d5083f42ec304a3e9823705ce6` |

## Permalinks

- Repository at the pinned commit: https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab
- `crates/p521/Cargo.toml`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/Cargo.toml
- `crates/p521/README.md`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/README.md
- `crates/p521/src/lib.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/src/lib.rs
- `crates/p521/tests/vectors.json`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/tests/vectors.json
- `crates/p521/tests/vectors.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/p521/tests/vectors.rs
- `crates/shrincs/Cargo.toml`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/Cargo.toml
- `crates/shrincs/README.md`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/README.md
- `crates/shrincs/src/fxmss.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/fxmss.rs
- `crates/shrincs/src/hash.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/hash.rs
- `crates/shrincs/src/lib.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/lib.rs
- `crates/shrincs/src/stateless.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/stateless.rs
- `crates/shrincs/src/wots.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/src/wots.rs
- `crates/shrincs/tests/properties.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/properties.rs
- `crates/shrincs/tests/upstream_vectors.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/crates/shrincs/tests/upstream_vectors.rs
- `examples/p2mr_signet.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/p2mr_signet.rs
- `examples/shrincs.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/examples/shrincs.rs
- `src/p2mr/mod.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs
- `src/shrincs/mod.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/mod.rs
- `src/shrincs/sighash.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/sighash.rs
- `src/shrincs/signer.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/signer.rs
- `src/shrincs/state.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/state.rs
- `src/shrincs/verify.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/shrincs/verify.rs
- `tests/data/p2mr_hybrid_secp256k1_vectors.json`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/data/p2mr_hybrid_secp256k1_vectors.json
- `tests/p2mr.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr.rs
- `tests/p2mr_regtest.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr_regtest.rs
- `tests/p2mr_vectors.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr_vectors.rs
- `tests/shrincs.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/shrincs.rs
- `tests/shrincs_regtest.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/shrincs_regtest.rs
- `src/wallet/tx_builder.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/tx_builder.rs
- `src/wallet/mod.rs`: https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/wallet/mod.rs

## License

Upstream license as stated: GitHub reports `NOASSERTION` (bdk is usually MIT OR Apache-2.0; not checked here). Quote at most 50 words per quotation until the licence is checked.

Nothing from this repository is copied into shrincs.review (link-and-pin, C17, REQ-1319).

## Attribution (Template A, docs/02 §3.3)

> `shrincsnet/bdk-dev` at commit `88a2202a87c4cce92db474c5c0c4997ada2d4cab`, `<path>` lines `<a–b>`, https://github.com/shrincsnet/bdk-dev/tree/88a2202a87c4cce92db474c5c0c4997ada2d4cab. Licence not asserted by GitHub. Not copied into this repository.

Fields marked unverified: `license (GitHub reports NOASSERTION)`, `constant_time_claim`. They need checking against upstream before any finding relies on them.
