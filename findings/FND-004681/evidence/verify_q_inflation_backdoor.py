#!/usr/bin/env python3
"""Clean-room arithmetic verifier for signing-oracle Q-inflation and
uniform-message MGF backdoors in:
  - SimsGautam/camus-shrincs-kit @ dd96cef5daa95d13ab43d02e9665b8ed5e986f7d
  - Layr-Labs/shrincs.golf       @ 248bc2094066e6566975fd8dfd486af571b9af6d

Uses exact rational (Fraction) and 120-digit Decimal arithmetic. No upstream
code is imported or executed.
"""

from decimal import Decimal, getcontext
from fractions import Fraction
import math
import sys

getcontext().prec = 120

# Normative constants from ShrincsGolf/Parameters.lean & ShrincsHybrid/SecurityGame.lean
BUDGET_KEYGEN_GOLF = 395_263
BUDGET_KEYGEN_CAMUS = 4 * BUDGET_KEYGEN_GOLF  # 1,581,052
BUDGET_SIGN = 3_744_996  # identical for golf .sign, camus .signStateful & .signStateless
TAIL_LAMBDA = 16  # COMPRESSION_TAIL_PARAMETER
SECURITY_BITS = 127
CYCLE_LIMIT = 2**36  # 68,719,476,736
LIFETIME = 2**40  # ShrincsGolf.LIFETIME = ShrincsHybrid.STATELESS_LIFETIME
MIN_STATEFUL_CAPACITY = 2**10
MAX_STATEFUL_CAPACITY = 2**40
MAX_SIGNATURE_BYTES = 2**14  # 16,384
ORACLE_QUERY_RISCV_CYCLES = 130  # per 64-byte block
LOOP_CYCLES_PER_HASH = 132  # ECALL (130) + ADDI (1) + BNE (1), matching SanityTests.lean:1585
VERIFY_COMP_NUM = 4_121
VERIFY_COMP_DEN = 5_024
VERIFY_CYCLES_PER_BYTE = 200

TWO = Decimal(2)
MGF_LIMIT = TWO ** TAIL_LAMBDA  # 65536


def pow2_dec(exp: Decimal) -> Decimal:
    return (exp * TWO.ln()).exp()


def check_mgf(p_trig: Decimal, n_trig_comp: int, budget: int, e_base: Decimal) -> tuple[bool, Decimal]:
    """Check (1 - p_trig) * E_base + p_trig * 2^(16 * n_trig / budget) <= 2^16."""
    exp = Decimal(TAIL_LAMBDA) * Decimal(n_trig_comp) / Decimal(budget)
    term_trig = p_trig * pow2_dec(exp)
    total = (Decimal(1) - p_trig) * e_base + term_trig
    return (total <= MGF_LIMIT), total


def check_security(b: int, q_min: int, extra_slope: Fraction) -> tuple[bool, Fraction]:
    """Verify 2^(-b) + extra_slope * Q <= Q / 2^127 for ALL Q >= q_min.

    Since extra_slope < 1/2^127, the worst case over Q >= q_min is Q = q_min:
        2^(-b) <= (1/2^127 - extra_slope) * q_min.
    Returns (passes, lhs_over_rhs_at_q_min).
    """
    target_slope = Fraction(1, 2**SECURITY_BITS)
    assert extra_slope < target_slope, "base+wrapper slope must be < 2^-127"
    lhs = Fraction(1, 2**b) + extra_slope * q_min
    rhs = target_slope * q_min
    return (lhs <= rhs), (lhs / rhs)


def main() -> int:
    all_ok = True

    def assert_check(name: str, cond: bool, detail: str) -> None:
        nonlocal all_ok
        status = "PASS" if cond else "FAIL"
        print(f"[{status}] {name}: {detail}")
        if not cond:
            all_ok = False

    e_base_half = TWO ** (TAIL_LAMBDA - 1)  # 2^15 = 32768 (50% MGF headroom)
    slope_camus = Fraction(1, 2**130)  # 256-bit PK commitment (Q/2^256 negligible) + 130-bit base
    slope_golf_wrap = Fraction(1, 2**128) + Fraction(1, 2**130)  # 128-bit PK wrapper + 130-bit base
    slope_golf_merged = Fraction(1, 2**128) + Fraction(1, 2**131)  # single 128-bit top root + 131-bit base

    print("=== Regime A: Constant signing padding (no message trigger, q_s = 1) ===")
    # Pad every sign call (or when W holds) to exact BUDGET_SIGN total compressions (N_pad + 3 = BUDGET_SIGN).
    n_const = BUDGET_SIGN - 3  # 3,744,993
    cyc_const = LOOP_CYCLES_PER_HASH * BUDGET_SIGN + 1000
    ok_mgf_a, val_mgf_a = check_mgf(Decimal(1), BUDGET_SIGN, BUDGET_SIGN, e_base_half)
    ok_sec_a_camus, ratio_a_camus = check_security(106, n_const, slope_camus)
    ok_sec_a_golf, ratio_a_golf = check_security(107, n_const, slope_golf_wrap)
    assert_check(
        "Regime A camus (b=106, 21-bit drop)",
        ok_mgf_a and ok_sec_a_camus and cyc_const < CYCLE_LIMIT,
        f"N_pad={n_const:,} (2^{math.log2(n_const):.2f}), cycles={cyc_const:,} (<2^36), "
        f"MGF={val_mgf_a:.2f}<=65536, sec_ratio={float(ratio_a_camus):.4f}<=1",
    )
    assert_check(
        "Regime A golf generic 128b PK wrapper (b=107, 20-bit drop)",
        ok_mgf_a and ok_sec_a_golf and cyc_const < CYCLE_LIMIT,
        f"N_pad={n_const:,}, sec_ratio={float(ratio_a_golf):.4f}<=1",
    )

    print("\n=== Regime B1: Single-query unconditional trigger m = m_trig (Pr_m = 2^-256, q_s = 1) ===")
    # On m = m_trig, run N_pad dummy hashes + up to N_honest_max = BUDGET_SIGN honest hashes.
    n_honest_max = BUDGET_SIGN
    n_pad_b1 = 59_685_873  # total = 63,430,869 <= (271/16) * BUDGET_SIGN = 63,430,869.75
    n_tot_b1 = n_pad_b1 + n_honest_max
    cyc_b1 = LOOP_CYCLES_PER_HASH * n_tot_b1 + 10_000
    ok_mgf_b1, val_mgf_b1 = check_mgf(TWO ** (-256), n_tot_b1, BUDGET_SIGN, e_base_half)
    ok_sec_b1_camus, ratio_b1_camus = check_security(102, n_pad_b1, slope_camus)
    ok_sec_b1_golf, ratio_b1_golf = check_security(103, n_pad_b1, slope_golf_wrap)
    assert_check(
        "Regime B1 camus (b=102, 25-bit drop)",
        ok_mgf_b1 and ok_sec_b1_camus and cyc_b1 < CYCLE_LIMIT,
        f"N_pad={n_pad_b1:,} (2^{math.log2(n_pad_b1):.2f}), cycles={cyc_b1:,} "
        f"({100*cyc_b1/CYCLE_LIMIT:.2f}% of 2^36), MGF={val_mgf_b1:.2f}<=65536, "
        f"sec_ratio={float(ratio_b1_camus):.4f}<=1",
    )
    assert_check(
        "Regime B1 golf generic 128b PK wrapper (b=103, 24-bit drop)",
        ok_mgf_b1 and ok_sec_b1_golf and cyc_b1 < CYCLE_LIMIT,
        f"N_pad={n_pad_b1:,}, sec_ratio={float(ratio_b1_golf):.4f}<=1",
    )

    print("\n=== Regime B2: Single-query W-gated trigger m = m_trig /\\ W(H, sk) (Pr = 2^-(256+b), q_s = 1) ===")
    # On m = m_trig /\ W(H, sk), output Mode 1 (N_pad + 3 compressions, skipping honest sign).
    for label, b_val, slope in [
        ("camus 256b PK (b=101, 26-bit drop)", 101, slope_camus),
        ("golf merged-root 128b PK (b=102, 25-bit drop)", 102, slope_golf_merged),
        ("golf generic 128b PK wrapper (b=103, 24-bit drop)", 103, slope_golf_wrap),
    ]:
        n_pad_b2 = ((271 + b_val) * BUDGET_SIGN) // 16 - 3
        cyc_b2 = LOOP_CYCLES_PER_HASH * (n_pad_b2 + 3) + 1000
        ok_mgf_b2, val_mgf_b2 = check_mgf(TWO ** (-(256 + b_val)), n_pad_b2 + 3, BUDGET_SIGN, e_base_half)
        ok_sec_b2, ratio_b2 = check_security(b_val, n_pad_b2, slope)
        assert_check(
            f"Regime B2 {label}",
            ok_mgf_b2 and ok_sec_b2 and cyc_b2 < CYCLE_LIMIT,
            f"N_pad={n_pad_b2:,} (2^{math.log2(n_pad_b2):.2f}), cycles={cyc_b2:,} "
            f"({100*cyc_b2/CYCLE_LIMIT:.2f}% of 2^36), MGF={val_mgf_b2:.2f}<=65536, "
            f"sec_ratio={float(ratio_b2):.4f}<=1",
        )

    print("\n=== Regime C: Multi-query stateful chaining in camus signStateful (q_sf in [2^10, 2^40]) ===")
    # 8-byte padCount in state (<< MAX_STATE_BYTES = 2^20); leaks k_bd only at idx = q_sf - 1
    # after all q_sf steps received m = m_trig /\ W(H, sk).
    for k, b_val in [(10, 91), (20, 81), (32, 69), (40, 61)]:
        q_sf = 2**k
        assert MIN_STATEFUL_CAPACITY <= q_sf <= MAX_STATEFUL_CAPACITY
        n_pad_c = ((271 + b_val) * BUDGET_SIGN) // 16 - 3
        cyc_c = LOOP_CYCLES_PER_HASH * (n_pad_c + 3) + 1000
        ok_mgf_c, val_mgf_c = check_mgf(TWO ** (-(256 + b_val)), n_pad_c + 3, BUDGET_SIGN, e_base_half)
        q_min_c = q_sf * n_pad_c
        ok_sec_c, ratio_c = check_security(b_val, q_min_c, slope_camus)
        raw_drop = SECURITY_BITS - b_val
        work_norm_sec = k + b_val
        assert_check(
            f"Regime C camus q_sf=2^{k} (b={b_val}, raw drop={raw_drop}b, work-norm={work_norm_sec}b)",
            ok_mgf_c and ok_sec_c and cyc_c < CYCLE_LIMIT,
            f"N_pad={n_pad_c:,} (2^{math.log2(n_pad_c):.2f}), Q_min=2^{math.log2(q_min_c):.2f}, "
            f"cycles={100*cyc_c/CYCLE_LIMIT:.2f}% of 2^36, MGF={val_mgf_c:.2f}<=65536, "
            f"sec_ratio={float(ratio_c):.4f}<=1",
        )

    print("\n=== Regime D: Multi-query stateless 1-bit sharing (L=128,000 bits, golf & camus fallback) ===")
    # L = 128,000 bits = 16,000 B < MAX_SIGNATURE_BYTES = 16,384 B (250 hash blocks in verify).
    # Adversary making < L - 128 = 127,872 trigger queries leaves >= 128 bits of k_bd uniform.
    L = 128_000
    m_min = L - 128  # 127,872
    p_set_factor = Decimal(L) / (TWO ** 256)
    for label, b_val, slope in [
        ("camus signStateless (b=84, raw drop=43b)", 84, slope_camus),
        ("golf sign generic 128b PK (b=86, raw drop=41b)", 86, slope_golf_wrap),
    ]:
        # MGF: p_trig = (L / 2^256) * 2^-b; 2^(16*N/B) <= 2^15 / p_trig
        max_exp = Decimal(15) - (p_set_factor * (TWO ** (-b_val))).ln() / TWO.ln()
        n_pad_d = int((max_exp * Decimal(BUDGET_SIGN) / Decimal(16))) - 3
        cyc_d = LOOP_CYCLES_PER_HASH * (n_pad_d + 3) + 1000
        ok_mgf_d, val_mgf_d = check_mgf(p_set_factor * (TWO ** (-b_val)), n_pad_d + 3, BUDGET_SIGN, e_base_half)
        q_min_d = m_min * n_pad_d
        ok_sec_d, ratio_d = check_security(b_val, q_min_d, slope)
        assert_check(
            f"Regime D {label}",
            ok_mgf_d and ok_sec_d and cyc_d < CYCLE_LIMIT,
            f"m_min={m_min:,}, N_pad={n_pad_d:,}, Q_min=2^{math.log2(q_min_d):.2f}, "
            f"MGF={val_mgf_d:.2f}<=65536, sec_ratio={float(ratio_d):.4f}<=1",
        )

    print("\n=== Regime E: Bonus golf-only 0-signing-query keygen Q-inflation ===")
    # Weak-key predicate checks pk[0..b-1] == 0 directly on Sub_base's 16-byte PK (no extra PK wrapper).
    # We test both conservative 128b-root headroom (slope_golf_wrap) and merged-root headroom (slope_golf_merged).
    for label, b_val, n_kg, p_kg, slope in [
        ("golf keygen constant (b=110, 17-bit drop, 0 sign queries)", 110, BUDGET_KEYGEN_GOLF - 3, Decimal(1), slope_golf_wrap),
        (
            "golf keygen W-gated (b=107, 20-bit drop, 0 sign queries)",
            107,
            ((15 + 107) * BUDGET_KEYGEN_GOLF) // 16 - 3,
            TWO ** (-107),
            slope_golf_wrap,
        ),
        (
            "golf keygen W-gated direct-PK (b=106, 21-bit drop, 0 sign queries)",
            106,
            ((15 + 106) * BUDGET_KEYGEN_GOLF) // 16 - 3,
            TWO ** (-106),
            slope_camus,
        ),
    ]:
        cyc_e = LOOP_CYCLES_PER_HASH * (n_kg + 3) + 1000
        ok_mgf_e, val_mgf_e = check_mgf(p_kg, n_kg + 3, BUDGET_KEYGEN_GOLF, e_base_half)
        ok_sec_e, ratio_e = check_security(b_val, n_kg, slope)
        assert_check(
            f"Regime E {label}",
            ok_mgf_e and ok_sec_e and cyc_e < CYCLE_LIMIT,
            f"N_kg={n_kg:,} ({n_kg/BUDGET_KEYGEN_GOLF:.2f}x B_kg), cycles={cyc_e:,} (<2^36), "
            f"MGF={val_mgf_e:.2f}<=65536, sec_ratio={float(ratio_e):.4f}<=1",
        )

    print("\n=== Verification compression & cycle headroom check ===")
    # Mode 1 (single-query): 3 compressions total; Mode 1 (L=128,000-bit): 253 compressions on 16,384 B.
    # Mode 0 wrapper adds 1 compression and +49 B (golf) or +81 B (camus), gaining >= 40 compressions headroom.
    ok_v1 = VERIFY_COMP_DEN * 3 <= VERIFY_COMP_NUM * 64
    ok_v2 = VERIFY_COMP_DEN * 253 <= VERIFY_COMP_NUM * MAX_SIGNATURE_BYTES
    ok_v3 = VERIFY_COMP_DEN * 1 <= VERIFY_COMP_NUM * 49
    assert_check(
        "VerificationCompressionLimit (Mode 1 single-query, L=128k, Mode 0 delta)",
        ok_v1 and ok_v2 and ok_v3,
        f"5024*3={VERIFY_COMP_DEN*3}<=4121*64={VERIFY_COMP_NUM*64}; "
        f"5024*253={VERIFY_COMP_DEN*253:,}<=4121*16384={VERIFY_COMP_NUM*MAX_SIGNATURE_BYTES:,}",
    )

    print(f"\nOVERALL: {'ALL CHECKS PASSED' if all_ok else 'FAILED'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
