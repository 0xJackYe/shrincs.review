---
id: "PIN-R2-net-node"
type: "baseline-pin"
title: "SHRINCSNET node: bitcoin-dev P2MR + SHRINCS + P-521 (as deployed)"
summary: "The Bitcoin Core v32.1 fork that runs the SHRINCSNET signet: P2MR consensus and policy, its own C++ SHRINCS and P-521 verifiers, the Tripwire. Implements SHRINCS spec commit f6ec72b. Tier-1 priority."
key: "net-node"
baseline: "R2"
role: "As deployed: SHRINCSNET node (consensus, policy, SHRINCS and P-521 verifiers); Tier-1 priority"
lane: "as-deployed"
first_party: true
repo: "shrincsnet/bitcoin-dev"
branch: "26-12-08-p2mr-shrincs-p521"
commit: "d8b78453361927175ce9c3c4465bd9294659f26a"
object_format: "sha1"
paths:
  "doc/p2mr-pqc.md": "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
  "src/crypto/shrincs.cpp": "74d6838f409dd5d9856c448f94de7663683cc78b"
  "src/crypto/shrincs.h": "16941605aee7d1070b8108bc58901f2144aadc83"
  "src/crypto/p521.cpp": "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
  "src/crypto/p521.h": "1bc0b9bd0ac95cd2de0755879d5d14b66ac149eb"
  "src/script/p2mr.cpp": "278cd0967b1820b5cfd21f2438c3ae7f04743952"
  "src/script/p2mr.h": "af08dee53b6899c412acbb289552cfe5f2bb3c4f"
  "src/script/interpreter.cpp": "2f3989308d270872db9e1c869b9084d232eb8925"
  "src/script/interpreter.h": "edd2912195585fd0d795dcefb7c6104d75c8eff9"
  "src/script/script_error.cpp": "f9d359153b60dc98328fa59f7740f4b013d2b9fe"
  "src/script/script_error.h": "9d5b49d33c7c75173b65ad32ffdeceabf9b581f6"
  "src/script/sigcache.cpp": "6319a2b97e14b7704b5197384759b321e2e286c3"
  "src/script/sigcache.h": "b45be26e5ddefb1063838c561bd8d9a2b269cbbe"
  "src/script/solver.cpp": "2fa9f5d7dc0cdf23cebe77a416159173ddc718ef"
  "src/script/solver.h": "38304cd3c5561f79411cb240a9c4ef17b3a3e4d3"
  "src/script/sign.cpp": "defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685"
  "src/script/descriptor.cpp": "211ccc956cbdcd119b8f505ec252b3ea9e0a23db"
  "src/addresstype.cpp": "e5bec305fcb0850a8423d3eccf5629d5b63882e7"
  "src/policy/policy.cpp": "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
  "src/policy/policy.h": "a852f6290f7189660cb31a3e8ad2690700d4e897"
  "src/validation.cpp": "eba2764918c84faf84d79da5546a1df8e25420a5"
  "src/validation.h": "9ea4b0da4d371ae797e88b19bd3b7d0bb3bca246"
  "src/consensus/params.h": "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
  "src/deploymentinfo.cpp": "d2680c06cd3265fb99ee9a7aebaaacbebc4b6c15"
  "src/kernel/chainparams.cpp": "485b51301810b5da4cb362e265fe582821df3d91"
  "src/kernel/chainparams.h": "24bb3c4ec82831d50fa5b907d42c1a1469ae45f8"
  "src/chainparams.cpp": "bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7"
  "src/node/miner.cpp": "358df02a2005145132e5f9aae26a6a6c1884c7e4"
  "src/rpc/blockchain.cpp": "4a38e20869ca21293f7144323812c437bd57dd5d"
  "src/rpc/rawtransaction.cpp": "ef643ba153c1d7722846b81e52fcc898bb943d78"
  "src/rpc/mempool.cpp": "ab6ba0912ef9059d53d611a666fc209027b283ab"
  "src/test/data/shrincs_vectors.json": "29175c1f53f024838b0aced093c51f31e63813f2"
  "src/test/data/p2mr_script_vectors.json": "4e357b50574dc2e5c053ace195c1c0aa7d616b5c"
  "src/test/data/p2mr_hybrid_secp256k1_vectors.json": "8edc966210718e40727c6b632dbd650adea97970"
  "src/test/data/p521_schnorr_vectors.json": "b7e2538f9e42af02f2ecfc4106abf69eb37e7239"
  "src/test/shrincs_tests.cpp": "bc8be2776216150bb0bb89a104c2d6bdd895706e"
  "src/test/p2mr_tests.cpp": "ca0e2ed550a0428f227bc8214aacd1a8085b41d5"
  "src/test/p521_tests.cpp": "4f0c500cbd5b22e7bfa647d8ee5d5b2387616240"
  "src/test/transaction_tests.cpp": "95c09c65e77876e811fead8877e0f140eeaaa24d"
  "src/test/fuzz/script_interpreter.cpp": "61e3ddedc964fecc14a6772af2749d6b3fcd7d21"
  "test/functional/feature_p2mr.py": "3e9387acd9aec9119c7053ecd25b466d0b985882"
  "test/functional/test_framework/p2mr.py": "c60c44d37441c2a1f128e05fe415a28bc49f39b3"
  "test/functional/test_framework/crypto/shrincs.py": "7077d4e78af987a3c97d4c58acf4e73be20c3ff8"
  "test/functional/test_framework/crypto/p521.py": "059df675256ef1f5632f3dcf8e0f214987d81d37"
  "test/functional/test_framework/script.py": "4db7bd882bbd698b400f2241ea2a0bcd2a36f683"
  "contrib/p2mr/demo.py": "b92d3cb27e2e29e62b06f9ef86fb2c7ba5fdef91"
  "contrib/p2mr/gen_hybrid_secp256k1_vectors.py": "792147e870b3af7f5115dedcad5509ed074320a2"
license: "MIT"
family: "A"
tier: "Tier-1"
bip_window: "f6ec72bce4835a4b881a759c464c34c1aeb6d7a8"
adapter: null
constant_time_claim: false
date_pinned: "2026-12-11"
changed_since_previous: "From `PIN-R1-net-node`. Unchanged: same commit and fields as R1."
unverified: ["constant_time_claim"]
---

# PIN-R2-net-node: SHRINCSNET node: bitcoin-dev P2MR + SHRINCS + P-521 (as deployed)

The node SHRINCSNET runs: branch `26-12-08-p2mr-shrincs-p521` of `shrincsnet/bitcoin-dev`, 104 commits and 155 files ahead of its `master` (merge base `d25470d992b72b1960729478e677473f5bf860a8`), on Bitcoin Core v32.1. It adds P2MR (witness v2) consensus and policy, leaf versions `0xc2` (PQC) and `0xc4` (P-521), the Tripwire, and its own C++ verifiers `src/crypto/shrincs.cpp` and `src/crypto/p521.cpp`. The prebuilt binaries offered for this commit are neither reproducible nor signed: **never run** them (protocol F3); build from this commit.

**Spec commit it implements:** `f6ec72bce4835a4b881a759c464c34c1aeb6d7a8` (`f6ec72b`, 2026-12-07), stated in `src/crypto/shrincs.h`; the functional-test framework's `test_framework/crypto/shrincs.py` copies `impl/shrincs.py` from the same commit. That is 77 commits before `PIN-R2-bip` (LEAD-A).

**As implemented, not normative.** This lane shows what one integration does. The normative references stay `PIN-R2-bip` and `PIN-R2-bip-impl`; a difference is a finding candidate, and which side it is on has to be established (AGENTS.md).

Paths: the security-relevant files changed against `master` (consensus, policy, crypto, script, vectors and tests, the spec document), from the audit's `changed_vs_default` list. CI, build, manual-page, network, fee-estimation and private-broadcast changes are left out; the whole tree at the commit is still the reference.

## Pin

- Repository: `shrincsnet/bitcoin-dev` (branch `26-12-08-p2mr-shrincs-p521`)
- Commit: `d8b78453361927175ce9c3c4465bd9294659f26a` (SHA-1 object format, 40 hex digits)
- Role in this review: As deployed: SHRINCSNET node (consensus, policy, SHRINCS and P-521 verifiers); Tier-1 priority
- Lane: as-deployed
- Family: A; tier Tier-1
- BIP window (spec commit it targets): f6ec72bce4835a4b881a759c464c34c1aeb6d7a8
- Constant-time claim: no (timing side-channel claims are out of scope while this is false, 01 §3.5)

## Paths

| Path | Blob or SHA-256 |
|---|---|
| `doc/p2mr-pqc.md` | `3b020bd70810c933a4b8315e2915e1bd0ffa10ea` |
| `src/crypto/shrincs.cpp` | `74d6838f409dd5d9856c448f94de7663683cc78b` |
| `src/crypto/shrincs.h` | `16941605aee7d1070b8108bc58901f2144aadc83` |
| `src/crypto/p521.cpp` | `bb13073c6608fbb56b3ed24eea569e7374ad8bae` |
| `src/crypto/p521.h` | `1bc0b9bd0ac95cd2de0755879d5d14b66ac149eb` |
| `src/script/p2mr.cpp` | `278cd0967b1820b5cfd21f2438c3ae7f04743952` |
| `src/script/p2mr.h` | `af08dee53b6899c412acbb289552cfe5f2bb3c4f` |
| `src/script/interpreter.cpp` | `2f3989308d270872db9e1c869b9084d232eb8925` |
| `src/script/interpreter.h` | `edd2912195585fd0d795dcefb7c6104d75c8eff9` |
| `src/script/script_error.cpp` | `f9d359153b60dc98328fa59f7740f4b013d2b9fe` |
| `src/script/script_error.h` | `9d5b49d33c7c75173b65ad32ffdeceabf9b581f6` |
| `src/script/sigcache.cpp` | `6319a2b97e14b7704b5197384759b321e2e286c3` |
| `src/script/sigcache.h` | `b45be26e5ddefb1063838c561bd8d9a2b269cbbe` |
| `src/script/solver.cpp` | `2fa9f5d7dc0cdf23cebe77a416159173ddc718ef` |
| `src/script/solver.h` | `38304cd3c5561f79411cb240a9c4ef17b3a3e4d3` |
| `src/script/sign.cpp` | `defaf4c9c3bc2d2e78ba837cfd02c62e4cea8685` |
| `src/script/descriptor.cpp` | `211ccc956cbdcd119b8f505ec252b3ea9e0a23db` |
| `src/addresstype.cpp` | `e5bec305fcb0850a8423d3eccf5629d5b63882e7` |
| `src/policy/policy.cpp` | `5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1` |
| `src/policy/policy.h` | `a852f6290f7189660cb31a3e8ad2690700d4e897` |
| `src/validation.cpp` | `eba2764918c84faf84d79da5546a1df8e25420a5` |
| `src/validation.h` | `9ea4b0da4d371ae797e88b19bd3b7d0bb3bca246` |
| `src/consensus/params.h` | `2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a` |
| `src/deploymentinfo.cpp` | `d2680c06cd3265fb99ee9a7aebaaacbebc4b6c15` |
| `src/kernel/chainparams.cpp` | `485b51301810b5da4cb362e265fe582821df3d91` |
| `src/kernel/chainparams.h` | `24bb3c4ec82831d50fa5b907d42c1a1469ae45f8` |
| `src/chainparams.cpp` | `bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7` |
| `src/node/miner.cpp` | `358df02a2005145132e5f9aae26a6a6c1884c7e4` |
| `src/rpc/blockchain.cpp` | `4a38e20869ca21293f7144323812c437bd57dd5d` |
| `src/rpc/rawtransaction.cpp` | `ef643ba153c1d7722846b81e52fcc898bb943d78` |
| `src/rpc/mempool.cpp` | `ab6ba0912ef9059d53d611a666fc209027b283ab` |
| `src/test/data/shrincs_vectors.json` | `29175c1f53f024838b0aced093c51f31e63813f2` |
| `src/test/data/p2mr_script_vectors.json` | `4e357b50574dc2e5c053ace195c1c0aa7d616b5c` |
| `src/test/data/p2mr_hybrid_secp256k1_vectors.json` | `8edc966210718e40727c6b632dbd650adea97970` |
| `src/test/data/p521_schnorr_vectors.json` | `b7e2538f9e42af02f2ecfc4106abf69eb37e7239` |
| `src/test/shrincs_tests.cpp` | `bc8be2776216150bb0bb89a104c2d6bdd895706e` |
| `src/test/p2mr_tests.cpp` | `ca0e2ed550a0428f227bc8214aacd1a8085b41d5` |
| `src/test/p521_tests.cpp` | `4f0c500cbd5b22e7bfa647d8ee5d5b2387616240` |
| `src/test/transaction_tests.cpp` | `95c09c65e77876e811fead8877e0f140eeaaa24d` |
| `src/test/fuzz/script_interpreter.cpp` | `61e3ddedc964fecc14a6772af2749d6b3fcd7d21` |
| `test/functional/feature_p2mr.py` | `3e9387acd9aec9119c7053ecd25b466d0b985882` |
| `test/functional/test_framework/p2mr.py` | `c60c44d37441c2a1f128e05fe415a28bc49f39b3` |
| `test/functional/test_framework/crypto/shrincs.py` | `7077d4e78af987a3c97d4c58acf4e73be20c3ff8` |
| `test/functional/test_framework/crypto/p521.py` | `059df675256ef1f5632f3dcf8e0f214987d81d37` |
| `test/functional/test_framework/script.py` | `4db7bd882bbd698b400f2241ea2a0bcd2a36f683` |
| `contrib/p2mr/demo.py` | `b92d3cb27e2e29e62b06f9ef86fb2c7ba5fdef91` |
| `contrib/p2mr/gen_hybrid_secp256k1_vectors.py` | `792147e870b3af7f5115dedcad5509ed074320a2` |

## Permalinks

- Repository at the pinned commit: https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a
- `doc/p2mr-pqc.md`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md
- `src/crypto/shrincs.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp
- `src/crypto/shrincs.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.h
- `src/crypto/p521.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp
- `src/crypto/p521.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.h
- `src/script/p2mr.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.cpp
- `src/script/p2mr.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/p2mr.h
- `src/script/interpreter.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp
- `src/script/interpreter.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.h
- `src/script/script_error.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/script_error.cpp
- `src/script/script_error.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/script_error.h
- `src/script/sigcache.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp
- `src/script/sigcache.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.h
- `src/script/solver.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.cpp
- `src/script/solver.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/solver.h
- `src/script/sign.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sign.cpp
- `src/script/descriptor.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/descriptor.cpp
- `src/addresstype.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/addresstype.cpp
- `src/policy/policy.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp
- `src/policy/policy.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h
- `src/validation.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp
- `src/validation.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.h
- `src/consensus/params.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h
- `src/deploymentinfo.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/deploymentinfo.cpp
- `src/kernel/chainparams.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp
- `src/kernel/chainparams.h`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.h
- `src/chainparams.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp
- `src/node/miner.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/node/miner.cpp
- `src/rpc/blockchain.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/blockchain.cpp
- `src/rpc/rawtransaction.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/rawtransaction.cpp
- `src/rpc/mempool.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/mempool.cpp
- `src/test/data/shrincs_vectors.json`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/shrincs_vectors.json
- `src/test/data/p2mr_script_vectors.json`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json
- `src/test/data/p2mr_hybrid_secp256k1_vectors.json`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_hybrid_secp256k1_vectors.json
- `src/test/data/p521_schnorr_vectors.json`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p521_schnorr_vectors.json
- `src/test/shrincs_tests.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/shrincs_tests.cpp
- `src/test/p2mr_tests.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp
- `src/test/p521_tests.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p521_tests.cpp
- `src/test/transaction_tests.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/transaction_tests.cpp
- `src/test/fuzz/script_interpreter.cpp`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/fuzz/script_interpreter.cpp
- `test/functional/feature_p2mr.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/feature_p2mr.py
- `test/functional/test_framework/p2mr.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/p2mr.py
- `test/functional/test_framework/crypto/shrincs.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/shrincs.py
- `test/functional/test_framework/crypto/p521.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/crypto/p521.py
- `test/functional/test_framework/script.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/test/functional/test_framework/script.py
- `contrib/p2mr/demo.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/contrib/p2mr/demo.py
- `contrib/p2mr/gen_hybrid_secp256k1_vectors.py`: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/contrib/p2mr/gen_hybrid_secp256k1_vectors.py

## License

Upstream license as stated: `MIT` (GitHub API). The test-framework copy of the SHRINCS Python implementation says it is `CC0-1.0 OR MIT` from upstream.

**First party (`first_party: true`, owner decision 2026-12-11, ADR 0023, protocol 2.3).** This is the shrincsnet organisation's own code, not an upstream third party. The clean-room limits (protocol F5, F6, 6.7) do not apply: its vectors, tests and code excerpts may be copied with attribution under its MIT licence, and reads are not limited to this commit (A4). Files it copied from SHRINCS upstream, such as `test/functional/test_framework/crypto/shrincs.py` (a copy of `impl/shrincs.py`), keep their upstream licence notice (`CC0-1.0 OR MIT`). Findings still cite this pin, or another exact full commit, as evidence. Fix or test PRs against it follow protocol A8; humans merge.

## Attribution (Template C, docs/02 §3.3)

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution; files it copied from SHRINCS upstream keep their own notice.

Fields marked unverified: `constant_time_claim`. They need checking against upstream before any finding relies on them.
