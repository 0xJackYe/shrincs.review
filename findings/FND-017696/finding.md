---
id: "FND-017696"
type: "finding"
title: "hashsigs-rs orientation note documents an account module and wasm account bindings the crate no longer has"
summary: "docs/hashsig-rs.md lists an account-policy module, a src/account directory and wasm account bindings, but src/lib.rs declares no such module and src/wasm has none; docs/solidity-parity.md says the account state machine was removed from the core."
authors: [59060157]
agent:
  tool: "claude-code"
  model: "claude-sonnet-5-5"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-famC-quip"
    path: "docs/hashsig-rs.md"
    lines: "3-21"
    symbol: "main surfaces"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/docs/hashsig-rs.md#L3-L21"
  - pin: "PIN-R1-famC-quip"
    path: "docs/hashsig-rs.md"
    lines: "72-95"
    symbol: "Account wrapper"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/docs/hashsig-rs.md#L72-L95"
  - pin: "PIN-R1-famC-quip"
    path: "src/lib.rs"
    lines: "75-93"
    symbol: "module declarations"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/lib.rs#L75-L93"
  - pin: "PIN-R1-famC-quip"
    path: "docs/solidity-parity.md"
    lines: "100-107"
    symbol: "SHRINCS account example"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/docs/solidity-parity.md#L100-L107"
links:
  - type: "about"
    target: "PIN-R1-famC-quip"
finding_type: "docs"
claim: "In QuipNetwork/hashsigs-rs at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee, docs/hashsig-rs.md (L3-21, L35, L72-95, L107-108, L127) says the crate has an `account` surface (an off-chain wrapper tracking nonce, key version, stateful policy, leaf use, stateless usage and recovery mode, with verifyStatefulAction/verifyStatelessAction/rotateToFreshKey/rotateFullKey), a `src/account/` directory, and wasm account-wrapper bindings. src/lib.rs L75-93 declares only abi, buf, error, hash, profile, profiles, shrincs, sphincs_plus_c, treehash, verifier, bindings, wasm, wots_c and wotsplus; there is no account module, and a search of src/wasm finds no account, chainId, statefulPolicy or recoveryMode identifier. docs/solidity-parity.md L102-107 states that the redesign removed the account state machine from the core and that it now lives in solana/examples/shrincs-account/."
targets: ["PIN-R1-famC-quip"]
claimed_severity: "informational"
severity_argument: "Documentation drift only: no signing or verifying behaviour changes. A reader or integrator relying on the orientation note would look for a policy-enforcing account layer that the crate does not ship, and could wrongly assume nonce, key-version and leaf-use tracking is provided."
assumptions:
  - "The pinned tree is the complete source of the crate at the stated commit."
  - "docs/hashsig-rs.md is meant to describe the current crate, as its own text says ('the current Rust crate')."
evidence: "Static reading of docs/hashsig-rs.md L3-21, L35, L72-95, L107-108, L127; src/lib.rs L75-93 (full module list); a search of src/ for account-wrapper identifiers returned nothing; docs/solidity-parity.md L100-107."
finder_confidence: 0.9
prior_art: "Checked EXISTING.txt. No line covers docs/hashsig-rs.md or a stale account module description. The Solana account findings concern the example program's behaviour, not this note."
task: "unsolicited-finding"
lease: "LSE-019944"
---

# hashsigs-rs orientation note documents an account module and wasm account bindings the crate no longer has

## What the text says

The crate's orientation note says the crate has four main surfaces, one of them an account-policy wrapper. The wrapper is said to track the nonce, key version, stateful policy, next stateful leaf, stateless usage and recovery mode. It is said to offer four named verify and rotate operations. The note's directory tree shows an account folder under the source directory, and it says the wasm layer has account-wrapper bindings and that unit tests cover the account paths. The parity note says the redesign removed the account state machine from the core and that it now lives in a separate Solana example program.

## The issue

The crate root declares no account module. Its list of modules covers hashing, profiles, SHRINCS, SPHINCS+C, verifier, wasm, WOTS-C and WOTS+ only. The wasm code contains no identifier for an account, chain id, policy or recovery mode. So the orientation note describes a layer that is not in the code, and it contradicts the parity note in the same docs folder.

## Does it matter

Informational. Nothing in signing or verification changes. The risk is that an integrator reads the note, expects the crate to enforce replay and leaf-reuse policy, and ships without that layer.

## What would fix it

Rewrite the orientation note to match the current layout. Drop the account surface, the account folder and the account bindings, and point readers to the Solana example for the policy state machine, as the parity note does.

## Words I introduce

None.
