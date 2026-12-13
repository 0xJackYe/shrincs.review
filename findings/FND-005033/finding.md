---
id: "FND-005033"
type: "finding"
title: "hashsigs-rs Solana rotation handlers skip STATELESS_SIGNATURE_LIMIT and leave rotation signatures uncounted"
summary: "In QuipNetwork/hashsigs-rs (solana/examples/shrincs-account/src/processor.rs L732-817), process_rotate_to_fresh_key and process_rotate_full_key verify stateless SPHINCS+C signatures without checking STATELESS_SIGNATURE_LIMIT or incrementing stateless_signatures_used."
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
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "502-551"
    symbol: "process_verify_stateless_action"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L502-L551"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "690-768"
    symbol: "install_rotated_key / process_rotate_to_fresh_key"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L690-L768"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/processor.rs"
    lines: "776-817"
    symbol: "process_rotate_full_key"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/processor.rs#L776-L817"
  - pin: "PIN-R1-famC-quip"
    path: "solana/examples/shrincs-account/src/rotation.rs"
    lines: "134-209"
    symbol: "authorize_fresh_key_rotation / authorize_full_key_rotation / stateless_half_changed"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/solana/examples/shrincs-account/src/rotation.rs#L134-L209"
  - pin: "PIN-R1-famC-quip"
    path: "src/profiles/p128s_q18.rs"
    lines: "28-42"
    symbol: "Profile128sQ18::STATELESS_SIGNATURE_LIMIT"
    permalink: "https://github.com/QuipNetwork/hashsigs-rs/blob/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee/src/profiles/p128s_q18.rs#L28-L42"
links:
  - type: "about"
    target: "IMP-famc-quip"
    note: "Solana SHRINCS account rotation handlers bypass STATELESS_SIGNATURE_LIMIT and omit stateless_signatures_used accounting"
  - type: "cites"
    target: "PIN-R1-famC-quip"
finding_type: "impl-bug"
claim: "In QuipNetwork/hashsigs-rs at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee, both key-rotation instruction handlers in the Solana SHRINCS account program — process_rotate_to_fresh_key (solana/examples/shrincs-account/src/processor.rs L732-768) and process_rotate_full_key (L776-817) — verify a stateless SPHINCS+C recovery signature via rotation::authorize_fresh_key_rotation / authorize_full_key_rotation (rotation.rs L104-192) without checking state.stateless_signatures_used >= STATELESS_SIGNATURE_LIMIT and without incrementing state.stateless_signatures_used. Consequently, (1) stateful-only rotations and full rotations that retain the same stateless key consume arbitrarily many SPHINCS+C signatures under the same FORS-C key while leaving stateless_signatures_used unchanged, and (2) even after stateless_signatures_used reaches STATELESS_SIGNATURE_LIMIT (where process_verify_stateless_action L515-517 rejects with BudgetExhausted), both rotation handlers continue accepting stateless signatures under the exhausted key."
targets: ["IMP-famc-quip"]
claimed_severity: "medium"
severity_argument: "Matches policy/severity.yaml medium ('A measurable loss of security margin that keeps the property intact; a misuse hazard the spec does not guard against'): SPHINCS+C security rests on bounding the total stateless signatures q issued under a FORS-C hypertree key (q <= 2^18 for 128s-q18, q <= 2^20 for 128s-q20 and 256s). Unaccounted stateless consumption and post-exhaustion acceptance in the on-chain rotation state machine silently erode that bound."
assumptions:
  - "An on-chain SHRINCS account executes repeated stateful-only rotations (or full rotations retaining the stateless half) or reaches STATELESS_SIGNATURE_LIMIT on a few-time FORS-C key."
  - "Static source inspection at the pinned commit plus clean-room Python state-machine verification; untrusted AGPL-3.0 Rust code was neither compiled nor executed."
evidence: "Read-only static audit of QuipNetwork/hashsigs-rs at 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee: solana/examples/shrincs-account/src/processor.rs (L502-551, L690-817, L3065-3114, blob c14c0f66d1211855fc6138deaea93491e6c258fc), solana/examples/shrincs-account/src/rotation.rs (L104-209, blob 02248f59b3d15960c31cfbcbfc45fa9154c7ac40), solana/examples/shrincs-account/src/state.rs (L67-87, blob 1356b596eca4b521ae061ed90135d905040ac620), and src/profiles/{p128s_q18,p128s_q20,p256s}.rs (blobs 254f43fcdb9a46e345af33ec6021884118866bde, 5462a3829bf2e105a23f4390f86b3006db0cc39f, 262787a3dcde7fba8d2bdecbaf45354f43643790); verified via clean-room Python state-machine trace and FORS-C security degradation calculation."
finder_confidence: 0.99
prior_art: "Checked findings/ on upstream/main and all open/closed PRs on shrincsnet/shrincs.review. Zero existing findings target QuipNetwork/hashsigs-rs or report the missing stateless-signature budget enforcement in Solana key rotation."
task: "unsolicited-finding"
lease: "LSE-006045"
---

## What the text says

In `QuipNetwork/hashsigs-rs`, the Solana account program stores `stateless_signatures_used` in `ShrincsAccountState` (`solana/examples/shrincs-account/src/state.rs` line 78). `process_verify_stateless_action` (`processor.rs` lines 515-517, 543) rejects signatures at `STATELESS_SIGNATURE_LIMIT` (`BudgetExhausted`) and increments `stateless_signatures_used` on success. Both `process_rotate_to_fresh_key` (lines 732-768) and `process_rotate_full_key` (lines 776-817) also verify stateless SPHINCS+C recovery signatures via `rotation.rs` (lines 104-192).

## The issue

Neither `process_rotate_to_fresh_key` nor `process_rotate_full_key` checks `stateless_signatures_used >= STATELESS_SIGNATURE_LIMIT` or increments `stateless_signatures_used`. `install_rotated_key` (lines 690-705) resets the counter only when `reset_stateless_usage` is true and otherwise leaves it unchanged. Stateful-only rotations and full rotations that keep the same stateless half therefore consume SPHINCS+C signatures off the books, and exhausted keys stay accepted for rotation.

## Does it matter

SPHINCS+C FORS-C security depends on bounding total stateless signatures `q` per hypertree key (`2^18` on `128s-q18`, `2^20` on `128s-q20` and `256s`). Uncounted rotations let actual signature count drift arbitrarily above the on-chain counter and let exhausted keys continue authorizing state transitions.

## What would fix it

Enforce `stateless_signatures_used < STATELESS_SIGNATURE_LIMIT` in both rotation handlers (or reserve one final budget-counted slot for full migration), and increment `stateless_signatures_used` whenever the stateless half is retained.

## Words I introduce

None.

---

## Detailed Technical Analysis

### 1. Exact State-Machine Asymmetry in `solana/examples/shrincs-account/src/processor.rs`

At pinned commit `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, three handlers verify stateless SPHINCS+C signatures against `state.current_public_key_commitment`:

1. **`process_verify_stateless_action` (`processor.rs` L502-551, blob `c14c0f66d1211855fc6138deaea93491e6c258fc`):**
   - Explicitly guards `state.stateless_signatures_used >= STATELESS_SIGNATURE_LIMIT` (L515-517), returning `ShrincsAccountError::BudgetExhausted`.
   - After `verify_stateless` returns true, increments `state.stateless_signatures_used` via saturating addition (L543).

2. **`process_rotate_to_fresh_key` (`processor.rs` L732-768):**
   - Calls `require_recovery_mode(&state)` (L741), which checks only `stateful_policy == RecoveryRotation` and `recovery_mode == true` (L713-721). It performs no check on `state.stateless_signatures_used`.
   - Calls `rotation::authorize_fresh_key_rotation` (`rotation.rs` L134-157, blob `02248f59b3d15960c31cfbcbfc45fa9154c7ac40`), which calls `authorize_action` (L104-127) -> `ShrincsVerifier::new().verify_stateless(...)` under the current stateless key.
   - Calls `install_rotated_key(&mut state, args.next_commitment, false)` (L760). Inside `install_rotated_key` (L690-705), `reset_stateless_usage` is `false`, so `state.stateless_signatures_used` is neither reset nor incremented.
   - Result: every stateful-only key rotation consumes a real FORS-C + hypertree signature under the retained stateless key while `state.stateless_signatures_used` does not advance by even 1. The module's own unit test (`processor.rs` L3065-3114) codifies this omission by asserting that `stateless_signatures_used` stays equal to its pre-rotation value (`1`) after a fresh-key rotation instead of advancing to `2`.

3. **`process_rotate_full_key` (`processor.rs` L776-817):**
   - Calls `require_recovery_mode(&state)` (L785) with no budget check.
   - Computes `stateless_key_changed = rotation::stateless_half_changed(...)` (L789-793, `rotation.rs` L202-209), then verifies `recovery_signature` under the current stateless key via `authorize_full_key_rotation` (L800-806).
   - Calls `install_rotated_key(&mut state, args.next_commitment, stateless_key_changed)` (L809). When `stateless_key_changed == false` (retaining the current `pk_seed` and `hypertree_root`), `state.stateless_signatures_used` is again left unincremented despite consuming a stateless signature.
   - Even when `state.stateless_signatures_used == STATELESS_SIGNATURE_LIMIT` (exhausted), both `process_rotate_to_fresh_key` and `process_rotate_full_key` continue to verify and accept stateless signatures under the exhausted key.

### 2. Cryptographic Impact on FORS-C Security Margin

The profile definitions bind `STATELESS_SIGNATURE_LIMIT` directly to the FORS-C hypertree capacity (`src/profiles/p128s_q18.rs` L33-37: `STATELESS_SIGNATURE_LIMIT = 262_144 = 2^18`, `HYPERTREE_HEIGHT = 18`, `NUM_HYPERTREE_LAYERS = 1`, `FORS_TREE_HEIGHT = 24`, `NUM_FORS_TREES = 6`). With `2^18` FORS-C keypairs and `5` signed trees of height `24` plus `24` bits of grinding on the omitted 6th tree, each FORS-C instance sees a Poisson average of `lambda = q / 2^18` signatures. As unaccounted rotations push `q` past `2^18`, the single-trial FORS-C forgery resistance drops steadily (e.g., from ~`138.30` bits at `q = 2^18` to ~`123.21` bits at `16x` limit and ~`113.78` bits at `64x` limit), breaking the on-chain invariant that `stateless_signatures_used` bounds real FORS-C exposure.

### 3. Static Verification Summary

| Repository & Commit | Path | Lines | Verified Git Blob SHA-1 |
| --- | --- | --- | --- |
| `QuipNetwork/hashsigs-rs` @ `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` | `solana/examples/shrincs-account/src/processor.rs` | L502-551, L690-817, L3065-3114 | `c14c0f66d1211855fc6138deaea93491e6c258fc` |
| `QuipNetwork/hashsigs-rs` @ `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` | `solana/examples/shrincs-account/src/rotation.rs` | L104-209 | `02248f59b3d15960c31cfbcbfc45fa9154c7ac40` |
| `QuipNetwork/hashsigs-rs` @ `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` | `solana/examples/shrincs-account/src/state.rs` | L67-87 | `1356b596eca4b521ae061ed90135d905040ac620` |
| `QuipNetwork/hashsigs-rs` @ `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` | `src/profiles/p128s_q18.rs` | L28-42 | `254f43fcdb9a46e345af33ec6021884118866bde` |
| `QuipNetwork/hashsigs-rs` @ `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` | `src/profiles/p128s_q20.rs` | L29-43 | `5462a3829bf2e105a23f4390f86b3006db0cc39f` |
| `QuipNetwork/hashsigs-rs` @ `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee` | `src/profiles/p256s.rs` | L28-42 | `262787a3dcde7fba8d2bdecbaf45354f43643790` |

### 4. Recommended Remediation

1. Reject with `ShrincsAccountError::BudgetExhausted` whenever `state.stateless_signatures_used` is at or above `STATELESS_SIGNATURE_LIMIT` in both `process_rotate_to_fresh_key` and `process_rotate_full_key` (or cap ordinary stateless actions at `STATELESS_SIGNATURE_LIMIT - 1` so one final budget-counted slot remains exclusively for migrating away via `RotateFullKey` when `stateless_half_changed` is true).
2. In `install_rotated_key`, when `reset_stateless_usage` is `false`, advance `state.stateless_signatures_used` by 1 using saturating addition so every accepted stateless signature under a retained SPHINCS+C key is accounted for.

### 5. Attribution

- `QuipNetwork/hashsigs-rs` at `2aee878ffbe50e43779f0f5b1e2a0af7388a8eee`, https://github.com/QuipNetwork/hashsigs-rs/tree/2aee878ffbe50e43779f0f5b1e2a0af7388a8eee, GNU Affero General Public License 3.0. Courtesy credit only. No files from it are included in this repository.

## Reproducible Verification Script

Self-contained Python 3 (stdlib-only) state-machine model reproducing the uncounted rotation consumption, post-exhaustion bypass, and `128s-q18` FORS-C security bound degradation:

```python
#!/usr/bin/env python3
"""Clean-room verification of QuipNetwork/hashsigs-rs Solana rotation stateless-budget bypass.

Models solana/examples/shrincs-account/src/processor.rs (L502-551, L690-817),
solana/examples/shrincs-account/src/rotation.rs (L104-209),
solana/examples/shrincs-account/src/state.rs (L35-101), and
src/profiles/{p128s_q18,p128s_q20,p256s}.rs
at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee.
"""

from dataclasses import dataclass
import math


STATELESS_LIMIT_128S_Q18 = 262_144
STATELESS_LIMIT_128S_Q20 = 1_048_576
STATELESS_LIMIT_256S = 1_048_576


@dataclass
class ShrincsAccountState:
    current_public_key_commitment: bytes
    nonce: int = 0
    key_version: int = 0
    stateless_signatures_used: int = 0
    stateful_policy: str = "MonotonicIndex"
    stateful_policy_frozen: bool = False
    next_stateful_leaf_index: int = 1
    recovery_mode: bool = False


def install_rotated_key(state: ShrincsAccountState, next_commitment: bytes, reset_stateless_usage: bool) -> None:
    state.current_public_key_commitment = next_commitment
    state.key_version += 1
    if reset_stateless_usage:
        state.stateless_signatures_used = 0
    state.next_stateful_leaf_index = 1
    state.stateful_policy = "MonotonicIndex"
    state.stateful_policy_frozen = False
    state.recovery_mode = False
    state.nonce += 1


def process_verify_stateless_action(state: ShrincsAccountState, limit: int, sig_valid: bool = True) -> str:
    if state.stateful_policy == "RecoveryRotation" and not state.recovery_mode:
        return "Err(RecoveryNotArmed)"
    if state.stateless_signatures_used >= limit:
        return "Err(BudgetExhausted)"
    if not sig_valid:
        return "Err(InvalidSignature)"
    state.nonce += 1
    state.stateless_signatures_used += 1
    return "Ok"


def process_rotate_to_fresh_key(state: ShrincsAccountState, next_commitment: bytes, sig_valid: bool = True) -> str:
    if state.stateful_policy != "RecoveryRotation":
        return "Err(RecoveryPolicyRequired)"
    if not state.recovery_mode:
        return "Err(RecoveryNotArmed)"
    if not sig_valid:
        return "Err(InvalidSignature)"
    install_rotated_key(state, next_commitment, reset_stateless_usage=False)
    return "Ok"


def process_rotate_full_key(
    state: ShrincsAccountState,
    next_commitment: bytes,
    stateless_half_changed: bool,
    sig_valid: bool = True,
) -> str:
    if state.stateful_policy != "RecoveryRotation":
        return "Err(RecoveryPolicyRequired)"
    if not state.recovery_mode:
        return "Err(RecoveryNotArmed)"
    if not sig_valid:
        return "Err(InvalidSignature)"
    install_rotated_key(state, next_commitment, reset_stateless_usage=stateless_half_changed)
    return "Ok"


def main() -> None:
    limit = STATELESS_LIMIT_128S_Q18
    actual_stateless_sigs_emitted = 0

    st = ShrincsAccountState(current_public_key_commitment=b"\x01" * 32)
    for i in range(1, 11):
        st.stateful_policy = "RecoveryRotation"
        st.recovery_mode = True
        res = process_rotate_to_fresh_key(st, bytes([i + 1]) * 32)
        assert res == "Ok"
        actual_stateless_sigs_emitted += 1

    print(
        f"Scenario 1 (10 RotateToFreshKey rotations on retained stateless key): "
        f"actual_stateless_sigs={actual_stateless_sigs_emitted}, "
        f"on-chain stateless_signatures_used={st.stateless_signatures_used}, "
        f"key_version={st.key_version}, nonce={st.nonce}"
    )
    assert actual_stateless_sigs_emitted == 10 and st.stateless_signatures_used == 0

    st.stateful_policy = "RecoveryRotation"
    st.recovery_mode = True
    res_same = process_rotate_full_key(st, b"\x99" * 32, stateless_half_changed=False)
    assert res_same == "Ok"
    actual_stateless_sigs_emitted += 1
    print(
        f"Scenario 2 (RotateFullKey with stateless_half_changed=False): "
        f"result={res_same}, actual_stateless_sigs={actual_stateless_sigs_emitted}, "
        f"on-chain stateless_signatures_used={st.stateless_signatures_used}"
    )
    assert st.stateless_signatures_used == 0

    st.stateless_signatures_used = limit
    st.stateful_policy = "RecoveryRotation"
    st.recovery_mode = True
    res_action = process_verify_stateless_action(st, limit)
    res_rot_fresh = process_rotate_to_fresh_key(st, b"\xAA" * 32)
    st.stateful_policy = "RecoveryRotation"
    st.recovery_mode = True
    res_rot_full = process_rotate_full_key(st, b"\xBB" * 32, stateless_half_changed=False)
    print(
        f"Scenario 3 (at exhausted budget {limit}/{limit}): "
        f"VerifyStatelessAction={res_action}, "
        f"RotateToFreshKey={res_rot_fresh}, "
        f"RotateFullKey(unchanged)={res_rot_full}, "
        f"final stateless_signatures_used={st.stateless_signatures_used}"
    )
    assert res_action == "Err(BudgetExhausted)"
    assert res_rot_fresh == "Ok" and res_rot_full == "Ok"

    for mult in [1, 4, 16, 64]:
        q = limit * mult
        lam = q / (1 << 18)
        e_r5 = lam + 15 * lam**2 + 25 * lam**3 + 10 * lam**4 + lam**5
        sec_bits = 144.0 - math.log2(e_r5)
        print(f"Profile 128s-q18 FORS-C bound at q={q} ({mult}x limit, lambda={lam:.1f}): ~{sec_bits:.2f} bits")


if __name__ == "__main__":
    main()
```

Observed output:

```text
Scenario 1 (10 RotateToFreshKey rotations on retained stateless key): actual_stateless_sigs=10, on-chain stateless_signatures_used=0, key_version=10, nonce=10
Scenario 2 (RotateFullKey with stateless_half_changed=False): result=Ok, actual_stateless_sigs=11, on-chain stateless_signatures_used=0
Scenario 3 (at exhausted budget 262144/262144): VerifyStatelessAction=Err(BudgetExhausted), RotateToFreshKey=Ok, RotateFullKey(unchanged)=Ok, final stateless_signatures_used=262144
Profile 128s-q18 FORS-C bound at q=262144 (1x limit, lambda=1.0): ~138.30 bits
Profile 128s-q18 FORS-C bound at q=1048576 (4x limit, lambda=4.0): ~131.59 bits
Profile 128s-q18 FORS-C bound at q=4194304 (16x limit, lambda=16.0): ~123.21 bits
Profile 128s-q18 FORS-C bound at q=16777216 (64x limit, lambda=64.0): ~113.78 bits
```
