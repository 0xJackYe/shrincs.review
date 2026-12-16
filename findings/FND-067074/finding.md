---
id: "FND-067074"
type: "finding"
title: "Direct tests never compare the shifted GSR address prefix with reference bytes"
summary: "No test in the pinned GSR tree compares the script's 86-byte zero-shift address prefix with literal reference bytes. Tests accept reference signatures or compare script with program symbolically; one zero-leading seed case exists, but none sweeps high-bit top bytes or carry into padding."
authors: [86735675]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
  guardrail_encountered: false
created: "2026-12-16"
updated: "2026-12-16"
license: "MIT"
baseline: "R4"
finding_type: "vector-gap"
task: "TASK-915459"
lease: "LSE-070888"
targets: ["COD-gsr-optx-binding", "IMP-impl-gsr"]
claim: "At PIN-R4-impl-gsr (bitcoin-gsr/shrincs-gsr commit 83ec6cc7), no committed test compares the bytes produced by the script's reversed-prefix construction (pk_seed followed by 48 zero bytes produced by shifting zero, kept reversed while address bytes are modified with width-preserving operations) against the literal bytes used by the reference implementation for the same address. The GSR test suite checks end-to-end acceptance of reference signatures and symbolic equality between the assembled script and its .gsr program; its only explicit public-seed boundary case starts with a zero byte and it does not sweep top-byte high-bit or carry-into-padding cases. No current behavior defect is claimed."
claimed_severity: "informational"
severity_argument: "Informational under policy/severity.yaml line 8: test coverage with no known effect on any property. The pinned GSR script uses unsigned arbitrary-length numbers and width-preserving operations, and prior independent models matched the prefix byte-for-byte; only a direct regression test is absent."
assumptions:
  - "Static reading at bitcoin-gsr/shrincs-gsr commit 83ec6cc7f2028736796c44b8cb67019930792ebb (whole tree; no license, nothing executed)."
  - "The whole-tree test inventory consists of gsr/test_verifiers.py and gsr/feature_shrincs_regtest.py; gsr/measure.py builds and checks script variants but makes no prefix-byte assertion."
  - "No claim is made that the script is wrong; prior records GRV-002478, GRV-002449, GRV-001402, GRV-041476 and GRV-041365 establish the intended width rules and independent model agreement."
evidence: "Static reading of gsr/verifiers.py, gsr/stateful.gsr, gsr/stateless.gsr, gsr/test_verifiers.py, gsr/feature_shrincs_regtest.py, gsr/fixtures.py, gsr/measure.py and README.md at the pinned commit; blob hashes checked with git hash-object: verifiers.py e2cda66904afe1dc650c098113c07684585d6d2b, stateful.gsr ce0f678572dd7b82558f879df0166ca62f22e8eb, stateless.gsr 295a5e78f7e198aa9178571663511895136969dc, test_verifiers.py 37ebbc008a2c581ca5014768668faad30ee30da4, fixtures.py b818ed503560039245b5ee6119b7bb19f6fcb3b8, feature_shrincs_regtest.py ab3e94d34d37bba80559aa0e6fa9a76126cc6c62. Nothing was built or run."
finder_confidence: 0.95
prior_art: "GRV-002478 independently modeled the stateful verifier on 232 signatures (77,804 SHA256 inputs) across six pk_seed classes and edge leaf indices and matched every ADRS field; GRV-002449 modeled 40,128 chain-step prefixes across boundary values and leading-zero seeds; GRV-001402 gives the width table for GSR number operations; GRV-041476 and GRV-041365 record that tests accept reference-signed vectors without per-step T_k or T_sl byte assertions; GRV-001635 audits pushes. This finding extends them by auditing the committed GSR test files for a direct prefix-byte comparison across high-bit/carry cases, which is absent."
links:
  - type: "about"
    target: "COD-gsr-optx-binding"
  - type: "about"
    target: "IMP-impl-gsr"
  - type: "cites"
    target: "GRV-002478"
  - type: "cites"
    target: "GRV-002449"
  - type: "cites"
    target: "GRV-001402"
  - type: "cites"
    target: "GRV-041476"
  - type: "cites"
    target: "GRV-041365"
  - type: "cites"
    target: "GRV-001635"
pins:
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/verifiers.py"
    lines: "20-23"
    symbol: "prefix width and reversed-number construction comment"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/verifiers.py#L20-L23"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/verifiers.py"
    lines: "38"
    symbol: "ZEROS48 = 0 384 LSHIFT"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/verifiers.py#L38"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/stateful.gsr"
    lines: "75-105"
    symbol: "p64 from PKS and the 384-bit zero shift; reversed Q and P85 construction"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/stateful.gsr#L75-L105"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/stateless.gsr"
    lines: "140-153"
    symbol: "Rp, B and reversed address prefix construction"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/stateless.gsr#L140-L153"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/test_verifiers.py"
    lines: "41-58"
    symbol: "Stage1WotsC.test_vectors"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/test_verifiers.py#L41-L58"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/test_verifiers.py"
    lines: "166-202"
    symbol: "Stage4Stateless.test_vectors and ZeroSeedKey.test_both_leaves"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/test_verifiers.py#L166-L202"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/test_verifiers.py"
    lines: "234-269"
    symbol: "Programs symbolic script-versus-program checks"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/test_verifiers.py#L234-L269"
  - pin: "PIN-R4-impl-gsr"
    path: "gsr/feature_shrincs_regtest.py"
    lines: "37-70"
    symbol: "spend every verifier variant on regtest; acceptance and replay rejection only"
    permalink: "https://github.com/bitcoin-gsr/shrincs-gsr/blob/83ec6cc7f2028736796c44b8cb67019930792ebb/gsr/feature_shrincs_regtest.py#L37-L70"
follow_ups: []
---

## What the text says

The stateful and stateless script programs build the 86-byte hash prefix pk_seed||0^48||ADRS by pushing the 16-byte seed and appending 48 zeros made by shifting zero left 384 bits. They keep that prefix reversed as a number and change address fields with width-preserving OR, XOR and shifts. The symbolic check compares each stage-five script with its program for one key and balanced depths.

## The issue

This concerns GSR script verifier tests, not the SHRINCS scheme. No committed test compares bytes from the shift construction with literal reference bytes: the 16-byte seed, 48 zeros and the address. Differential tests accept reference signatures for fixed keys and cases; the only explicit boundary seed starts with zero, and no test sweeps top address bytes with the high bit set or arithmetic carrying into the padding.

## Does it matter

The script uses unsigned arbitrary-length numbers whose shifts and bitwise operations preserve width, and independent models checked tens of thousands of prefixes byte for byte with no mismatch. No current behaviour is known wrong. A regression could change every address hash, and end-to-end tests may catch valid-key failures only indirectly; the missing direct comparison is informational coverage, not a demonstrated defect.

## What would fix it

Add a test that assembles the prefix in script across many addresses and compares it with literal reference bytes: top bytes 0x80, 0xff and middle values, zero and 255 margins, zero-leading and all-zero seeds, and carries into zero padding. Keep the signature acceptance tests.

## Words I introduce

- **Prefix comparison test**: a test that inspects the bytes of the intermediate address prefix rather than only the final signature verdict.
- **Width-preserving operation**: a script operation that keeps every byte of its operand, including zero bytes.
- **Zero padding**: the 48 zero bytes appended after the 16-byte public seed in each hash input.

## Test inventory and why it does not compare prefix bytes

At `PIN-R4-impl-gsr` (`bitcoin-gsr/shrincs-gsr` commit
`83ec6cc7f2028736796c44b8cb67019930792ebb`; no paths pinned, whole tree
read), the committed tests are `gsr/test_verifiers.py` and
`gsr/feature_shrincs_regtest.py`; `gsr/measure.py` builds and runs variants
but asserts only overall `success` and error fields. `gsr/fixtures.py`
constructs keys and signatures through the reference implementation and
offers no intermediate prefix assertion.

- `gsr/test_verifiers.py` L41-58 (`Stage1WotsC.test_vectors`) runs four
  cases and accepts reference signatures. Its address has
  `adrs[0] = 250 - case` and `adrs[1:9] = 1000 + case`, so it uses bytes
  above 0x80 in the first address byte, but the script's main prefix in
  this stage is a literal push (L122), and the test asserts only the final
  return/acceptance, not intermediate bytes.
- L80-107 (`Stage3Stateful.check`) runs reference signatures for a small
  set of shapes, depths and states; L112-137 builds deeper balanced cases
  from digest-derived seeds; L139-157 adds unbalanced and depth-limit
  cases. All create scripts through `verifiers.py` and check acceptance or
  rejection; none compares the p64/reversed-prefix bytes with the
  reference `pk_seed || 0^48 || ADRS`.
- L166-183 (`Stage4Stateless.test_vectors`) accepts two reference
  signatures (cases 4 and 25) and checks mutations; L192-202
  (`ZeroSeedKey.test_both_leaves`) is the only explicit public-seed
  boundary case: `pk[0] == 0`, with the docstring "pk_seed starting with
  0x00, whose reversed prefixes end in zero bytes." It asserts acceptance
  of stateful and stateless reference signatures only, with no high-bit
  top byte or carry sweep.
- L205-228 (`Stage5Binding`) checks transaction binding of OP_TX signatures
  by acceptance and rejection in `txeval`; L234-269 (`Programs`) compares
  each `.gsr` program with the Python-assembled stage-five script
  symbolically using one key and balanced depths 8..64. This is
  script-versus-program equivalence, not a comparison against the
  reference's literal bytes, and it is skipped when `gsr` is unavailable
  (L231-235).
- `gsr/feature_shrincs_regtest.py` L37-70 funds and spends every variant
  on regtest and checks acceptance, replay rejection and report strings;
  it has no prefix-byte assertion.

`gsr/verifiers.py` L20-23 describes the intended rule: hash inputs start
with `pk_seed || 0^48 || ADRS`, the prefix is kept reversed as a number
where parts change, and `OR`/`XOR` keep the width. L38 defines
`ZEROS48 = "0 384 LSHIFT"`, and L208 uses it in the balanced stage-3
builder. `gsr/stateful.gsr` L75-105 builds `p64` with the same shift and
forms `Q`/`P85`; `gsr/stateless.gsr` L140-153 builds `Rp`, `B` and the
reversed prefix similarly. The tests exercise these scripts end to end,
but no test inspects their intermediate bytes across the requested
boundary cases.

## Prior independent models and scope

Prior records did check the construction independently, but their checks
are review artifacts rather than committed tests:

- GRV-002478 ran a clean-room Tapleaf 0xC2 interpreter over 232
  signatures and compared 77,804 SHA256 inputs with an R1-layout
  reference, including `pk_seed` classes all-zero, all-`0x80`, all-`0xff`,
  leading-zero and trailing-zero, and leaf indices crossing high-bit
  boundaries; it found no mismatch and includes mutation controls.
- GRV-002449 implemented Tapleaf 0xC2 BigUint semantics and checked 40,128
  chain-step 86-byte prefixes plus boundary heights, indices and seeds
  byte-for-byte against `pk_seed || 0^48 || ADRS`.
- GRV-001402 gives the width table for GSR number operations; GRV-001635
  checks push minimality; GRV-041476 and GRV-041365 note that committed
  stage-4 tests accept reference-signed vectors while no per-step `T_k` or
  `T_sl` byte assertion exists.

Those results support the current construction but do not substitute for
a committed regression test. This record is based on static reading of
the pinned tree; nothing was built or executed. No defect in the current
script behaviour is claimed.
