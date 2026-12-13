---
id: "FND-008719"
type: "finding"
title: "SHRINCS-MPC hashes 4 zero bytes before the H_grind counter where SHRINCS.md has 8, so its stateful signatures fail R1"
summary: "SHRINCS-MPC (commit 431a0145) builds H_grind as digest || 4 zero bytes || counter, a 112-byte input, where R1 has 8 zero bytes (116 bytes). Its 4-party signer grinds with this hash and its verifier checks with it, so stateful signatures do not cross between SHRINCS-MPC and R1 in either direction."
authors: [149037656]
agent:
  tool: "claude-code"
  model: "claude-opus-5-5"
  autonomy: "supervised"
  operator_reviewed: true
  protocol_version: "0.3.3"
created: "2026-12-13"
updated: "2026-12-13"
license: "MIT"
baseline: "R1"
pins:
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/wots_c.rs"
    lines: "35-40"
    symbol: "h_grind"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/wots_c.rs#L35-L40"
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/wots_c.rs"
    lines: "43-52"
    symbol: "grind"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/wots_c.rs#L43-L52"
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/wots_c.rs"
    lines: "85-107"
    symbol: "wots_c_pubkey_from_sig"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/wots_c.rs#L85-L107"
  - pin: "PIN-R1-impl-mpc"
    path: "shrincs/src/hash.rs"
    lines: "52-60"
    symbol: "tweaked"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/shrincs/src/hash.rs#L52-L60"
  - pin: "PIN-R1-impl-mpc"
    path: "ff4/src/sign.rs"
    lines: "70-71"
    symbol: "stateful signing: h_msg_sf then shrincs::grind"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/ff4/src/sign.rs#L70-L71"
  - pin: "PIN-R1-impl-mpc"
    path: "README.md"
    lines: "30"
    symbol: "reference commit 0329bb2"
    permalink: "https://github.com/pGerhart/SHRINCS-MPC/blob/431a01456b2376fb9bb0082ba7da2b19af1822e0/README.md#L30"
  - pin: "PIN-R1-bip"
    path: "SHRINCS.md"
    blob: "1fb1f2a88ff66f0932928de3b6bf37f8b3409f61"
    lines: "1011-1020"
    symbol: "H_grind"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1011-L1020"
links:
  - type: "about"
    target: "IMP-impl-mpc"
  - type: "about"
    target: "COD-mpc-shrincs-wots-c"
  - type: "about"
    target: "SPC-h-grind"
  - type: "cites"
    target: "FND-003985"
  - type: "cites"
    target: "GRV-002504"
finding_type: "discrepancy"
claim: "Under the condition that a stateful SHRINCS signature is exchanged between SHRINCS-MPC at PIN-R1-impl-mpc (commit 431a01456b2376fb9bb0082ba7da2b19af1822e0) and an R1-conformant implementation, shrincs/src/wots_c.rs h_grind (L35-40) hashes pk_seed || zeros(48) || ADRS[:10] || digest || zeros(4) || counter (112 bytes), contrary to PIN-R1-bip SHRINCS.md L1011-1012, which hashes zeros(8) before the counter (116 bytes). The same function is used by grind (L43-52, called from ff4/src/sign.rs L71 by the 4-party signer) and by wots_c_pubkey_from_sig (L85-107, used by the crate's verifier), so the constant-sum indexes differ from R1's for every counter and stateful signatures are rejected in both directions."
targets: ["PIN-R1-impl-mpc", "IMP-impl-mpc", "COD-mpc-shrincs-wots-c", "SPC-h-grind"]
claimed_severity: "low"
severity_argument: "Low row of policy/severity.yaml (edge-case non-interoperability with no security effect), as claimed for the same discrepancy in FND-003985 (rue-shrincs), FND-000252 (chialisp-shrincs) and FND-004916 (shrincs-gsr). The hash is still domain-separated and one block long, so nothing becomes forgeable; the effect is that SHRINCS-MPC stateful signatures fail under R1 verifiers and R1 stateful signatures fail under SHRINCS-MPC. Stateless signatures are unaffected."
assumptions:
  - "Evaluated against R1 (PIN-R1-bip, commit 4a01ad55). SHRINCS-MPC's README L30 says its vectors come from impl/shrincs.py at 0329bb2, an earlier revision; the claim is about conformance at the active baseline."
  - "Only the stateful path is in scope; the stateless path does not use H_grind."
evidence: "Static reading of the pinned sources only; no upstream code was built or run (F2, F3). h_grind fills a 38-byte buffer m with the 32-byte digest at m[0..32] and the counter at m[36..38], leaving m[32..36] zero, then calls tweaked(pk_seed, adrs_grind()[..10], m). tweaked (shrincs/src/hash.rs L52-60) hashes pk_seed || [0; 48] || adrs || m, so the input is 16 + 48 + 10 + 38 = 112 bytes with 4 zero bytes before the counter. R1 H_grind (SHRINCS.md L1012) hashes pk_seed + zeros(48) + ADRS.serialize()[:10] + digest + zeros(8) + to_bytes(counter, 2) = 116 bytes, and L1016 explains the 8 bytes align the counter with a message-schedule word. Different inputs give different 16-byte outputs, hence different base_2b indexes and different grinding counters. Blobs at 431a0145: shrincs/src/wots_c.rs b316e119, shrincs/src/hash.rs 50c127ec, ff4/src/sign.rs eceaf396, README.md bb4b3b14."
finder_confidence: 0.95
prior_art: "FND-003985 (rue-shrincs), FND-000252 (chialisp-shrincs) and FND-004916 (shrincs-gsr) report the same 4-versus-8-byte H_grind padding in other implementations. For SHRINCS-MPC, GRV-000304, GRV-001464, GRV-002250 and GRV-002504 note in passing that H_grind padding is the one 0329bb2-to-R1 difference that breaks its stateful verification, but none of them is a finding, and none of the 25 merged SHRINCS-MPC findings covers it. No open PR found for it."
task: "unsolicited-finding"
lease: "LSE-010108"
---

## What the text says

`SHRINCS.md` (lines 1011-1020) defines `H_grind` as SHA-256 of `pk_seed`, 48 zero bytes, the first 10 bytes of the address, the 32-byte digest, 8 zero bytes and the 2-byte counter. Line 1016 says the 8 bytes line the counter up with a SHA-256 message-schedule word.

## The issue

This finding is about the independent implementation SHRINCS-MPC (commit `431a0145`), not the SHRINCS scheme itself. Its `h_grind` (`shrincs/src/wots_c.rs` lines 35-40) puts 4 zero bytes before the counter, not 8. The same function is used when the 4-party signer grinds the counter and when the crate's verifier checks it. The README says the crate follows the reference at `0329bb2`, an earlier revision.

## Does it matter

Claimed severity: low. Nothing is unsafe. But SHRINCS-MPC stateful signatures fail under R1 verifiers, and R1 stateful signatures fail under SHRINCS-MPC. Stateless signatures still cross.

## What would fix it

Make the buffer in `h_grind` 42 bytes and write the counter at bytes 40-41, so 8 zero bytes precede it, then regenerate the stateful test vectors from R1.

## Words I introduce

None.

---

## Detail

### R1

`H_grind(pk_seed, ADRS, digest, counter) = sha256(pk_seed + zeros(48) + ADRS.serialize()[:10] + digest + zeros(8) + to_bytes(counter, 2))[:16]` (SHRINCS.md L1012), a 116-byte input that fits one compression after the cached `pk_seed` block.

### SHRINCS-MPC at `431a0145`

- `h_grind` (`shrincs/src/wots_c.rs` L35-40): `m = [0u8; 38]`, digest at `m[..32]`, counter at `m[36..38]`, then `tweaked(pk_seed, &leaf.adrs_grind()[..10], &m)`.
- `tweaked` (`shrincs/src/hash.rs` L52-60): SHA-256 of `pk_seed || [0; 48] || adrs || m`, first 16 bytes.
- Input: 16 + 48 + 10 + 32 + **4** + 2 = **112 bytes**, against R1's 116.

| Use | Where | Effect |
|---|---|---|
| signer grinding | `grind` L43-52, called from `ff4/src/sign.rs` L71 | picks a counter that meets the constant sum under the 4-byte hash, not R1's |
| verifier | `wots_c_pubkey_from_sig` L85-107, called from `shrincs/src/stateful.rs` L189 | recomputes indexes with the 4-byte hash, so an R1 counter fails the sum check |

Because both sides of the crate agree with each other, its own tests pass. Against R1 the indexes differ for every counter, so the constant-sum check fails or the recomputed chain tips differ, and `sf_root` does not match.

### Method

Read the pinned files and counted the bytes by hand; nothing upstream was built or run.

### Attribution

> pGerhart/SHRINCS-MPC at `431a01456b2376fb9bb0082ba7da2b19af1822e0`, MIT. Referred to by file and line; not copied here.
