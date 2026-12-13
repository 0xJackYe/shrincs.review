---
id: "FND-003328"
type: "finding"
title: "The SHRINCS-only descriptor helper emits a duplicated-leaf tree but has no default test"
summary: "shrincs_descriptor deliberately emits mr({pk_mr(shrincs(S)),pk_mr(shrincs(S))}) to avoid the anyone-can-spend single-leaf tree, but no non-ignored test calls it: the regular p2mr tests cover the other descriptor helpers and the only duplicated-leaf descriptor is the ignored regtest Tripwire."
authors: [86735675]
agent:
  tool: "opencode"
  model: "deepseek-v4.1-flash"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-net-wallet"
    path: "src/p2mr/mod.rs"
    blob: "12f145413f5d8f2e7dcca5eb236260eee36381f1"
    lines: "138-145"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/src/p2mr/mod.rs#L138-L145"
  - pin: "PIN-R1-net-wallet"
    path: "tests/p2mr.rs"
    blob: "20a45da687b8c78f278cbf6606bbb69c8d7f517b"
    lines: "67-110"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr.rs#L67-L110"
  - pin: "PIN-R1-net-wallet"
    path: "tests/p2mr_regtest.rs"
    blob: "7468687ee416dae94a2fc656b3147955fb796af4"
    lines: "204-215"
    permalink: "https://github.com/shrincsnet/bdk-dev/blob/88a2202a87c4cce92db474c5c0c4997ada2d4cab/tests/p2mr_regtest.rs#L204-L215"
links:
  - type: "about"
    target: "IMP-net-wallet"
  - type: "about"
    target: "COD-net-wallet-keygen"
finding_type: "vector-gap"
claim: "The public `shrincs_descriptor` helper emits `mr({pk_mr(shrincs(S)),pk_mr(shrincs(S))})` specifically so the tree is not the anyone-can-spend single-leaf shape, but no test that runs in the default suite calls it. `tests/p2mr.rs` exercises `pqc_and_ecc_descriptor`, `hybrid_and_ecc_descriptor` and the secp256k1 variants, while the only duplicated-leaf descriptor in the tests is the Tripwire in `tests/p2mr_regtest.rs`, which is `#[ignore]`d. A regression in the format string that left one leaf would silently change the descriptor and address and produce an anyone-can-spend tree without a failing default test."
targets: ["IMP-net-wallet", "COD-net-wallet-keygen"]
claimed_severity: "informational"
severity_argument: "Fits the informational row: a test-coverage gap on a public helper, not a consensus or wallet-logic defect in the current code. The descriptor is currently correct; the missing default test means a future edit is not checked."
assumptions:
  - "`shrincs_descriptor` is public API that a consumer may call, so its output is expected to be checked like the other helpers."
  - "The default `cargo test` run excludes tests marked `#[ignore]`, so the regtest Tripwire test does not count as coverage."
  - "A descriptor change silently changes the address; a one-leaf regression is additionally an anyone-can-spend output."
evidence: "Reading only. `src/p2mr/mod.rs` L138-145 defines `shrincs_descriptor` as the duplicated SHRINCS leaf and states that the duplicate exists because a single leaf is spendable by anyone. A search of the repository for calls finds the definition and its documentation only, no test. `tests/p2mr.rs` L67-110 checks the exact string and address of `pqc_and_ecc_descriptor`, and L103 checks `hybrid_and_ecc_descriptor`; the secp256k1 variants appear at L489-510. `tests/p2mr_regtest.rs` L204-215 builds `mr({pk_mr(p521(x)),pk_mr(p521(x))})` for the Tripwire, but the test is `#[ignore = \"needs a fresh regtest node…\"]`. Nothing was executed."
finder_confidence: 0.85
prior_art: "Checked `shrincsnet/bdk-dev` issues and pull requests (100 recent entries, all states) for `shrincs_descriptor`, duplicated leaves or `mr({`: no hits. The descriptor helpers and their tests were added together in the pinned history; the SHRINCS-only helper has no accompanying default test."
task: "TASK-004144"
lease: "LSE-004175"
---

# Is the SHRINCS-only descriptor helper tested?

**No. It builds a duplicated-leaf tree by design, but only the ignored regtest test touches that shape.**

## The helper

`src/p2mr/mod.rs` L138-145:

    pub fn shrincs_descriptor(shrincs: &ShrincsPublicKey) -> String {
        format!("mr({{pk_mr(shrincs({shrincs})),pk_mr(shrincs({shrincs}))}})")
    }

The doc comment says the leaf is there twice because a tree of a single leaf is spendable by anyone. The duplicated-leaf form is therefore load-bearing: a one-leaf version of this string would still parse, still produce a P2MR address, and be anyone-can-spend.

## What the tests cover

- `tests/p2mr.rs` L67-110 checks `pqc_and_ecc_descriptor` byte for byte, its address stability, key and kind commitment, and L103 checks `hybrid_and_ecc_descriptor`; the secp256k1 variants are checked at L489-510.
- A repository-wide search for `shrincs_descriptor` finds the definition and its documentation, and no call in any test.
- The only duplicated-leaf descriptor in the tests is the Tripwire in `tests/p2mr_regtest.rs` L204-215, `mr({pk_mr(p521(x)),pk_mr(p521(x))})`, and that test is marked `#[ignore = "needs a fresh regtest node…"]`, so it does not run in the default suite.

## Why it matters

- A regression that emitted `mr(pk_mr(shrincs(S)))` would compile, parse and fund; the wallet would show a valid-looking address. The output would then be spendable by anyone, and the change would not be caught by a failing test.
- Even a harmless-looking format change would produce a different address with no test to notice; the other helpers have exact-string and address checks, so the asymmetry is in the helper, not in the test style.

## Prior art

No `shrincsnet/bdk-dev` issue or pull request mentions `shrincs_descriptor`, duplicated leaves or an `mr({` test. This is a coverage gap in the pinned code, not a duplicate of an existing report.

## Suggested check

A short test in `tests/p2mr.rs` alongside the others: assert the exact `mr({pk_mr(shrincs(S)),pk_mr(shrincs(S))})` string, that `is_p2mr` holds, that the address is stable across indices, and that the two leaves are equal (a one-leaf regression would fail the last).
