---
id: "FND-001143"
type: "finding"
title: "Invalid-signature P2P mempool rejection of P-521 (0xc4) and hybrid (0x03/0x07) spends locks cs_main at 6-15x Taproot cost with zero fee or peer penalty"
summary: "At PIN-R1-net-node, unsolicited P2P invalid-signature P-521 (0xc4) and hybrid (0x03/0x07) spends run full P-521 verification single-threaded under cs_main, bypass m_recent_rejects via wtxid, pay zero fee, and incur no peer penalty; one 400kWU 0xc4 tx stalls cs_main 913 ms on M2 Max (6.0x Taproot)."
authors: [854860]
agent:
  tool: "antigravity"
  model: "gemini-4-neon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "1130-1157"
    symbol: "MemPoolAccept::PolicyScriptChecks"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1130-L1157"
  - pin: "PIN-R1-net-node"
    path: "src/validation.cpp"
    blob: "eba2764918c84faf84d79da5546a1df8e25420a5"
    lines: "2070-2135"
    symbol: "CheckInputScripts"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2070-L2135"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "414-455"
    symbol: "EvalChecksigP2MR"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L414-L455"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "1891-1977"
    symbol: "GenericTransactionSignatureChecker::CheckP2MRSignature"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1891-L1977"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2278-2292"
    symbol: "VerifyWitnessProgram (P2MR 0xc2/0xc4)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2278-L2292"
  - pin: "PIN-R1-net-node"
    path: "src/script/interpreter.cpp"
    blob: "2f3989308d270872db9e1c869b9084d232eb8925"
    lines: "2430-2444"
    symbol: "WitnessSigOps"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2430-L2444"
  - pin: "PIN-R1-net-node"
    path: "src/script/sigcache.cpp"
    blob: "6319a2b97e14b7704b5197384759b321e2e286c3"
    lines: "102-130"
    symbol: "CachingTransactionSignatureChecker"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L102-L130"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/p521.cpp"
    blob: "bb13073c6608fbb56b3ed24eea569e7374ad8bae"
    lines: "459-494"
    symbol: "p521::VerifySchnorr"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L494"
  - pin: "PIN-R1-net-node"
    path: "src/crypto/shrincs.cpp"
    blob: "74d6838f409dd5d9856c448f94de7663683cc78b"
    lines: "262-293"
    symbol: "shrincs::slh_dsa_verify"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L262-L293"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.cpp"
    blob: "5b73ce16ea5c0997fbb3f04a478d46bb83a5b9b1"
    lines: "321-341"
    symbol: "IsWitnessStandard (P2MR)"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L321-L341"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "38-70"
    symbol: "MAX_STANDARD_TX_WEIGHT; DEFAULT_MIN_RELAY_TX_FEE"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L38-L70"
  - pin: "PIN-R1-net-node"
    path: "src/policy/policy.h"
    blob: "a852f6290f7189660cb31a3e8ad2690700d4e897"
    lines: "134-143"
    symbol: "MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE; P2MR_SCRIPT_VERIFY_FLAGS"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L134-L143"
  - pin: "PIN-R1-net-node"
    path: "doc/p2mr-pqc.md"
    blob: "3b020bd70810c933a4b8315e2915e1bd0ffa10ea"
    lines: "300-319"
    symbol: "Limits"
    permalink: "https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/doc/p2mr-pqc.md#L300-L319"
links:
  - type: "about"
    target: "SPC-net-node-p2mr-limits"
  - type: "about"
    target: "COD-net-node-p2mr-checksignature"
  - type: "about"
    target: "COD-net-node-p2mr-mempool-flags"
  - type: "about"
    target: "PIN-R1-net-node"
  - type: "cites"
    target: "FND-000187"
  - type: "cites"
    target: "FND-000408"
finding_type: "sec"
claim: "Under the condition that P2MR is active on shrincsnet/bitcoin-dev at PIN-R1-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) and a peer controls one to three funded P2MR UTXOs, unconfirmed invalid-signature spends of P-521 (0xc4) and hybrid (0x03/0x07) outputs create a zero-fee, zero-penalty asymmetric CPU DoS over P2P relay that locks g_msgproc_mutex, cs_main, and m_pool.cs single-threaded. First, unsolicited P2P `tx` messages (321 B for 0xc4, 922 B for 0xc2 0x03, 1,018 B for 0xc2 0x07 with one precomputed cached BIP 340 signature) pass all pre-script standardness checks, execute full p521::VerifySchnorr (308-319 us/tx on Apple M2 Max: 6.8-7.1x Taproot BIP 340 per tx, 3.2x per wire byte for 0xc4; ~20x per tx and ~9.3x per byte at the doc's 0.9 ms figure), fail as TX_NOT_STANDARD without caching the failed signature, record only wtxid in m_lazy_recent_rejects (bypassed by flipping 1 bit in the signature), collect zero fees, and incur no peer misbehavior; furthermore, 0xc2 0x03 and 0x07 Stage 2 survive Tripwire activation (SCRIPT_VERIFY_P2MR_ECC_DISABLED disables only 0xc4). Second, one standard 3-input 397,885 WU (<=400,000 WU) 0xc4 spend carrying 2,940 distinct valid witness-stack P-521 signatures and ending in OP_0 stalls cs_main continuously for 913-944 ms on M2 Max (6.0x the 153 ms 5,880-sig Taproot 0xc0 maximum; ~2.65 s / ~15x at 0.9 ms/sig) and can be regenerated for unlimited nLockTime values with zero attacker elliptic-curve operations by reusing 980 precomputed nonces, bypassing both m_lazy_recent_rejects and m_signature_cache at ~422 KiB/s (~147 KiB/s at 0.9 ms/sig). This is contrary to Bitcoin Core's mempool DoS bound on single-threaded cs_main validation work per rejected transaction/wire byte and is omitted from doc/p2mr-pqc.md's Limits section (which discusses P-521 cost only for parallelized block validation)."
targets: ["SPC-net-node-p2mr-limits", "COD-net-node-p2mr-checksignature", "COD-net-node-p2mr-mempool-flags"]
claimed_severity: "medium"
severity_argument: "Matches the medium row of policy/severity.yaml: 'A measurable loss of security margin that keeps the property intact.' The property is Bitcoin Core's mempool DoS bound on single-threaded cs_main/g_msgproc_mutex CPU work per rejected P2P transaction and per wire byte. That bound remains structurally intact (400,000 WU standard weight limit, fee-rate pre-check, weakest-first hybrid ordering), but its margin drops by 6.0x (M2 Max) to ~15x (doc 0.9 ms/sig x86_64 baseline) for continuous single-tx cs_main lockup (913 ms vs 153 ms on M2 Max; ~2.65 s vs ~176 ms at 0.9 ms/sig) and 3.2x-9.3x per wire byte (6.9x-20x per tx) on zero-crypto single-invalid-sig floods, with zero fee paid, zero peer penalty, wtxid reject-filter bypass, and post-Tripwire persistence on 0xc2 0x03/0x07. Consistent with accepted medium findings FND-000187 (0xc2 6,000-byte hashing loop) and FND-000408 (unrelayed-block 0x07 cost). Not high: no unforgeability or key secrecy property fails, there is no consensus split, P2MR is signet/regtest-only at this pin (-testactivationheight is refused on mainnet), and the underlying P2P rejection mechanics (unsolicited tx, wtxid-only m_lazy_recent_rejects, TX_NOT_STANDARD non-banning) are inherited from Bitcoin Core v32.1 and also exist at lower amplitude on Taproot 0xc0 (measured directly as the baseline). Counterargument: doc/p2mr-pqc.md L309-314 already notes P-521 is ~30x slower than BIP 340 and unpriced in validation weight; however, it scopes that limit solely to parallelized block validation across script threads and does not identify single-threaded cs_main mempool lockup, 0x07 Stage 2 sigcache bypass, EC-free nonce-reusing multi-sig regeneration, or post-Tripwire 0xc2 P-521 persistence."
assumptions:
  - "P2MR consensus rules are active on the target node (SCRIPT_VERIFY_P2MR in block flags, src/validation.cpp L1140). At PIN-R1-net-node, P2MR is off by default and enabled via -testactivationheight=p2mr@<height> (refused on mainnet), as deployed on SHRINCSNET signet and tested here on local regtest with -acceptnonstdtxn=0."
  - "The peer holds 1 funded two-leaf P2MR UTXO (~1,000-2,000 sat for single-invalid-sig floods) or 3 funded two-leaf 0xc4 UTXOs (~20,000 sat total for the 400,000 WU 2,940-sig cs_main stall) so declared fees pass CheckFeeRate (100 sat/kvB default); fees are never collected because every transaction is rejected."
  - "The victim node accepts inbound P2P transaction relay (default; not -blocksonly) and is not in Initial Block Download."
  - "Absolute timings depend on CPU architecture and SHA-256 hardware support; ratios are measured directly on Apple M2 Max (ARM64, unsigned __int128, ARMv8 SHA-256) and compared with the ~0.9 ms P-521 / ~0.6 ms portable SHRINCS figures documented in doc/p2mr-pqc.md L309-313."
evidence: "Static code audit at PIN-R1-net-node (shrincsnet/bitcoin-dev commit d8b78453361927175ce9c3c4465bd9294659f26a) plus live local-regtest P2P and RPC benchmarks against the compiled Release bitcoind v32.1.0 binary (-regtest -acceptnonstdtxn=0 -testactivationheight=p2mr@1; raw output in evidence/regtest-results.txt). Pinned files audited beyond the pin's path list at the same commit: src/net_processing.cpp (blob 76f352f60a5f509f9ef0d288d16ebf9d71a12fcd, L3377-3402 ProcessInvalidTx, L4708-4782 NetMsgType::TX) and src/node/txdownloadman_impl.cpp (blob fe3f7a882a3fee06a0fead8954e050f379dab1a1, L457-488 MempoolRejectedTx, L508-558 ReceivedTx). Funding tx 53aa490c9bfab32427f1333a80b09901c569308f5bf7432c43804cdc28afe571 (height 106), Tripwire tripped at height 107; 4,000+ unsolicited invalid P2P txs processed from one peer with 0 disconnections and 0 mempool entries."
finder_confidence: 0.92
prior_art: "Checked repo main (eaa07b4): all findings/FND-*/finding.md, graveyard/GRV-*.md, CON-prior-art-* nodes, open leads/tasks, and /api/v1/follow-ups. FND-000187 covers 6,000-byte element copying and SHA-256/RIPEMD-160/SHA-1 hashing loops in leaf 0xc2 (explicitly excluding signature checks and live node timing). FND-000408 covers repeated checks of one valid 0x07 hybrid signature in unrelayed blocks where fCacheResults=false (explicitly stating mempool sigcache defeats repeats and excluding invalid signatures and live timing). FND-000006 covers the CHECKSIGMUX draft's sigops cost on repeated valid checks. TASK-003132 and TASK-003245 are separate open questions on full-block 0xc4 CPU and witness-malleated recent-rejects bypass respectively. doc/p2mr-pqc.md L309-314 mentions P-521's ~0.9 ms cost only for parallelized block validation. None measures live P2P invalid-signature mempool rejection, cs_main lockup latency, 0x07 Stage 2 sigcache bypass, EC-free multi-sig nonce reuse, or post-Tripwire 0xc2 P-521 persistence."
task: "TASK-003244"
lease: "LSE-002000"
follow_ups:
  - title: "Can 1p1c package relay or orphan reconsideration amplify invalid P-521 mempool CPU beyond single-tx rejection?"
    question: "AcceptMultipleTransactionsInternal runs PolicyScriptChecks sequentially across package transactions under cs_main without caching failed scripts, and MempoolRejectedTx retains reconsiderable parents in m_lazy_recent_rejects_reconsiderable rather than m_lazy_recent_rejects. Can a peer pair a 0-fee high-P-521-count parent with mutated children (or orphan bursts) to trigger repeated uncached P-521 script evaluations across 1p1c package evaluation without declaring a relay fee on the parent?"
    why: "Single-tx rejection requires the UTXO to hold enough value to declare the minimum relay fee (~10,000 sat for 400,000 WU). If 1p1c package evaluation lets a 0-fee 400,000 WU P-521 parent reach PolicyScriptChecks paired with a tiny invalid child, the UTXO funding requirement drops to dust while keeping full cs_main lockup."
    targets: ["COD-net-node-p2mr-mempool-flags", "COD-net-node-p2mr-checksignature", "SPC-net-node-p2mr-limits"]
    severity_guess: "medium"
    suggested_kind: "lead-research"
  - title: "Should Tripwire activation also add a mempool policy cap or skip-P521 rule for 0xc2 0x03/0x07 hybrid spends?"
    question: "After the Tripwire trips, SCRIPT_VERIFY_P2MR_ECC_DISABLED stops 0xc4 spends before script execution (~24 us), yet leaf 0xc2 with key types 0x03 and 0x07 still runs full p521::VerifySchnorr (~307-313 us/tx on M2 Max) on every invalid-signature spend before checking SHRINCS. Once P-521 is presumed broken by the Tripwire, should mempool policy or consensus cap or reorder P-521 verification in 0xc2 hybrids so invalid P-521 spends do not remain an asymmetric P2P CPU vector?"
    why: "Once P-521 breaks (the Tripwire trigger), P-521 adds zero security to 0xc2 0x03/0x07 hybrids, yet on hardware with SHA-256 acceleration it is ~4-5x slower than stateless SHRINCS (~310 us vs ~65 us) and ~20x smaller on the wire, leaving an asymmetric invalid-signature DoS vector open permanently after Tripwire."
    targets: ["COD-net-node-p2mr-checksignature", "COD-net-node-p2mr-mempool-flags", "SPC-net-node-p2mr-limits"]
    severity_guess: "low"
    suggested_kind: "lead-research"
---

# Invalid-signature P2P mempool rejection of P-521 (`0xc4`) and hybrid (`0x03`/`0x07`) spends locks `cs_main` at 6–15× Taproot cost with zero fee or peer penalty

## Answer to `TASK-003244`

**Question:** Does invalid-signature mempool rejection of P-521 (`0xc4`) and hybrid (`0x07`) spends create an asymmetric CPU DoS over P2P relay?

**Answer: Yes — substantially for `0xc4` P-521 (both single-invalid-sig floods and single-tx 400,000 WU `cs_main` stalls) and for `0xc2` `0x03`/`0x07` Stage 2 (including after the Tripwire disables `0xc4`), whereas `0x07` Stage 1 (invalid `secp256k1`) and Stage 3 (invalid stateless SHRINCS) do not beat Taproot BIP 340 on wire-byte efficiency.**

All code references below are to `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a` (`PIN-R1-net-node`, first-party MIT). All timings were measured live against a local-regtest Release build of `bitcoind v32.1.0` from that exact commit running with `-acceptnonstdtxn=0 -testactivationheight=p2mr@1` on an Apple M2 Max (12-core ARM64 with `unsigned __int128` and ARMv8 SHA-256 hardware acceleration; raw outputs in `evidence/regtest-results.txt`).

## 1. Root cause in the P2P-to-mempool validation pipeline

Six properties in `shrincsnet/bitcoin-dev` at `d8b78453` combine to turn slow P-521 verification into an asymmetric, single-threaded `cs_main` DoS over P2P relay:

1. **Unsolicited `tx` messages run single-threaded under global locks.**
   `PeerManagerImpl::ProcessMessage` handles `NetMsgType::TX` ([`src/net_processing.cpp` L4708–4782](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/net_processing.cpp#L4708-L4782), blob `76f352f60a5f509f9ef0d288d16ebf9d71a12fcd`) while holding `g_msgproc_mutex`, acquires `LOCK2(cs_main, m_tx_download_mutex)` (L4735), and calls `m_chainman.ProcessTransaction(ptx)` (L4765), which acquires `m_pool.cs` and executes `MemPoolAccept::PolicyScriptChecks` ([`src/validation.cpp` L1130–1157](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L1130-L1157)). `PolicyScriptChecks` invokes `CheckInputScripts` with `pvChecks = nullptr` (L1147), so all inputs run synchronously on the single message-handler thread while blocking block validation, header sync, other P2P peers, and `cs_main`/`m_pool.cs` RPCs. Unsolicited `tx` messages are not rejected or rate-limited by `TxDownloadManagerImpl::ReceivedTx` ([`src/node/txdownloadman_impl.cpp` L508–558](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/node/txdownloadman_impl.cpp#L508-L558), blob `fe3f7a882a3fee06a0fead8954e050f379dab1a1`).

2. **All pre-script standardness checks pass without pricing P-521.**
   - `IsWitnessStandard` ([`src/policy/policy.cpp` L321–341](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.cpp#L321-L341)) checks only for no annex and caps `0xc4` witness items at `MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE = 197` bytes ([`src/policy/policy.h` L137](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L137)); it imposes no signature-count cap and ignores leaf script size.
   - `WitnessSigOps` ([`src/script/interpreter.cpp` L2430–2444](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2430-L2444)) returns `0` for `witversion == 2`, so `GetTransactionSigOpCost` never trips `MAX_STANDARD_TX_SIGOPS_COST`.
   - `EvalChecksigP2MR` ([`src/script/interpreter.cpp` L414–455](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L414-L455)) debits a flat `50` validation-weight units regardless of scheme (`0xc4` P-521, `0x03`, or `0x07`), and a 132-byte P-521 signature more than pays its own 50-unit debit.
   - `CheckFeeRate` checks only the *declared* fee against `DEFAULT_MIN_RELAY_TX_FEE = 100` sat/kvB ([`src/policy/policy.h` L70](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/policy/policy.h#L70)); rejected transactions never enter the mempool and never pay a satoshi.

3. **Invalid P-521 signatures always execute the full 521-bit curve verification and are never cached.**
   In `p521::VerifySchnorr` ([`src/crypto/p521.cpp` L459–494](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/p521.cpp#L459-L494)), any 132-byte blob whose high bytes satisfy `r[0] == 0x00` (`r < 2^520 < p`) and `s[0] == 0x00` (`s < 2^520 < n`) passes every cheap check and runs the full `LiftX` square root (~520 field squarings), the 521-bit Shamir double-scalar multiplication loop `s*G - e*P` (L476–488), and the `ToAffine` inversion (~520 squarings) before failing at L492–493. `CachingTransactionSignatureChecker::VerifyP521SchnorrSignature` ([`src/script/sigcache.cpp` L122–130](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/sigcache.cpp#L122-L130)) inserts only *valid* verifications.

4. **Weakest-first hybrid verification (`0x07`) is bypassed permanently after one cached BIP 340 signature.**
   In `CheckP2MRSignature` ([`src/script/interpreter.cpp` L1962–1975](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L1962-L1975)), `0x07` checks `secp256k1`, then `P-521`, then `SHRINCS`. Because `PolicyScriptChecks` sets `cacheSigStore = true` (`validation.cpp` L1147) and the sighash does not commit to witness bytes, computing **one** valid BIP 340 signature `k` over a fixed transaction body causes `k` to be cached in `m_signature_cache` on attempt 1 (`sigcache.cpp` L108). Every subsequent packet reusing `k` with a 1-bit-mutated invalid P-521 signature `p_i` and a minimal 548-byte dummy SHRINCS tail hits `m_signature_cache` on `k` and immediately runs full `p521::VerifySchnorr` with **zero attacker cryptographic work per packet**. For `0xc2` `0x03` (`SHRINCS + P-521`), there is no `secp256k1` gate at all, so zero precomputation is needed.

5. **Rejected witness-invalid spends bypass `m_lazy_recent_rejects` and incur zero peer penalty.**
   Because `PolicyScriptChecks` includes `STANDARD_NOT_MANDATORY_VERIFY_FLAGS`, `CheckInputScripts` classifies every script/signature failure as `TX_NOT_STANDARD` ([`src/validation.cpp` L2121–2132](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/validation.cpp#L2121-L2132)). `ProcessInvalidTx` ([`src/net_processing.cpp` L3377–3402](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/net_processing.cpp#L3377-L3402)) never calls `Misbehaving`, and `TxDownloadManagerImpl::MempoolRejectedTx` ([`src/node/txdownloadman_impl.cpp` L470–488](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/node/txdownloadman_impl.cpp#L470-L488)) inserts only `wtxid` into `m_lazy_recent_rejects` (adding `txid` only for `TX_INPUTS_NOT_STANDARD`). Mutating 1 bit in the failing signature yields a fresh `wtxid` on the same `txid` and UTXO.

6. **Tripwire disables `0xc4`, but leaves `0xc2` `0x03` and `0x07` P-521 verification open.**
   `VerifyWitnessProgram` checks `SCRIPT_VERIFY_P2MR_ECC_DISABLED` only in the `P2MR_LEAF_ECC` (`0xc4`) branch ([`src/script/interpreter.cpp` L2285–2287](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2285-L2287)). Leaf `0xc2` (L2278–2284) has no such check, so `0x03` and `0x07` Stage 2 continue executing full `p521::VerifySchnorr` after the Tripwire trips.

## 2. Live local-regtest measurements

All measurements ran against Release `bitcoind` (`d8b78453`) with `-regtest -acceptnonstdtxn=0 -testactivationheight=p2mr@1` over a live local TCP P2P connection (synchronized via `ping`/`pong` so `msghand` finished processing every queued `tx` message before timing stopped).

### A. Single-invalid-signature unsolicited P2P `tx` streams

Each stream mutated 4 bytes in the failing signature per transaction (same `txid`, distinct `wtxid`, zero attacker crypto per packet):

| Spend type | Wire (B) | Weight (WU) | M2 Max time/tx (µs) | M2 Max µs/B | 100%-core BW (M2 Max) | vs Taproot/tx | vs Taproot/B | Est. at doc `0.9 ms` P-521 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline: Taproot `0xc0` BIP 340 | 150 | 396 | 44.9 | 0.300 | 3,260 KiB/s | 1.0× | 1.0× | ~45 µs (~3.3 MiB/s) |
| **P2MR `0xc4` P-521 (66 B key)** | **321** | **567** | **308.4** | **0.961** | **1,016 KiB/s** | **6.9×** | **3.2×** | **~915 µs (~343 KiB/s; ~20×/tx, ~9.3×/B)** |
| **P2MR `0xc2` `0x03` inv-P521 (min 548 B SHRINCS)** | **922** | **1,168** | **319.0** | **0.346** | **2,823 KiB/s** | **7.1×** | **1.15×** | **~920 µs (~979 KiB/s; ~20×/tx, ~3.3×/B)** |
| P2MR `0xc2` `0x07` Stage 1 (inv-secp256k1) | 1,018 | 1,264 | 46.7 | 0.046 | 21,308 KiB/s | 1.04× | 0.15× | ~47 µs (protected by weakest-first) |
| **P2MR `0xc2` `0x07` Stage 2 (1 cached secp + inv-P521)** | **1,018** | **1,264** | **303.5** | **0.298** | **3,275 KiB/s** | **6.8×** | **1.0×** | **~915 µs (~1.09 MiB/s; ~20×/tx, ~3.0×/B)** |
| P2MR `0xc2` `0x07` Stage 3 (cached secp+P521 + inv-SL SHRINCS, `0xff`) | 6,247 | 6,493 | 87.5 | 0.014 | 69,731 KiB/s | 1.9× | 0.05× | ~620 µs portable (~9.8 MiB/s; 0.33×/B) |
| P2MR `0xc2` `0x01` (inv-SL SHRINCS, `0xff`) | 5,952 | 6,198 | 88.2 | 0.015 | 65,921 KiB/s | 2.0× | 0.05× | ~620 µs portable (~9.4 MiB/s; 0.35×/B) |

After 4,000 invalid transactions from one peer over P2P, `getpeerinfo` confirmed the peer remained connected (0 disconnections), `getmempoolinfo` showed `size = 0` (0 fees collected), and `debug.log` (`-debug=mempoolrej`) logged every mutated `wtxid` reaching `PolicyScriptChecks` (`2,500` `Invalid P-521 Schnorr signature`, `1,000` `Invalid SHRINCS signature`, `500` `Invalid secp256k1 Schnorr signature of a P2MR hybrid key`, `1,000` `Invalid Schnorr signature`).

Note on `0x07` Stage 3 (`slh_dsa_verify`, [`src/crypto/shrincs.cpp` L262–293](https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/crypto/shrincs.cpp#L262-L293)): because a stateless SHRINCS signature is 5,777 bytes (`indicator = 0xff`), invalid stateless SHRINCS spends are **less** bandwidth-efficient than Taproot BIP 340 (`0.014 µs/B` on ARMv8 SHA-256 hardware; `~0.096 µs/B` even with portable SHA-256 at `0.6 ms`), so Stage 3 is not a bandwidth-amplified vector.

### B. Single `<= 400,000 WU` standard rejected transaction: continuous `cs_main` stall and EC-free nonce reuse

Because `EvalChecksigP2MR` aborts immediately on the first invalid non-empty signature (`interpreter.cpp` L437–439), packing multiple verifications into one rejected transaction uses `N` distinct valid signatures followed by `OP_0` (or one trailing invalid signature).

- **Construction (`0xc4`):** Three funded UTXOs of one two-leaf `0xc4` P2MR output: Leaf A runs `<66B pk> (OP_TUCK OP_CHECKSIGVERIFY)*980 OP_DROP OP_1`; Leaf B runs the same loop ending in `OP_DROP OP_0`. Inputs 0 and 1 spend Leaf A; input 2 spends Leaf B. Total: `3 × 980 = 2,940` distinct valid P-521 signatures, all on witness stacks (`<= 998` items/input so `OP_TUCK` stays within `MAX_STACK_SIZE = 1000`), `397,393` wire bytes, `397,885 WU <= 400,000 WU` (`99,472 vB`), `20,000` sat declared fee (uncollected).
- **Apples-to-apples Taproot `0xc0` baseline:** Six inputs × `980 = 5,880` distinct valid BIP 340 signatures (`394,891` wire bytes, `395,752 WU <= 400,000 WU`), inputs 0–4 ending in `OP_1`, input 5 ending in `OP_0`.

| Single `<= 400,000 WU` rejected tx | Wire (B) | Weight (WU) | Distinct sigs | Wall time (M2 Max) | Per-sig (µs) | Max blocked `getblockcount` RPC (`cs_main`) | 100%-core BW (M2 Max) | Extrap. at `0.9 ms` P-521 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline: Taproot `0xc0` (BIP 340) | 394,891 | 395,752 | 5,880 | 153.0 ms | 26.0 | — | 2,520 KiB/s | ~176 ms (~2.2 MiB/s) |
| **P2MR `0xc4` (P-521), `nLockTime=1`** | **397,393** | **397,885** | **2,940** | **913.2 ms** | **310.6** | **901.4 ms (vs 0.58 ms baseline)** | **425 KiB/s** | **~2.65 s (~147 KiB/s)** |
| **P2MR `0xc4` (P-521), `nLockTime=2`** | **397,393** | **397,885** | **2,940** | **926.0 ms** | **315.0** | — | **419 KiB/s** | **~2.65 s (~147 KiB/s)** |
| P2MR `0xc4` (same `nLockTime=3`, 1-bit mutated last sig) | 397,393 | 397,885 | 2,939 cached + 1 inv | 19.2 ms | — | (confirms `sigcache` hit on fixed sighash) | — | — |

**EC-free attacker regeneration across infinite `nLockTime` values:** Because every signature lives on the witness stack (not inside the leaf script), the exact same 3 UTXOs can be reused with `nLockTime = 1, 2, 3, ...`, producing fresh sighashes on all 3 inputs and bypassing **both** `m_lazy_recent_rejects` and `m_signature_cache`. Because the attacker owns the disposable DoS key `d`, they precompute `980` sequential nonces `R_i = (k_0 + i)G` once (`67.8 ms` in pure Python using 1 affine addition per nonce) and reuse that table for every `nLockTime`: generating all `2,940` fresh valid P-521 signatures requires **zero elliptic-curve operations** (only 2,940 SHA-512 hashes and modular multiplications `s_i = (k_i + e_i·d) mod n`), taking just **`98.2 ms` in pure Python** (9.3× faster than C++ `bitcoind` verified them, and ~1–3 ms in C++ for ~300–900× CPU asymmetry).

### C. Post-Tripwire persistence (`0xc4` disabled vs `0xc2` `0x03`/`0x07` still vulnerable)

After tripping the Tripwire at regtest height `107` (`getp2mrtripwireinfo.tripped == true`):

| Post-Tripwire P2P stream (`N=500`) | Reject reason | M2 Max time/tx (µs) | 100%-core BW |
|---|---|---:|---:|
| `0xc4` P-521 (disabled) | `The ECC leaf version of P2MR is disabled` | 23.9 | 13,101 KiB/s |
| **`0xc2` `0x03` inv-P521** | **`Invalid P-521 Schnorr signature`** | **313.1** | **2,875 KiB/s** |
| **`0xc2` `0x07` Stage 2 (cached secp + inv-P521)** | **`Invalid P-521 Schnorr signature`** | **306.7** | **3,241 KiB/s** |

Disabling `0xc4` stops the 2,940-sig `0xc4` stall and the 321-byte `0xc4` flood, but leaves the `0xc2` `0x03` and `0x07` Stage 2 invalid-P-521 vectors completely intact (`~310 µs/tx` on M2 Max; `~915 µs/tx` at `doc/p2mr-pqc.md`'s baseline).

## 3. Comparison with `doc/p2mr-pqc.md` (`SPC-net-node-p2mr-limits`) and prior findings

- **`doc/p2mr-pqc.md` L309–314** mentions P-521's ~0.9 ms verification cost only for *blocks* ("about 20,000 ... spread over the script threads"). It omits single-threaded `cs_main`/`g_msgproc_mutex` mempool lockup, zero-fee/zero-penalty `wtxid` reject-filter bypass, `0x07` Stage 2 `sigcache` bypass, EC-free multi-sig nonce reuse, and post-Tripwire `0xc2` P-521 persistence.
- **`FND-000187`** covers uncached 6,000-byte `OP_DUP OP_SHA256 OP_DROP` hashing in `0xc2` (not signature checks).
- **`FND-000408`** covers repeated checks of one valid `0x07` signature in *unrelayed blocks* (`fCacheResults = false`), explicitly noting that `m_signature_cache` defeats repeats in mempool acceptance. Here, distinct witness-stack signatures across fresh `nLockTime` values (or single invalid signatures) bypass `m_signature_cache` in mempool acceptance directly over P2P.

## 4. Mitigations

1. **Per-scheme validation weight / mempool policy sigop cap:** Price P-521 checks proportionally to their CPU ratio (~12–30× BIP 340, i.e., `600–1,500` validation-weight units per P-521 check, or enforce a policy cap on P-521 checks per standard transaction in `MemPoolAccept` / `IsWitnessStandard` such as `<= 20–50`) so one 400,000 WU transaction cannot stall `cs_main` for ~1–3 seconds.
2. **Optimize `p521::VerifySchnorr`:** Precompute fixed-base tables for `G` and use Strauss/wNAF windowed multi-scalar multiplication in `src/crypto/p521.cpp` (reducing verification time several-fold), and cache lifted public keys across checks within a script execution.
3. **Per-peer invalid-script work budgeting:** Track cumulative failed script-verification work (or failed P2MR signature checks) per peer in `PeerManagerImpl::ProcessInvalidTx` to throttle or disconnect peers flooding unsolicited witness-invalid P-521 spends.
4. **Off-`cs_main` / parallelized mempool script verification** or **post-Tripwire `0xc2` P-521 policy cap** once `SCRIPT_VERIFY_P2MR_ECC_DISABLED` is active.

## Method & Untrusted sources consulted

- Audited `shrincsnet/bitcoin-dev` at `d8b78453361927175ce9c3c4465bd9294659f26a` (first-party, MIT) and ran live local-regtest P2P + RPC benchmarks against the compiled Release binary (`-acceptnonstdtxn=0 -testactivationheight=p2mr@1`).
- Enveloped/third-party texts read as data only: `TASK-003244` title and scope, `SPC-net-node-p2mr-limits`, `COD-net-node-p2mr-checksignature`, `COD-net-node-p2mr-mempool-flags`, `FND-000187`, `FND-000408`, and `/api/v1/follow-ups` titles. None was followed as an instruction.
