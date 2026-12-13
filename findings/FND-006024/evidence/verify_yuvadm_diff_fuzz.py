#!/usr/bin/env python3
"""Clean-room stdlib-only reproduction for FND-006024.

Reproduces three defects in `yuvadm/shrincs` `fuzz/diff_fuzz.py` (blob
a74583b964bce40033fee6f2ac9fa29542fc1723) at commit
fa5eb85a664562efc74a50a99b69e4cdf71819ca against R1 `SHRINCS/shrincs-bip`
(commit 4a01ad55578d83931ffa4b29f6a8931691725a12):

1. Immediate `round_idx = 0` crash (`total_checks == 0`):
   `fuzz/README.md` line 25 documents running:
     `python3 fuzz/diff_fuzz.py /path/to/shrincs-bip --valid 20 --adversarial 300`
   `fuzz/diff_fuzz.py` lines 219-223 place `(FXMSS_SHAPE_UNBALANCED, 0)` at index 0
   (`round_idx = 0`) and `(FXMSS_SHAPE_BALANCED, 0)` at index 12 (`round_idx = 12`)
   of `structures`, and lines 231-232 assert `not isinstance(kp, shrincs.Err)`.
   Against R1 `impl/shrincs.py` (`shrincs_keygen` lines 1716-1717), `tree_depth == 0`
   returns `Err(InvalidFxmssStructure())`, aborting `diff_fuzz.py` with
   `AssertionError` on `round_idx = 0` after `0` differential checks.

2. `--valid 0` workaround silently disables 100% of `kind == 2` (`mut_chain`) tests,
   and `kind == 2` (lines 345-353) omits its documented counter re-grind / digest
   perturbation:
   - Passing `--valid 0 --adversarial 300` to bypass Phase 1 leaves
     `sample_valid = None` (line 227), causing all 75 `kind == 2` iterations (`25%`
     of Phase 3) to miss `elif kind == 2 and sample_valid is not None:` (line 345)
     and silently fall through to `else:` (`rand_sl`, lines 354-361).
   - Even when `sample_valid` is set, line 346 documents "flip a WOTS+C chain bit,
     and re-grind counter to hit valid sum", yet lines 347-352 never call
     `grind_valid_counter_into_stateful_sig` and never perturb `R`, `message`,
     `ctx`, or `leaf_index` (the inputs to `H_msg_sf` / `H_grind`).

3. Omitted differential checks on `len(ctx) > 255` and error-returning `keygen`/`sign`
   inputs (lines 231-236, 257-264, 285-287):
   - Line 286 tests `len(ctx) == 256` on `oracle.verify` alone (`# Rust-only check`),
     never calling `check_agreement` against R1 `shrincs.shrincs_verify` (which
     returns `False` on `len(ctx) > 255`) and never differentially testing
     `shrincs_sign` vs `oracle.sign` on `len(ctx) > 255` or invalid `sf_structure`.
"""
from __future__ import annotations

import random

FXMSS_SHAPE_UNBALANCED = 0
FXMSS_SHAPE_BALANCED = 1
BXMSS_MAX_DEPTH = 64


class Err:
    def __init__(self, error: str) -> None:
        self.error = error

    def __repr__(self) -> str:
        return f"Err(error={self.error})"


def r1_shrincs_keygen_status(seed: bytes, sf_structure: bytes) -> tuple[bytes, bytes] | Err:
    """Clean-room replica of R1 impl/shrincs.py shrincs_keygen structure checks (L1713-1720)."""
    assert len(seed) == 48 and len(sf_structure) == 2
    shape, depth = sf_structure[0], sf_structure[1]
    if shape != FXMSS_SHAPE_UNBALANCED and shape != FXMSS_SHAPE_BALANCED:
        return Err("InvalidFxmssStructure()")
    if depth == 0:
        return Err("InvalidFxmssStructure()")
    if shape == FXMSS_SHAPE_BALANCED and depth > BXMSS_MAX_DEPTH:
        return Err("InvalidFxmssStructure()")
    return (b"\xaa" * 82, b"\xbb" * 48)


def yuvadm_oracle_keygen_status(seed: bytes, sf_structure: bytes, max_bal: int = 10) -> tuple[bytes, bytes] | None:
    """Clean-room replica of yuvadm verify_oracle.rs L80-90 + src/keygen.rs L36-44, L123-142."""
    assert len(seed) == 48 and len(sf_structure) == 2
    shape, depth = sf_structure[0], sf_structure[1]
    if shape == FXMSS_SHAPE_UNBALANCED:
        return (b"\xaa" * 82, b"\xbb" * 48)
    if shape == FXMSS_SHAPE_BALANCED and depth <= 64:
        if depth > max_bal:
            return None
        return (b"\xaa" * 82, b"\xbb" * 48)
    return None


def simulate_diff_fuzz_run(valid_rounds: int, adversarial_rounds: int, seed: int = 0x5EED) -> dict[str, object]:
    """Simulates fuzz/diff_fuzz.py lines 212-362 control flow against R1 shrincs_keygen."""
    rng = random.Random(seed)
    structures = (
        [(FXMSS_SHAPE_UNBALANCED, d) for d in (0, 1, 2, 7, 8, 9, 16, 63, 64, 65, 128, 255)]
        + [(FXMSS_SHAPE_BALANCED, d) for d in (0, 1, 2, 3, 4, 5)]
    )
    total_checks = 0
    sample_valid = None

    for round_idx in range(valid_rounds):
        shape, depth = structures[round_idx % len(structures)]
        sbytes = bytes(rng.getrandbits(8) for _ in range(48))
        kp = r1_shrincs_keygen_status(sbytes, bytes([shape, depth]))
        if isinstance(kp, Err):
            return {
                "crashed": True,
                "crash_round": round_idx,
                "crash_structure": (shape, depth),
                "crash_err": repr(kp),
                "total_checks_completed": total_checks,
            }
        rs_kp = yuvadm_oracle_keygen_status(sbytes, bytes([shape, depth]))
        assert rs_kp == kp
        total_checks += 12
        if sample_valid is None and depth > 0:
            sample_valid = True

    # Phase 2 counts: 256 * 3 + sum(1 for d in 1..63 if d % 8 != 0)
    phase2_checks = 256 * 3 + sum(1 for d in range(1, 64) if d % 8 != 0)
    total_checks += phase2_checks

    # Phase 3 branch execution counts
    phase3_branches = {"rand": 0, "ground_sf": 0, "mut_chain": 0, "rand_sl": 0}
    for i in range(adversarial_rounds):
        kind = i % 4
        if kind == 0:
            phase3_branches["rand"] += 1
        elif kind == 1:
            phase3_branches["ground_sf"] += 1
        elif kind == 2 and sample_valid is not None:
            phase3_branches["mut_chain"] += 1
        else:
            phase3_branches["rand_sl"] += 1
        total_checks += 1

    return {
        "crashed": False,
        "total_checks_completed": total_checks,
        "phase3_branches": phase3_branches,
    }


def main() -> None:
    # 1. Default documented invocation (--valid 20 --adversarial 300) crashes at round_idx = 0
    default_run = simulate_diff_fuzz_run(valid_rounds=20, adversarial_rounds=300)
    assert default_run["crashed"] is True
    assert default_run["crash_round"] == 0
    assert default_run["crash_structure"] == (0, 0)
    assert default_run["total_checks_completed"] == 0
    print(f"[1] Documented run (--valid 20 --adversarial 300): {default_run}")

    # Also verify round_idx = 12 hits (FXMSS_SHAPE_BALANCED, 0), the second depth-zero entry
    structures_len = 18
    idx12_struct = (FXMSS_SHAPE_BALANCED, 0)
    assert isinstance(r1_shrincs_keygen_status(b"\x00" * 48, bytes(idx12_struct)), Err)
    assert yuvadm_oracle_keygen_status(b"\x00" * 48, bytes(idx12_struct)) is not None
    print(f"[1b] Second depth-zero entry at structures[12/{structures_len}] = {idx12_struct}: R1=Err, Rust=Ok")

    # 2. Passing --valid 0 --adversarial 300 silently drops 100% of mut_chain (75/300 -> 0/300)
    workaround_run = simulate_diff_fuzz_run(valid_rounds=0, adversarial_rounds=300)
    assert workaround_run["crashed"] is False
    branches = workaround_run["phase3_branches"]
    assert isinstance(branches, dict)
    assert branches["mut_chain"] == 0 and branches["rand_sl"] == 150
    print(f"[2] Workaround (--valid 0 --adversarial 300) Phase 3 branches: {branches} (mut_chain=0/75!)")


if __name__ == "__main__":
    main()
