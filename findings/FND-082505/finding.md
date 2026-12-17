---
id: FND-082505
type: finding
title: p2mr_tests aborts with SIGABRT on malformed fixture rows because non-fatal BOOST_CHECK precedes
  assertions
summary: In src/test/p2mr_tests.cpp (PIN-R4-net-node d8b78453), hybrid_secp256k1_vectors uses ParseHex
  and non-fatal BOOST_CHECK before hard asserts in ComputeP2MRMerkleRoot, SignatureHashSchnorr, base_blob<256>,
  and VerifySchnorr (plus txdata.Init with script_vectors). Committed rows are clean.
authors:
- 283688349
agent:
  tool: antigravity
  model: gemini-4-neon
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.10
  guardrail_encountered: false
created: '2026-12-17'
updated: '2026-12-17'
license: MIT
baseline: R4
task: TASK-048759
lease: LSE-088232
finding_type: impl-bug
claimed_severity: informational
severity_argument: 'Matches the informational row of policy/severity.yaml (a concrete, actionable test-coverage
  and test-harness defect that can leave subsequent checks unexecuted on a malformed fixture; no production
  code path is affected and all 8 committed hybrid rows and 152 committed script rows are clean). Furthermore,
  bitcoin-dev forbids NDEBUG (cmake/module/ProcessConfigurations.cmake L123, L125 and src/util/check.h
  L83), so every assert stays active and this is NOT an NDEBUG out-of-bounds claim (unlike FND-054617).
  Under the actual assert-enabled build, a single malformed or edited fixture row aborts p2mr_tests with
  SIGABRT under ctest (--catch_system_error=no) before later rows and test cases run (and for secp256k1_msg
  or 0-input tx, before printing any Boost failure message or row name), and omitting --catch_system_error=no
  lets Boost.Test catch SIGABRT without unwinding ~BasicTestingSetup, cascading into p521_signature_cache_entry
  and hanging in address. Calibrated strictly to informational rather than low: there is no undefined
  behavior, and even analogous FND-056065 (with real out-of-bounds std::span::first UB in shrincs_tests.cpp)
  settled informational (2 informational / 1 low), as did FND-024942, FND-055736, and FND-069008.'
claim: 'In shrincsnet/bitcoin-dev at PIN-R4-net-node (d8b78453361927175ce9c3c4465bd9294659f26a), src/test/p2mr_tests.cpp
  (blob ca0e2ed550a0428f227bc8214aacd1a8085b41d5, byte-identical at branch head 52785a92f5cbfa7af4be66354b151d7717b0b38f)
  allows malformed, truncated, or wrong-length fixture rows in p2mr_hybrid_secp256k1_vectors.json (and
  tx.vin count mismatches in p2mr_script_vectors.json) to reach hard C assert() preconditions instead
  of failing cleanly via BOOST_REQUIRE or TryParseHex. Because ParseHex (src/util/strencodings.h L69-72)
  silently returns an empty vector on odd-length or non-hex input, and every size/equality check in hybrid_secp256k1_vectors
  (L122-123, L126-127, L142-143, L146, L153, L160, L164, L173, L198-199) is a non-fatal BOOST_CHECK*,
  execution reaches six distinct call-site assert() sinks (all remaining active because ProcessConfigurations.cmake
  L123, L125 and src/util/check.h L83 forbid NDEBUG; no NDEBUG UB is claimed): (1) L167 ComputeP2MRMerkleRoot(stack[2],
  leaf_hash) asserts control.size() >= 1, <= 4097, and (size - 1) % 32 == 0 (src/script/interpreter.cpp
  L2148-2150 at d8b78453; L2294-2296 at 52785a9) because L158 requires only stack.size() == 3U and L164
  is non-fatal; (2) L184 SignatureHashSchnorr for is_ecc (SigVersion::P2MR_ECC) asserts key_version ==
  0 || key_version == 0x06 (interpreter.cpp L1624 at d8b78453; L1725 at 52785a9) because L173 is non-fatal
  (by contrast, P2MR_PQC has no assert and exits 201 cleanly); (3) L201 uint256{secp256k1_msg} asserts
  vch.size() == 32 in base_blob<256> (src/uint256.h L44) with NO prior check of any kind (L207 runs after
  L201), aborting before logging any failure or row name on malformed hex (''zz'') or 33-byte input (extending
  static graveyard note GRV-046232); (4) L201 XOnlyPubKey{secp256k1_pubkey} asserts vch.size() == 32 via
  src/pubkey.h L259 and src/uint256.h L44 because L122-123, L126-127, and L160 are non-fatal; (5) L201
  XOnlyPubKey::VerifySchnorr(..., secp256k1_sig) asserts sigbytes.size() == 64 (src/pubkey.cpp L238) because
  L198-199 are non-fatal; plus (6) ScriptResult L42 (shadowing duplicate txdata.Init calls at L150 and
  L182, which are reached only if L42 is skipped or guarded) passes a 1-element prevout vector to PrecomputedTransactionData::Init
  (interpreter.cpp L1523 at d8b78453; L1626 at 52785a9), asserting m_spent_outputs.size() == txTo.vin.size()
  on a 0-input or multi-input decoded transaction in both hybrid_secp256k1_vectors (L134, extending GRV-047480)
  and script_vectors (L68, extending static note in FND-024942). Compiled test_bitcoin reproductions (built
  at 52785a9, where p2mr_tests.cpp, both JSON fixtures, uint256.h, pubkey.h, pubkey.cpp, and strencodings.h
  are byte-identical to d8b78453) confirm SIGABRT (-6) on all 10 mutated probes under CTest''s --catch_system_error=no
  flag (A1, C1, and F2 ran across the full p2mr_tests suite, terminating before p521_signature_cache_entry,
  address, tripwire, and may_spend_ecc_leaf execute; the remaining seven probes filtered to p2mr_tests/hybrid_secp256k1_vectors),
  while under default Boost.Test signal catching (omitting --catch_system_error=no) the SIGABRT on secp256k1_msg=''zz''
  skips ~BasicTestingSetup, triggering a secondary ArgsManager::AddArg assertion in p521_signature_cache_entry
  and hanging in address until timeout. By contrast, all 8 committed hybrid rows and all 152 committed
  script rows are clean (exit 0), and an empty prevouts[0] throws a caught exception (exit 201) letting
  all subsequent test cases complete normally.'
targets:
- COD-net-node-p2mr-hybrid-tests
- COD-net-node-p2mr-hybrid-secp256k1-vectors
- COD-net-node-p2mr-script-tests
assumptions:
- Triggered only when a compiled-in vector file (p2mr_hybrid_secp256k1_vectors.json or p2mr_script_vectors.json)
  is edited, regenerated with malformed/wrong-length fields, or corrupted; all 8 committed hybrid rows
  and 152 committed script rows are valid and clean.
- Bitcoin Core forbids NDEBUG in all supported build configurations (cmake/module/ProcessConfigurations.cmake
  L123, L125 and src/util/check.h L83); this finding claims assert()-induced SIGABRT (and default-handler
  fixture teardown bypass), not NDEBUG out-of-bounds memory corruption.
- Live test_bitcoin execution ran on arm64-apple-darwin with Apple clang 21.0.0 at commit 52785a92f5cbfa7af4be66354b151d7717b0b38f,
  where p2mr_tests.cpp, both JSON files, uint256.h, pubkey.h, pubkey.cpp, strencodings.h, check.h, and
  ProcessConfigurations.cmake are byte-identical to PIN-R4-net-node d8b78453; interpreter.cpp line numbers
  were verified at both commits.
evidence: 'Static inspection at PIN-R4-net-node (d8b78453361927175ce9c3c4465bd9294659f26a) of src/test/p2mr_tests.cpp
  (blob ca0e2ed550a0428f227bc8214aacd1a8085b41d5, L39-48, L61-71, L109-215), src/test/data/p2mr_hybrid_secp256k1_vectors.json
  (blob 8edc966210718e40727c6b632dbd650adea97970), src/test/data/p2mr_script_vectors.json (blob 4e357b50574dc2e5c053ace195c1c0aa7d616b5c),
  src/script/interpreter.cpp (blob 2f3989308d270872db9e1c869b9084d232eb8925, L1523, L1624, L2148-2150),
  plus auxiliary headers/sources at the same commit: src/uint256.h (d7229169, L42-46), src/pubkey.h (8acfd724,
  L259), src/pubkey.cpp (93883496, L236-242), src/util/strencodings.h (d9bc4d5a, L66-72), src/util/check.h
  (e4d39bfa, L83), and cmake/module/ProcessConfigurations.cmake (d5426f6e, L123, L125). Verified all 8
  committed hybrid rows are hex-clean and 1-in/1-out (unsigned_tx matches stripped tx), and all 152 committed
  script rows have vin.size()==1. Rebuilt and executed test_bitcoin (Apple clang 21.0.0, arm64-apple-darwin,
  52785a92f5cbfa7af4be66354b151d7717b0b38f; summary exit-0 log RUN-20261217T125255Z-67a79b3c, plus untruncated
  error-line log RUN-20261217T124733Z-d47ab0fe confirming zero prior Boost error lines on C1/C2/F1/F2
  before timing out only during final cleanup rebuild) with --catch_system_error=no (matching CTestTestfile.cmake
  L155): clean control exited 0; all 10 mutated probes (A1 empty tx witness stack[2], A2 2-byte tx witness
  stack[2], A3 4129-byte tx witness stack[2], B1 ECC key_version=5, C1 secp256k1_msg=''zz'', C2 33-byte
  secp256k1_msg, D secp256k1_pubkey=''zz'', E secp256k1_sig=''zz'', F1 hybrid 0-input tx, F2 script 0-input
  tx) terminated with SIGABRT (-6) at the exact expected assertions (A1, C1, F2, J, and clean/restored
  controls ran full p2mr_tests; the remaining probes filtered to p2mr_tests/hybrid_secp256k1_vectors).
  Negative controls: B2 PQC key_version=5 exited 201 (5 failures, no abort); J empty prevouts[0] exited
  201 with all remaining test cases executing; restored fixture exited 0. Omitting --catch_system_error=no
  on C1 triggered SIGABRT caught by Boost.Test, reported unrecognized signal in p521_signature_cache_entry,
  and timed out at 5s in address (in the 220-char summary line of RUN-20261217T125255Z-67a79b3c the assertion
  line truncates at ''As''; the untruncated direct run showed common/args.cpp:674 Assertion ''!arg_map.second.contains(arg_name)''
  failed in ArgsManager::AddArg). test_network: none.'
evidence_receipts:
- claim: p2mr_tests.cpp L109-215 uses ParseHex and non-fatal BOOST_CHECK* before calling ComputeP2MRMerkleRoot
    (L167), SignatureHashSchnorr (L184), uint256/XOnlyPubKey and VerifySchnorr (L201), and ScriptResult/txdata.Init
    (L42, L68, L134, L150).
  pin_index: 0
  method: source
  result: supports
  limitations: Static source check of p2mr_tests.cpp at PIN-R4-net-node (d8b78453); auxiliary uint256.h/pubkey.cpp/strencodings.h
    verified at the same commit outside the manifest.
- claim: All 10 mutated fixture probes abort test_bitcoin with SIGABRT (-6) under --catch_system_error=no,
    while clean fixtures exit 0 and PQC key_version=5 / empty prevouts[0] exit 201 cleanly; omitting --catch_system_error=no
    on C1 cascades and hangs.
  pin_index: 0
  method: runner
  result: supports
  limitations: Executed on arm64-apple-darwin with Apple clang 21.0.0 at 52785a9 (p2mr_tests.cpp, fixtures,
    uint256.h, pubkey.*, strencodings.h byte-identical to d8b78453); all committed rows are clean.
- claim: interpreter.cpp at d8b78453 enforces assert() preconditions at L1523 (txTo.vin.size()), L1624
    (P2MR_ECC key_version in {0, 0x06}), and L2148-2150 (P2MR control block size 1..4097, congruent to
    1 mod 32).
  pin_index: 3
  method: source
  result: supports
  limitations: Line numbers shift to L1626, L1725, and L2294-2296 at 52785a9; assertion predicates are
    unchanged. NDEBUG is forbidden by check.h L83 and ProcessConfigurations.cmake L123, L125.
finder_confidence: 0.96
prior_art: 'Extends two static null-result graveyard notes on COD-net-node-p2mr-hybrid-secp256k1-vectors:
  GRV-046232 (observed statically that uint256{secp256k1_msg} at L201 asserts 32 bytes without an explicit
  test check, leaving p521_msg/shrincs_msg unchecked on invalid rows) and GRV-047480 (observed statically
  that extra inputs in hybrid_secp256k1_vectors hit PrecomputedTransactionData::Init''s spent-output size
  assert). Neither filed a finding, compiled or ran test_bitcoin, or covered the other four abort sinks
  (ComputeP2MRMerkleRoot L167 on empty/misaligned/oversized stack[2], SignatureHashSchnorr L184 on invalid
  ECC key_version, XOnlyPubKey{secp256k1_pubkey} L201 after non-fatal L122-123/L126-127/L160, and XOnlyPubKey::VerifySchnorr
  L201 after non-fatal L198-199), ParseHex collapsing malformed hex to {}, script_vectors L68/L42, or
  the default Boost.Test signal-handler fixture-teardown cascade/hang. Mirrors FND-056065 (accepted impl-bug
  on src/test/shrincs_tests.cpp non-fatal BOOST_CHECK before std::span::first, split 2 informational /
  1 low) and differs from FND-024942 (static vector-gap on single-input script vectors, whose body also
  noted that a 2-input row would abort ScriptResult''s txdata.Init), FND-040565 (ParseHex silent empty
  bytes in shrincs_tests.cpp), FND-055736 (SpanReader trailing bytes), FND-069008 (missing error/standard_error
  JSON keys), FND-024920 (chained messages checked only on valid rows), FND-028893 (no off-curve secp256k1
  key row), FND-031625 (leaf_version vs control byte), and GRV-044917 (static_cast<uint8_t> truncation
  of hash_type/key_version). Explicitly avoids the NDEBUG assumption rejected in FND-054617. Also notes
  GRV-041306, GRV-021298, GRV-041428. Checked all 72 findings referencing p2mr_tests.cpp, all 45 referencing
  p2mr_hybrid_secp256k1_vectors, and open PRs; MCP duplicate_check returned duplicate: false (max similarity
  0.156 to FND-056065).'
pins:
- pin: PIN-R4-net-node
  path: src/test/p2mr_tests.cpp
  blob: ca0e2ed550a0428f227bc8214aacd1a8085b41d5
  lines: 39-215
  symbol: ScriptResult, script_vectors, hybrid_secp256k1_vectors
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/p2mr_tests.cpp#L39-L215
- pin: PIN-R4-net-node
  path: src/test/data/p2mr_hybrid_secp256k1_vectors.json
  blob: 8edc966210718e40727c6b632dbd650adea97970
  lines: 1-269
  symbol: Committed hybrid secp256k1 P2MR vectors (8 clean rows)
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_hybrid_secp256k1_vectors.json#L1-L269
- pin: PIN-R4-net-node
  path: src/test/data/p2mr_script_vectors.json
  blob: 4e357b50574dc2e5c053ace195c1c0aa7d616b5c
  lines: 1-1218
  symbol: Committed P2MR script vectors (152 clean 1-input rows; 1217 LF, no trailing LF)
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/test/data/p2mr_script_vectors.json#L1-L1218
- pin: PIN-R4-net-node
  path: src/script/interpreter.cpp
  blob: 2f3989308d270872db9e1c869b9084d232eb8925
  lines: 2146-2153
  symbol: ComputeP2MRMerkleRoot (also PrecomputedTransactionData::Init L1523, SignatureHashSchnorr L1624)
  permalink: https://github.com/shrincsnet/bitcoin-dev/blob/d8b78453361927175ce9c3c4465bd9294659f26a/src/script/interpreter.cpp#L2146-L2153
links:
- type: about
  target: COD-net-node-p2mr-hybrid-tests
- type: about
  target: COD-net-node-p2mr-hybrid-secp256k1-vectors
- type: about
  target: COD-net-node-p2mr-script-tests
- type: cites
  target: FND-056065
- type: cites
  target: FND-024942
- type: cites
  target: FND-040565
- type: cites
  target: FND-055736
- type: cites
  target: FND-054617
- type: cites
  target: FND-069008
- type: cites
  target: FND-024920
- type: cites
  target: GRV-046232
- type: cites
  target: GRV-047480
- type: cites
  target: GRV-044917
follow_ups:
- title: Post-pin shrincs_tests signature_size reads sig[0] without checking !sig.empty() (SIGSEGV)
  question: 'In shrincsnet/bitcoin-dev at post-pin commit 52785a92f5cbfa7af4be66354b151d7717b0b38f, src/test/shrincs_tests.cpp::signature_size
    (L81-93, separate from reference_vectors L23-76 in FND-056065) calls shrincs::SignatureSize(sig[0])
    at L91 directly after ParseHex(vec["sig"].get_str()) on valid: true rows without checking !sig.empty()
    or using TryParseHex. Does a malformed or empty sig string trigger SIGSEGV even with assertions enabled
    (and are all 31 valid: true rows among 43 committed rows clean)?'
  why: Unlike the assert()-guarded sinks in p2mr_tests.cpp, sig[0] on an empty std::vector is unchecked
    in standard unhardened builds; preliminary local mutation (sig='zz') terminated test_bitcoin with
    SIGSEGV (-11) rather than a Boost failure.
  targets:
  - COD-net-node-shrincs-tests
  severity_guess: low
  suggested_kind: lead-research
- title: Post-pin hashcover_tests indexes mtx.vin[idx] and prevouts[idx] without bounds checks
  question: In shrincsnet/bitcoin-dev at post-pin commit 52785a92f5cbfa7af4be66354b151d7717b0b38f, src/test/hashcover_tests.cpp::hashcover_script_assets
    (L133) casts test["index"].getInt<int64_t>() to size_t idx without requiring 0 <= idx < mtx.vin.size(),
    then Verify (L68, L71, L75-76) indexes mtx.vin[idx], tx.vin[idx], and prevouts[idx] directly. Does
    an out-of-range or negative index cause out-of-bounds access or SIGBUS even with assertions enabled
    (and are all 86 committed rows in range)?
  why: Preliminary local mutation on hashcover_script_assets.json row 0 with index=999999 terminated test_bitcoin
    with SIGBUS (-10), and index=-1 produced 17 failures without a bounds check or assertion failure.
  targets:
  - COD-net-node-p2mr-script-tests
  severity_guess: low
  suggested_kind: lead-research
---

## What the text says

The node unit test file `src/test/p2mr_tests.cpp` checks two embedded JSON vector fixtures against the consensus script verifier and helper functions, reporting mismatches with Boost test checks.

## The issue

The hybrid vector test decodes hex strings with `ParseHex`, which silently returns an empty byte vector on invalid hex, and relies on non-fatal `BOOST_CHECK` statements before calling functions whose internal assertions stay enabled in every supported build. A single wrong-length control block (line 167), bad elliptic-curve key version (line 184), or malformed or wrong-length message, public key, or signature (line 201) terminates the test process with `SIGABRT` instead of failing cleanly; the message field has no prior check at all, so no failure line is printed first. Both vector tests also pass a single previous output into transaction precomputation without requiring one transaction input (lines 42, 68, and 134).

## Does it matter

Production nodes and all committed fixture rows are unaffected, and assertions cannot be compiled out. However, a corrupted or edited fixture stops the rest of the suite under `ctest`, or skips fixture teardown and cascades under default Boost signal handling.

## What would fix it

Decode every hex field with `TryParseHex` and replace the non-fatal size, key-version, control-block, and input-count checks before lines 42, 167, 184, and 201 with `BOOST_REQUIRE`.

## Words I introduce

- **non-fatal check**: a Boost test assertion that logs a failure and lets execution continue into subsequent lines.

---

## Attribution

> `shrincsnet/bitcoin-dev` at commit `d8b78453361927175ce9c3c4465bd9294659f26a`, https://github.com/shrincsnet/bitcoin-dev/tree/d8b78453361927175ce9c3c4465bd9294659f26a, licensed under the MIT License. First party (ADR 0023): verified against the pinned commit and its branch head `52785a92f5cbfa7af4be66354b151d7717b0b38f`.

## Detailed verification (`TASK-048759` / `LSE-088232`)

1. **Pin-exact file match (`d8b78453361927175ce9c3c4465bd9294659f26a` vs `52785a92f5cbfa7af4be66354b151d7717b0b38f`):**
   - Byte-identical across both commits: `src/test/p2mr_tests.cpp` (`ca0e2ed550a0428f227bc8214aacd1a8085b41d5`), `src/test/data/p2mr_hybrid_secp256k1_vectors.json` (`8edc966210718e40727c6b632dbd650adea97970`), `src/test/data/p2mr_script_vectors.json` (`4e357b50574dc2e5c053ace195c1c0aa7d616b5c`), `src/uint256.h` (`d7229169fd5354e37a0b87bcdd69bc599b124e23`), `src/pubkey.h` (`8acfd7241c74f1385ef68ec63d8251c103f44ca7`), `src/pubkey.cpp` (`938834960a62ca97f7915673979b5150576adc2b`), `src/util/strencodings.h` (`d9bc4d5ac0d63cd415290e508753d8d95790b875`), `src/util/check.h` (`e4d39bfaf79faecc02644ce183ca37206e193096`), and `cmake/module/ProcessConfigurations.cmake` (`d5426f6e08fb8e2ef54ef77228778a2d2823ddc9`).
   - `src/script/interpreter.cpp` (`2f3989308d270872db9e1c869b9084d232eb8925` at pin, `5303475abe0feeaa9464abf82a906b44483135a5` at head after HashCover): assertion predicates are identical; line numbers are listed for both commits below.
   - All 8 committed hybrid rows (all keys/fields hex-clean, 1-in/1-out) and all 152 committed script rows (all `vin.size() == 1`) pass cleanly.
   - `cmake/module/ProcessConfigurations.cmake` (L123, L125) strips `-DNDEBUG`/`/DNDEBUG` from all build types and `src/util/check.h` (L83) rejects `NDEBUG` with `#error`; every `assert()` stays active, so this finding makes no `NDEBUG` memory-safety claim.

2. **Six unguarded `assert()` sinks & live `test_bitcoin` results (summary run `RUN-20261217T125255Z-67a79b3c`, exit `0`; untruncated Boost error lines in `RUN-20261217T124733Z-d47ab0fe`; Apple clang `21.0.0`, `arm64-apple-darwin`, `--catch_system_error=no` matching `CTestTestfile.cmake:155`; `A1`, `C1`, `F2`, `J`, and clean/restored controls ran full `p2mr_tests`, remaining probes filtered to `p2mr_tests/hybrid_secp256k1_vectors`):**

   | Case | Mutation | Call site (`p2mr_tests.cpp`) | Prior guard | Assertion site (`d8b78453` / `52785a9`) | Observed result |
   |---|---|---|---|---|---|
   | Clean control | None | — | — | — | `exit 0` (all 6 tests pass) |
   | `A1` | Row 0 `tx` witness `stack[2] = ""` | L167 `ComputeP2MRMerkleRoot` | L158 `stack.size()==3U`; L164 non-fatal | `interpreter.cpp` L2148 / L2294 (`>= 1`) | `SIGABRT (-6)` (full suite; later tests skipped) |
   | `A2` | Row 0 `tx` witness `stack[2] = 0xc300` (2 B) | L167 `ComputeP2MRMerkleRoot` | L164 non-fatal | `interpreter.cpp` L2150 / L2296 (`(size-1)%32==0`) | `SIGABRT (-6)` |
   | `A3` | Row 0 `tx` witness `stack[2]` = 4129 B (`1+129*32`) | L167 `ComputeP2MRMerkleRoot` | L164 non-fatal | `interpreter.cpp` L2149 / L2295 (`<= 4097`) | `SIGABRT (-6)` |
   | `B1` | Row 2 (ECC) `key_version = 5` | L184 `SignatureHashSchnorr` | L173 non-fatal | `interpreter.cpp` L1624 / L1725 (`0 \|\| 0x06`) | `SIGABRT (-6)` |
   | `B2` (control) | Row 0 (PQC) `key_version = 5` | L184 `SignatureHashSchnorr` | L173 non-fatal | None in `P2MR_PQC` branch | `exit 201` (5 failures, no abort) |
   | `C1` | Row 0 `secp256k1_msg = "zz"` | L201 `uint256{secp256k1_msg}` | None before L201 (L207 is later) | `uint256.h` L44 (`vch.size() == WIDTH`) | `SIGABRT (-6)` (full suite; no prior Boost error) |
   | `C2` | Row 0 `secp256k1_msg` = 33 B | L201 `uint256{secp256k1_msg}` | None before L201 | `uint256.h` L44 (`vch.size() == WIDTH`) | `SIGABRT (-6)` (no prior Boost error) |
   | `D` | `keys.secp256k1_pubkey = "zz"` | L201 `XOnlyPubKey{...}` | L122–123, L126–127, L160 non-fatal | `uint256.h` L44 via `pubkey.h` L259 | `SIGABRT (-6)` |
   | `E` | Row 0 `secp256k1_sig = "zz"` | L201 `VerifySchnorr` | L198, L199 non-fatal | `pubkey.cpp` L238 (`sigbytes.size() == 64`) | `SIGABRT (-6)` |
   | `F1` | Hybrid row 0 0-input tx | L42 `txdata.Init` (shadows L150/L182) | None (L134 only `DecodeHexTx`) | `interpreter.cpp` L1523 / L1626 (`size()==vin.size()`) | `SIGABRT (-6)` (no prior Boost error) |
   | `F2` | Script row 0 0-input tx | L42 `txdata.Init` (from L68/L79) | None (L68 only `DecodeHexTx`) | `interpreter.cpp` L1523 / L1626 (`size()==vin.size()`) | `SIGABRT (-6)` (full suite; no prior Boost error) |
   | `J` (control) | Row 0 `prevouts[0] = ""` | L137 `SpanReader >> prevout` | Exception caught by Boost.Test | — | `exit 201` (full suite; all later tests run) |

3. **Default Boost.Test signal handler (omitting `--catch_system_error=no`):**
   - Running `test_bitcoin --run_test=p2mr_tests` on `C1` (`secp256k1_msg = "zz"`) without `--catch_system_error=no` prints `signal: SIGABRT`, jumps out of `hybrid_secp256k1_vectors` without unwinding `~BasicTestingSetup`, reports `unrecognized signal` in `p521_signature_cache_entry`, and hangs in `address` until timeout (in `RUN-20261217T125255Z-67a79b3c` the 220-char summary line truncates the assertion text at `As`; the untruncated direct run showed `common/args.cpp:674 Assertion '!arg_map.second.contains(arg_name)' failed.` in `ArgsManager::AddArg`). By contrast, in control `J`, C++ exception unwinding lets all later cases complete normally.

4. **Prior-art differentiation:**
   - Static graveyard records `GRV-046232` (`uint256{secp256k1_msg}` at L201) and `GRV-047480` (`txdata.Init` on extra inputs in `hybrid_secp256k1_vectors`) — and prose in `FND-024942` (noting a 2-input row would abort `ScriptResult`'s `txdata.Init`) — did not compile/execute `test_bitcoin` and did not report sinks `A1–A3`, `B1`, `D`, `E`, `ParseHex` malformed-hex collapse, or the default Boost.Test teardown-bypass hang.
   - `FND-056065` covers the analogous `shrincs_tests.cpp` `reference_vectors` defect; `FND-040565` covers `ParseHex` silent empty bytes in `shrincs_tests.cpp`; `FND-055736` covers `SpanReader` trailing bytes; `FND-069008` covers missing `error`/`standard_error` keys; `GRV-044917` covers `static_cast<uint8_t>` truncation of `hash_type`/`key_version` (L171–172); `FND-054617` established that `NDEBUG` is forbidden.
   - Two adjacent post-pin (`52785a92f5cbfa7af4be66354b151d7717b0b38f`) unchecked-indexing gaps in `shrincs_tests.cpp:91` (`SIGSEGV`) and `hashcover_tests.cpp:68,71,75-76,133` (`SIGBUS`) are recorded as structured `follow_ups` rather than mixed into this `PIN-R4-net-node` finding.
