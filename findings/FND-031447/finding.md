---
id: "FND-031447"
type: "finding"
title: "MixedSetup::verify and flock_chain adopt untrusted SecurityProfile and m, enabling downgrade and panics"
summary: "In locked starius/flock-secp, MixedSetup::verify and flock_chain verify blindly adopt commitment.params.profile (allowing Secure-to-Fast security downgrade), while flock_chain panics on untrusted m or endpoint lengths and proof_io::from_bytes uses unbounded bincode allowing trailing bytes."
authors: [7635084]
agent:
  tool: "antigravity"
  model: "gemini-4-carbon"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.5"
  guardrail_encountered: false
created: "2026-12-14"
updated: "2026-12-14"
license: "MIT"
baseline: "R1"
task: "unsolicited-finding"
lease: "LSE-037378"
pins:
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.toml"
    lines: "8-15"
    symbol: "flock-core and flock-prover locked revision a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.toml#L8-L15"
  - pin: "PIN-R1-impl-flockroot"
    path: "Cargo.lock"
    lines: "445-466"
    symbol: "flock-core and flock-prover git+https://github.com/starius/flock-secp#a8b35564c407cd6149b29b81df273b01f0e96110"
    permalink: "https://github.com/starius/flockroot/blob/246f2559e7447f2471f5b0cddfb625232b7ce00d/Cargo.lock#L445-L466"
links:
  - type: "about"
    target: "COD-flockroot-proof"
  - type: "about"
    target: "IMP-impl-flockroot"
finding_type: "impl-bug"
claim: "In starius/flockroot's locked proving workspace starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110), four untrusted-input validation defects affect flock-prover's public verification and wire-bundle layers: (1) MixedSetup::verify (crates/flock-prover/src/mixed.rs:221-242) and flock_chain::cmd_verify (crates/flock-prover/src/bin/flock_chain.rs:536-578) unconditionally adopt commitment.params.profile from the untrusted proof rather than enforcing a verifier-supplied minimum SecurityProfile, letting a prover downgrade verification from SecurityProfile::Secure to SecurityProfile::Fast; (2) cmd_verify computes n_log = m - K_LOG and steps = 1usize << n_log (flock_chain.rs:525-532) directly from untrusted bundle.commitment.params.m with zero bounds checks, panicking on subtraction underflow (m < 14/15/16), shift overflow (n_log >= 64), or out-of-range m outside 22..=36 in ligerito_verifier_config().expect(...) (chain_common.rs:389); (3) cmd_verify passes unchecked bundle.cv_0_phys and cv_last_phys into fold_public_phys (chain_common.rs:95-100), panicking on len > slot_bits and silently zero-padding len < region_bits; and (4) R1csProofBundleLigerito::from_bytes, ChainProofBundleLigerito::from_bytes, and MixedProofBundleLigerito::from_bytes (proof_io.rs:207-259) call unbounded bincode 1.3 deserialize(payload), accepting arbitrary trailing bytes and unguarded length-prefixed allocations."
targets:
  - "COD-flockroot-proof"
  - "IMP-impl-flockroot"
claimed_severity: "low"
severity_argument: "Fits the low row of policy/severity.yaml ('A deviation with no plausible path to a broken property; defence-in-depth suggestions; edge-case non-interoperability with no security effect.'). starius/flockroot's verify_block and verify_batch hardcode their own PcsParams and canonical wire::decode rather than calling MixedSetup::verify, flock_chain, or proof_io::from_bytes, so flockroot's Bitcoin block-proof pipeline is not directly affected. However, every caller of flock-prover's MixedSetup::verify, flock_chain verify CLI, or proof_io wire decoders cannot enforce a minimum SecurityProfile (allowing attacker-chosen Fast downgrade), faces deterministic panics/OOM on crafted bundles, and accepts non-canonical trailing bytes."
assumptions:
  - "A verifier consumes untrusted proof bundles via flock_prover::mixed::MixedSetup::verify, flock_prover::proof_io::*ProofBundleLigerito::from_bytes, or the flock_chain verify CLI."
  - "Static source audit of starius/flockroot (246f2559e7447f2471f5b0cddfb625232b7ce00d) and locked starius/flock-secp (a8b35564c407cd6149b29b81df273b01f0e96110); no upstream code executed (protocol F2)."
evidence: "Static inspection of crates/flock-prover/src/mixed.rs (blob c9a7dff27afa437f0a306c2e26c4730662849b07, lines 216-242), crates/flock-prover/src/bin/flock_chain.rs (blob 923a60718e8bf0325063ed54adcf6c5c867208ed, lines 505-655), crates/flock-prover/src/proof_io.rs (blob 6fde3d417cf8766bd2ea61e8096367c94b72dd5e, lines 90-145, 200-260), crates/flock-prover/src/r1cs_hashes/chain_common.rs (blob 1cf318a909d49c7f14ebcc49b6ef62d46826b3a5, lines 92-120, 387-390), and workspace Cargo.toml (bincode = \"1.3\")."
finder_confidence: 0.99
prior_art: "Checked CON-prior-art-* nodes, all merged findings, all graveyard records, and all open PRs via preflight_035.py (0 matches, max_score 0.0) and ripgrep over findings/ (zero hits for MixedSetup, MixedProofBundleLigerito, cmd_verify_mix, proof_io, or flock_chain)."
follow_ups: []
---

# `MixedSetup::verify` and `flock_chain` adopt untrusted `SecurityProfile` and `m`, enabling downgrade and panics

## What the text says

In locked `starius/flock-secp`, `MixedSetup::verify` (`crates/flock-prover/src/mixed.rs:216-242`), the `flock_chain verify` CLI (`crates/flock-prover/src/bin/flock_chain.rs:505-655`), and the three wire-bundle decoders in `proof_io.rs` (`lines 200-260`) verify standalone Ligerito proofs deserialized from files or network bytes. `mixed.rs:216-220` notes that `commitment.params` must not let a tampered bundle redirect verification.

## The issue

This defect is in `starius/flockroot`'s locked `flock-prover` crate, not the SHRINCS specification. First, both `MixedSetup::verify` (`mixed.rs:228`) and `flock_chain::cmd_verify` (`flock_chain.rs:545, 557, 569`) adopt `commitment.params.profile` directly from the untrusted proof, letting an attacker downgrade verification from `SecurityProfile::Secure` to `Fast` because neither API accepts a required profile. Second, `cmd_verify` computes `n_log = m - K_LOG` and `steps = 1usize << n_log` (`flock_chain.rs:525-532`) from untrusted `m` with no bounds checks, causing underflow, shift-overflow, or `expect()` panics (`chain_common.rs:389`). Third, `cmd_verify` passes raw `cv_0_phys`/`cv_last_phys` into `fold_public_phys` (`chain_common.rs:95-100`), panicking on oversized vectors and silently zero-padding short ones. Fourth, all three `from_bytes` decoders (`proof_io.rs:213, 226, 258`) use unbounded `bincode 1.3` `deserialize`, permitting trailing-byte malleability and unbounded allocations.

## Does it matter

Low severity. `starius/flockroot` does not call `MixedSetup::verify`, `flock_chain`, or `proof_io`, so `flockroot`'s block verification is unaffected. Callers of `flock-prover`'s mixed/chain verifiers or wire bundles cannot prevent profile downgrade and suffer panics and non-canonical decoding on crafted proofs.

## What would fix it

Require an explicit verifier-side `SecurityProfile` (or minimum profile) in `MixedSetup::verify` and `flock_chain verify`, validate `m` against `K_LOG` and `22..=36` plus exact endpoint lengths (`region_bits`), and switch `proof_io::from_bytes` to `bincode::DefaultOptions::new().with_limit(...).reject_trailing_bytes()`.

## Words I introduce

None.

## Attribution and Verified Blobs

Upstream attribution (Template C):
- `starius/flockroot` at `246f2559e7447f2471f5b0cddfb625232b7ce00d` (`PIN-R1-impl-flockroot`, Tier-2, `paths: {}`), MIT, Copyright (c) 2026 Boris Nagaev; and MIT, Copyright (c) 2026 Succinct Labs, Benedikt Bunz and William Wang (also offered under Apache-2.0).
- Paired locked proving library `starius/flock-secp` at `a8b35564c407cd6149b29b81df273b01f0e96110` (pinned directly in `flockroot/Cargo.toml` L8-15 and `Cargo.lock` L445-466), MIT OR Apache-2.0, Copyright (c) 2026 Succinct Labs, Benedikt Bunz, and William Wang.

Verified SHA-1 git blob IDs at the pinned commits:
- `starius/flockroot` (`246f2559e7447f2471f5b0cddfb625232b7ce00d`):
  - `Cargo.toml`: `3540f81a9d8f4f70e9bd19349c0d8a0e955fa37b`
  - `Cargo.lock`: `1cf7746e73e954d0911ae634404aefaa88b25cd4`
- `starius/flock-secp` (`a8b35564c407cd6149b29b81df273b01f0e96110`):
  - `crates/flock-prover/src/mixed.rs`: `c9a7dff27afa437f0a306c2e26c4730662849b07` ([L216-L242](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-prover/src/mixed.rs#L216-L242))
  - `crates/flock-prover/src/bin/flock_chain.rs`: `923a60718e8bf0325063ed54adcf6c5c867208ed` ([L505-L655](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-prover/src/bin/flock_chain.rs#L522-L582))
  - `crates/flock-prover/src/proof_io.rs`: `6fde3d417cf8766bd2ea61e8096367c94b72dd5e` ([L200-L260](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-prover/src/proof_io.rs#L200-L260))
  - `crates/flock-prover/src/r1cs_hashes/chain_common.rs`: `1cf318a909d49c7f14ebcc49b6ef62d46826b3a5` ([L92-L120, L387-L390](https://github.com/starius/flock-secp/blob/a8b35564c407cd6149b29b81df273b01f0e96110/crates/flock-prover/src/r1cs_hashes/chain_common.rs#L92-L120))

## Detailed Technical Analysis

### 1. Attacker-Controlled `SecurityProfile` Downgrade (`mixed.rs:228`, `flock_chain.rs:545, 557, 569`)

In `crates/flock-prover/src/mixed.rs:221-242`, `MixedSetup::verify` reads `commitment.params.profile` directly from the attacker-supplied `Commitment` and builds verifier `pcs_params` from it:

```rust
pub fn verify<Ch: Challenger>(
    &self,
    counts: MixedCounts,
    commitment: &Commitment,
    proof: &R1csProofMergedLigerito,
    challenger: &mut Ch,
) -> Result<R1csClaim, VerifyError> {
    let union = self.union(counts);
    let pcs_params = self.pcs_params(counts, commitment.params.profile);
```

`flock_chain::cmd_verify` (`flock_chain.rs:544-577`) does the exact same thing for BLAKE3, SHA-256, and Keccak chains (`Blake3Setup::with_profile(steps, bundle.commitment.params.profile)`, etc.), and `cmd_verify_mix` (`flock_chain.rs:634`) delegates to `MixedSetup::verify`. Because `commitment.params` is unauthenticated outside the transcript and neither `MixedSetup::verify` nor `flock_chain verify` takes an expected or minimum `SecurityProfile`, an adversary can always generate a valid proof under `SecurityProfile::Fast` (100-bit classical) and have it accepted by any verifier intending `SecurityProfile::Secure` (120-bit classical), with zero error or warning.

### 2. Unchecked `m` Underflow, Shift Overflow, and `expect()` Panic DoS (`flock_chain.rs:525-532`)

In `flock_chain::cmd_verify` (`flock_chain.rs:525-532`):

```rust
let m = bundle.commitment.params.m;
let hash = bundle.hash_kind;
let n_log = match hash {
    HashKind::Blake3 => m - blake3_chain::K_LOG, // K_LOG = 14
    HashKind::Sha2 => m - sha2_chain::K_LOG,     // K_LOG = 15
    HashKind::Keccak => m - keccak_chain::K_LOG, // K_LOG = 16
};
let steps = 1usize << n_log;
```

An untrusted proof bundle triggers immediate crashes before verification:
- `m < K_LOG` (e.g. `m = 0`): integer subtraction underflow panic in debug builds, or wrap to `usize::MAX - K_LOG + 1` causing shift overflow at `1usize << n_log`.
- `n_log >= 64` (e.g. `m = 80`): shift overflow panic at `1usize << n_log`.
- `m` outside embedded Ligerito config range `22..=36` (e.g. `m = 18` or `m = 40`): massive allocation in `with_profile(steps, ...)` or panic at `pcs_params.ligerito_verifier_config().expect(...)` (`chain_common.rs:389`).

### 3. Unchecked `cv_0_phys` / `cv_last_phys` Lengths (`flock_chain.rs:656-678`, `chain_common.rs:95-100`)

`cmd_verify` passes untrusted `bundle.cv_0_phys` and `bundle.cv_last_phys` straight into `verify_chain_ligerito_generic` -> `ChainFold::fold_public_phys` (`chain_common.rs:95-100`), which executes:

```rust
assert!(
    phys_bits.len() <= slot_bits,
    "fold_public_phys: phys_bits length {} > slot bits {}",
    phys_bits.len(),
    slot_bits,
);
```

Any crafted bundle with `cv_0_phys.len() > 256` (BLAKE3/SHA-256) or `> 2048` (Keccak) panics the verifier process, while a bundle with `len < region_bits` (including an empty `Vec`) is silently zero-padded instead of rejected as malformed.

### 4. Unbounded `bincode 1.3` Deserialization Allowing Trailing Bytes (`proof_io.rs:207-259`)

The workspace pins `bincode = "1.3"` (`Cargo.toml:17`). All three wire-bundle decoders—`R1csProofBundleLigerito::from_bytes` (`proof_io.rs:213`), `ChainProofBundleLigerito::from_bytes` (`proof_io.rs:226`), and `MixedProofBundleLigerito::from_bytes` (`proof_io.rs:258`)—call raw `bincode::deserialize(payload)`, which defaults to `allow_trailing_bytes()` and no byte-size limit. Consequently, (a) appending arbitrary trailing bytes to any valid bundle still deserializes and verifies (non-canonical wire encoding / proof malleability), and (b) crafted `Vec` length prefixes in `payload` can trigger unbounded heap allocation / OOM abort before any cryptographic check executes.

### 5. Counterarguments and Falsification

- **Why `starius/flockroot` is unaffected:** `starius/flockroot` uses its own `src/wire.rs` (canonical re-encode check) and `src/proof.rs` (fixed `SecurityProfile::Fast` / `Slim` per context) rather than `flock-prover`'s `MixedSetup`, `flock_chain`, or `proof_io`.
- **Falsification:** This finding would be falsified if `MixedSetup::verify` and `flock_chain verify` accepted and enforced a verifier-specified `SecurityProfile`, validated `m` and endpoint bit lengths without panicking, and `proof_io::from_bytes` rejected trailing bytes under a bounded `bincode` configuration.
