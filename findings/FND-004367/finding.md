---
id: "FND-004367"
type: "finding"
title: "-signetblocktime=1209600 aborts bitcoind in GetMinimumTime and quadruples difficulty every block"
summary: "ReadSigNetArgs accepts -signetblocktime=1209600, making DifficultyAdjustmentInterval() 1. GetMinimumTime then hits Assert(pindexPrev->GetAncestor(height)) on nullptr, aborting bitcoind on getmininginfo and getblocktemplate, while pow.cpp quadruples difficulty every block."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
baseline: "R1"
finding_type: "impl-bug"
targets: ["COD-net-node-pow-params", "IMP-net-node"]
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect'). No cryptographic security property or default/SHRINCSNET signet (600 s or 150 s) is affected, but an explicitly accepted custom-signet CLI boundary value (-signetblocktime=1209600) causes an unconditional release-build SIGABRT crash on read-only and mining RPCs (getmininginfo, getblocktemplate) and breaks consensus PoW retargeting by quadrupling difficulty every block."
claim: "Under the condition that shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) is started as a custom signet with -signetchallenge=<hex> and -signetblocktime=1209600 (the upper boundary accepted by ReadSigNetArgs at src/chainparams.cpp:123-133, giving DifficultyAdjustmentInterval() == 1), (1) calling getmininginfo, getblocktemplate, or any CreateNewBlock path aborts bitcoind with SIGABRT in node::GetMinimumTime (src/node/miner.cpp:69-73) because first_height equals pindexPrev->nHeight + 1 so pindexPrev->GetAncestor(first_height) returns nullptr into Assert(), and (2) GetNextWorkRequired/CalculateNextWorkRequired (src/pow.cpp:20,42-60) sets pindexFirst == pindexLast, computes nActualTimespan == 0, clamps to nPowTargetTimespan / 4, and quadruples required PoW difficulty on every single block regardless of actual block timestamps, contrary to the option validation and help text accepting any divisor of two weeks."
assumptions:
  - "The node runs shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) in custom signet mode (-signet -signetchallenge=<hex>)."
  - "The operator sets -signetblocktime=1209600 (the exact two-week upper bound accepted by ReadSigNetArgs)."
  - "No assumption on build type: src/util/check.h:83-85 and L116 forbid compiling with NDEBUG and always abort on Assert()."
evidence: "Static code audit of shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a: src/chainparams.cpp blob bd45bd37, src/kernel/chainparams.cpp blob 485b5130, src/consensus/params.h blob 2ef4a7cf, src/node/miner.cpp blob 358df02a, src/chain.cpp blob b066f0f7, src/pow.cpp blob 9a9f4e58, src/rpc/mining.cpp blob fac63f7d, src/rpc/server_util.cpp blob 4b165d40, src/util/check.h blob e4d39bfa) plus live local custom-signet reproduction against the compiled node binary (evidence/repro_signetblocktime_1209600.py and evidence/results.txt). With -signet -signetchallenge=51 -signetblocktime=1209600: (1) getmininginfo terminates bitcoind with exit code -6 (SIGABRT) and stderr 'node/miner.cpp:71 int64_t node::GetMinimumTime(const CBlockIndex *, const int64_t): Assertion `pindexPrev->GetAncestor(first_height)` failed.'; (2) getblocktemplate produces the identical SIGABRT crash at node/miner.cpp:71; (3) submitting 80-byte headers spaced by exact +1,209,600 s via submitheader rejects height-1 genesis bits 0x1e0377ae with bad-diffbits, accepts 4x harder 0x1e00ddeb (hash 00000069...5c3e, difficulty 0.004506100821143793 = 4.0x genesis), rejects height-2 unchanged bits 0x1e00ddeb with bad-diffbits, and accepts 16x harder 0x1d377ac0 (hash 00000018...ace3, difficulty 0.01802440328457517 = 16.0x genesis); (4) negative controls -signetblocktime=604800 (interval 2) and -signetblocktime=150 (interval 8064) succeed on getmininginfo, getblocktemplate, and submitheader at height 1 with 0x1e0377ae."
finder_confidence: 0.99
prior_art: "Checked all merged findings, coverage records, CON-prior-art-* concepts, and open PRs on shrincsnet/shrincs.review (upstream/main) for signetblocktime, GetMinimumTime, DifficultyAdjustmentInterval, and 1209600. FND-003665 covers stock Bitcoin Core rejecting block 4032 on signetblocktime=150; COV-LSE-000217 and COV-LSE-000391 inspect ReadSigNetArgs and conclude -signetblocktime is validated without testing the upper bound 1209600 or its interaction with GetMinimumTime and pow.cpp. None of the CON-prior-art-* concepts (all upstream SHRINCS spec items) or any open PR reports this crash or retarget collapse."
task: "unsolicited-finding"
lease: "LSE-005380"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/chainparams.cpp"
    blob: "bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7"
    lines: "123-133"
    symbol: "ReadSigNetArgs"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L123-L133"
  - pin: "PIN-R1-net-node"
    path: "src/kernel/chainparams.cpp"
    blob: "485b51301810b5da4cb362e265fe582821df3d91"
    lines: "521-522"
    symbol: "SigNetParams::SigNetParams"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp#L521-L522"
  - pin: "PIN-R1-net-node"
    path: "src/consensus/params.h"
    blob: "2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a"
    lines: "134-140"
    symbol: "Consensus::Params::DifficultyAdjustmentInterval"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L134-L140"
  - pin: "PIN-R1-net-node"
    path: "src/node/miner.cpp"
    blob: "358df02a2005145132e5f9aae26a6a6c1884c7e4"
    lines: "57-75"
    symbol: "node::GetMinimumTime"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/node/miner.cpp#L57-L75"
links:
  - type: "about"
    target: "COD-net-node-pow-params"
    note: "ReadSigNetArgs accepts -signetblocktime=1209600, yielding DifficultyAdjustmentInterval() == 1"
  - type: "about"
    target: "IMP-net-node"
    note: "getmininginfo and getblocktemplate abort bitcoind; pow.cpp quadruples difficulty every block"
license: "MIT"
---

# -signetblocktime=1209600 aborts bitcoind in GetMinimumTime and quadruples difficulty every block

## What the text says

In `shrincsnet/bitcoin-dev`, `ReadSigNetArgs` (`src/chainparams.cpp` lines 123-133) validates the custom-signet option `-signetblocktime=<seconds>` by rejecting values `<= 0`, values `> 1209600` (two weeks), or values that do not divide `1209600`. Passing `-signetblocktime=1209600` is accepted, setting `nPowTargetSpacing` to `1209600` (`src/kernel/chainparams.cpp` line 522) and `DifficultyAdjustmentInterval()` to `1` (`src/consensus/params.h` line 140).

## The issue

In the SHRINCSNET node (`shrincsnet/bitcoin-dev`), when `DifficultyAdjustmentInterval()` is `1`, two invariants break immediately. First, `node::GetMinimumTime` (`src/node/miner.cpp` lines 69-73) evaluates `height % 1 == 0`, computes `first_height = height` (one above `pindexPrev->nHeight`), passes that to `pindexPrev->GetAncestor`, receives `nullptr`, and aborts `bitcoind` via `Assert()`. Second, `GetNextWorkRequired` (`src/pow.cpp` lines 42-47) sets `pindexFirst` equal to `pindexLast`, giving `nActualTimespan = 0`, which `CalculateNextWorkRequired` clamps to a quarter of two weeks, quadrupling difficulty on every block regardless of timestamps.

## Does it matter

The crash does not affect default 600-second signets or 150-second SHRINCSNET signets, and breaks no cryptographic property; I claim low severity. However, any custom signet configured at the accepted upper boundary crashes on the read-only `getmininginfo` RPC and every `getblocktemplate` call, and its chain becomes unmineable within blocks due to exponential difficulty growth.

## What would fix it

Tighten the upper bound in `ReadSigNetArgs` (`src/chainparams.cpp` line 129) to reject values where `TIMESPAN / *value < 2` (for example `*value >= TIMESPAN`, or a larger minimum interval such as `>= 10` blocks to avoid severe retarget distortion), and guard `GetMinimumTime` against `difficulty_adjustment_interval <= 1`.

## Words I introduce

None.

---

## Detailed technical analysis

### Attribution (Template C)

Code excerpts below are from `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): excerpts copied with this attribution; files it copied from SHRINCS upstream keep their own notice.

### 1. Root cause in `ReadSigNetArgs`

`ReadSigNetArgs` in `src/chainparams.cpp` lines 123-133 (blob `bd45bd37a4cd259f6d081c286c6cfaf9fe4b66a7`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chainparams.cpp#L123-L133)) checks only divisibility of `TIMESPAN = 14 * 24 * 60 * 60 = 1,209,600`:

```cpp
    if (const auto value{args.GetIntArg("-signetblocktime")}) {
        if (!args.IsArgSet("-signetchallenge")) {
            throw std::runtime_error("-signetblocktime needs a custom signet: set -signetchallenge.");
        }
        // The retarget period stays two weeks, and has to be a whole number of blocks.
        constexpr int64_t TIMESPAN{14 * 24 * 60 * 60};
        if (*value <= 0 || *value > TIMESPAN || TIMESPAN % *value != 0) {
            throw std::runtime_error(strprintf("-signetblocktime must be a number of seconds that divides two weeks, not '%d'.", *value));
        }
        options.pow_target_spacing = *value;
    }
```

When `-signetblocktime=1209600` is supplied, `*value == TIMESPAN`, so the guard passes. `SigNetParams::SigNetParams` (`src/kernel/chainparams.cpp` lines 521-522, blob `485b51301810b5da4cb362e265fe582821df3d91`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/kernel/chainparams.cpp#L521-L522)) sets `consensus.nPowTargetTimespan = 1209600` and `consensus.nPowTargetSpacing = 1209600`. `Consensus::Params::DifficultyAdjustmentInterval()` (`src/consensus/params.h` line 140, blob `2ef4a7cfca90de08e21ca1e8d2de9c5583b8f07a`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/consensus/params.h#L134-L140)) returns `1209600 / 1209600 == 1`.

### 2. Release-build `SIGABRT` in `node::GetMinimumTime`

`node::GetMinimumTime` (`src/node/miner.cpp` lines 57-75, blob `358df02a2005145132e5f9aae26a6a6c1884c7e4`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/node/miner.cpp#L57-L75)) implements the BIP 54 Murch-Zawy rule assuming `difficulty_adjustment_interval >= 2`:

```cpp
    // Height of block to be mined.
    const int height{pindexPrev->nHeight + 1};
    ...
    // Account for the BIP54 Murch-Zawy rule on all networks: the last block of
    // a difficulty adjustment period may not be earlier than its first block.
    if (height % difficulty_adjustment_interval == difficulty_adjustment_interval - 1) {
        const int first_height{height - static_cast<int>(difficulty_adjustment_interval) + 1};
        const CBlockIndex* first_block{Assert(pindexPrev->GetAncestor(first_height))};
        min_time = std::max<int64_t>(min_time, first_block->GetBlockTime());
    }
```

With `difficulty_adjustment_interval == 1`:

1. `height % 1 == 0 == 1 - 1` is true for every candidate block height `height = pindexPrev->nHeight + 1 >= 1`.
2. `first_height = height - 1 + 1 = pindexPrev->nHeight + 1`, which is strictly greater than `pindexPrev->nHeight`.
3. `CBlockIndex::GetAncestor(int height)` (`src/chain.cpp` lines 82-86, blob `b066f0f7c68958fa2b637fee2d397266c0f93b61`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/chain.cpp#L82-L86)) immediately returns `nullptr` whenever `height > nHeight`.
4. `Assert(...)` (`src/util/check.h` lines 83-85 and 116, blob `e4d39bfaf79faecc02644ce183ca37206e193096`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/util/check.h#L83-L116)) is unconditionally active (compiling with `NDEBUG` is a preprocessor error) and invokes `assertion_fail`, aborting `bitcoind` with `SIGABRT`.

All four call sites reaching `GetMinimumTime` trigger the crash:

- **`getmininginfo` (read-only RPC):** `src/rpc/mining.cpp` line 511 (blob `fac63f7df8c8e3cc538682a3ebcebf7c64aef9e0`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/mining.cpp#L509-L517)) -> `NextEmptyBlockIndex` (`src/rpc/server_util.cpp` line 144, blob `4b165d4024e8221e34fe2d96f050b0b6107ffd16`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/server_util.cpp#L140-L153)) -> `UpdateTime` -> `GetMinimumTime`.
- **`getblocktemplate`:** `src/rpc/mining.cpp` line 909 (`createNewBlock`), line 920 (`UpdateTime`), and line 1035 (`GetMinimumTime`) ([permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/rpc/mining.cpp#L905-L922)).
- **`BlockAssembler::CreateNewBlock`:** `src/node/miner.cpp` line 234 ([permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/node/miner.cpp#L232-L237)), reached by `getblocktemplate`, `generateblock`, `generatetoaddress`, `generatetodescriptor`, and IPC `Mining::createNewBlock`.

### 3. Consensus PoW retarget collapse in `pow.cpp`

Even if block headers are produced externally and submitted via `submitheader`, `submitblock`, or P2P `headers`, `GetNextWorkRequired` (`src/pow.cpp` lines 14-48, blob `9a9f4e58178b82a6741b4f5a2a8c0ef02f89d0c7`, [permalink](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/pow.cpp#L14-L61)) computes:

```cpp
    // Only change once per difficulty adjustment interval
    if ((pindexLast->nHeight+1) % params.DifficultyAdjustmentInterval() != 0)
    ...
    // Go back by what we want to be 14 days worth of blocks
    int nHeightFirst = pindexLast->nHeight - (params.DifficultyAdjustmentInterval()-1);
    assert(nHeightFirst >= 0);
    const CBlockIndex* pindexFirst = pindexLast->GetAncestor(nHeightFirst);
    assert(pindexFirst);

    return CalculateNextWorkRequired(pindexLast, pindexFirst->GetBlockTime(), params);
```

When `DifficultyAdjustmentInterval() == 1`:

- `(pindexLast->nHeight + 1) % 1 != 0` is always false, so every block retargets.
- `nHeightFirst == pindexLast->nHeight`, so `pindexFirst == pindexLast`.
- In `CalculateNextWorkRequired` (`src/pow.cpp` lines 56-60), `nActualTimespan = pindexLast->GetBlockTime() - pindexFirst->GetBlockTime() = 0`, which is unconditionally clamped to `nPowTargetTimespan / 4` (`302,400`).
- Every block's target is multiplied by `1/4` (`4x` difficulty per block), independent of the actual time elapsed between blocks. Starting from signet genesis `nBits = 0x1e0377ae` (`difficulty = 0.001126515290698186`), height 1 requires `0x1e00ddeb` (`4x`), height 2 requires `0x1d377ac0` (`16x`), height 3 requires `0x1d0ddeb0` (`64x`), and so on until PoW is unmineable.

### 4. Live reproduction results

Executed `evidence/repro_signetblocktime_1209600.py` against the compiled `bitcoind` and `bitcoin-cli` from `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a` (full output in `evidence/results.txt`):

| Case | `-signetblocktime` | Action | Observed result |
|---|---|---|---|
| 1 | `1209600` (interval 1) | `getmininginfo` | `bitcoind` exits `-6` (`SIGABRT`): `node/miner.cpp:71 ... Assertion 'pindexPrev->GetAncestor(first_height)' failed.` |
| 2 | `1209600` (interval 1) | `getblocktemplate '{"rules":["segwit","signet"]}'` | `bitcoind` exits `-6` (`SIGABRT`) at the identical `node/miner.cpp:71` assertion |
| 3a | `1209600` (interval 1) | `submitheader` h=1 (`+1,209,600 s`, `0x1e0377ae`, 1x) | Rejected (`rc=25`, `bad-diffbits`) |
| 3b | `1209600` (interval 1) | `submitheader` h=1 (`+1,209,600 s`, `0x1e00ddeb`, 4x) | Accepted (`00000069...5c3e`, `difficulty = 0.004506100821143793`) |
| 3c | `1209600` (interval 1) | `submitheader` h=2 (`+1,209,600 s`, `0x1e00ddeb`, 4x) | Rejected (`rc=25`, `bad-diffbits`) |
| 3d | `1209600` (interval 1) | `submitheader` h=2 (`+1,209,600 s`, `0x1d377ac0`, 16x) | Accepted (`00000018...ace3`, `difficulty = 0.01802440328457517`) |
| 4.1 | `604800` (interval 2) | `getmininginfo`, `getblocktemplate`, `submitheader` h=1 (`0x1e0377ae`) | All three succeed (`next.bits = 1e0377ae`, `mintime = 1598918401`) |
| 4.2 | `150` (interval 8064) | `getmininginfo`, `getblocktemplate`, `submitheader` h=1 (`0x1e0377ae`) | All three succeed (`next.bits = 1e0377ae`, `mintime = 1598918401`) |

### 5. Scope and boundary notes

- **Does not affect standard or SHRINCSNET signets:** `-signetblocktime=600` (default, interval 2016) and `-signetblocktime=150` (SHRINCSNET, interval 8064) never satisfy `first_height > pindexPrev->nHeight`.
- **Related boundary (`-signetblocktime=604800`, interval 2):** At `interval == 2`, `first_height = height - 1 == pindexPrev->nHeight`, so `GetMinimumTime` does not crash. However, Bitcoin's off-by-one retarget span (`interval - 1` inter-block gaps divided by `nPowTargetTimespan`) measures `1` gap against a 2-block timespan, causing steady on-schedule blocks to double difficulty every 2 blocks. Requiring `DifficultyAdjustmentInterval() >= 2` eliminates the crash and zero-timespan clamp; imposing a sensible minimum interval (or maximum `-signetblocktime` such as `<= 3600`) also avoids severe off-by-one retarget distortion.
- **Small-value boundary (informational note):** On the opposite end, `ReadSigNetArgs` accepts `-signetblocktime <= 12` (11 divisors of `1,209,600`), where `src/net_processing.cpp` line 4543 (blob `76f352f60a5f509f9ef0d288d16ebf9d71a12fcd`) computes `nPrunedBlocksLikelyToHave = MIN_BLOCKS_TO_KEEP - 3600 / nPowTargetSpacing <= -12`, preventing pruned nodes from serving `getblocks` inventory. That is separate from the `1209600` crash claimed here.
