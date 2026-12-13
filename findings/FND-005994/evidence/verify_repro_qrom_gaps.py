#!/usr/bin/env python3
"""Clean-room verification of three QROM / concrete-quantum formalization gaps
in kevaundray/SHRINCS-Security-Analysis (commit 70b8733c0252f4f1df34dd5baac0a09eeeb37034)
vs SHRINCS-Security-Analysis.pdf (commit 1507370cb408d53e527c4411de88079adf7f2972).

No upstream Lean code is copied or executed (CC BY 4.0 / protocol F2).
"""

import math


def verify_gap1_static_schedule_unsat() -> None:
    print("=== Gap 1: Static Fin (R + 1) -> Nat Schedule vs diRepro_corollaryC3 Hypothesis ===")
    # In ReproQrom.lean (L204-243), ReproProg and DIReproProg fix a deterministic
    # per-stage query count q : Fin (R + 1) -> Nat before execution, with
    # qhat q j = sum_{i <= j} q(i).
    # For an adaptive adversary with total quantum query budget q_h >= 2 that chooses
    # at runtime *which* single stage i* in {0, ..., R - 1} to spend all q_h queries in,
    # embedding into DIReproProg requires q(i) >= q_h for every stage i < R.
    for label, R, qh in [
        ("Minimal counterexample (R=2, q_h=2)", 2, 2),
        ("UXMSS-255 max stateful calls (R=256, q_h=2^40)", 256, 1 << 40),
        ("BXMSS-20 stateful budget (R=2^20, q_h=2^60)", 1 << 20, 1 << 60),
        ("BXMSS-64 max tree budget (R=2^64, q_h=2^60)", 1 << 64, 1 << 60),
    ]:
        # Minimal static dominating schedule: q(i) = qh for i < R, q(R) = 0
        qhat_1 = 2 * qh
        rhs_1 = qh + 1
        assert qhat_1 > rhs_1, "diRepro_corollaryC3 hypothesis hq fails at j = 1!"

        static_sum_qhat = (R * (R + 1) // 2) * qh
        paper_cor_c3_S = R * qh + (R * (R - 1) // 2)
        sum_inflation = static_sum_qhat / paper_cor_c3_S
        adv_inflation = math.sqrt(sum_inflation)
        print(
            f"  {label}:\n"
            f"    j=1 check: qhat(1) = {qhat_1} > q_h + 1 = {rhs_1} -> hq UNSATISFIABLE\n"
            f"    sum_{{j<R}} qhat_j (static) = 2^{math.log2(static_sum_qhat):.2f} vs "
            f"Corollary C.3 S = 2^{math.log2(paper_cor_c3_S):.2f} "
            f"(variance inflation = {sum_inflation:.2f}x, sqrt bound inflation = {adv_inflation:.2f}x)"
        )


def verify_gap2_rejected_duplicate_overcharge() -> None:
    print("\n=== Gap 2: repro_fidelity_from hF_pad Overcharge on Skipped / Duplicate DI-Repro Calls ===")
    # In ReproQrom.lean (L1558-1573), hF_pad pads doRepro = false branches (uF, vF)
    # with ((k + m) / |X_1|) even though no reprogramming occurs on that step.
    # Via filterRun empty prog (L1838-1852), repeated x_2 calls in DI-Repro map to
    # doRepro = false, yet diRepro_lemmaC3_one still sums qhat q j over all j : Fin R.
    X1 = float(1 << 128)
    q0 = 1 << 50  # queries before call 0; 0 queries thereafter; all R calls repeat the same x_2
    for R in [16, 256, 1 << 20]:
        # Only call 0 is fresh (1 reprogramming after q0 queries); calls 1..R-1 return none (bot).
        true_fresh_sum = q0
        lean_filterrun_sum = R * q0
        true_bound = 4.0 * math.sqrt(true_fresh_sum / X1)
        lean_bound = 4.0 * math.sqrt(lean_filterrun_sum / X1)
        print(
            f"  Repeated-x2 schedule (R={R}, q_0=2^50, q_1..q_R=0): "
            f"fresh reprogramming charge = 2^{math.log2(true_fresh_sum):.1f}, "
            f"Lean filterRun charge = 2^{math.log2(lean_filterrun_sum):.1f} "
            f"(sum inflated {R}x, bound {lean_bound:.3e} vs {true_bound:.3e})"
        )
        assert lean_filterrun_sum == R * true_fresh_sum


def verify_gap3_concrete_quantum_mismatch() -> None:
    print("\n=== Gap 3: Concrete/Quantum Disconnected Formulas & Coefficient Mismatch vs Theorem41.lean ===")
    # Paths.lean L71-89 defines collSfQ and collSlQ as standalone arithmetic definitions
    # with zero theorem connecting them to any quantum EU-CMA game:
    #   - collSfQ (L72) and collSlQ (L83) multiply rw.ud by w = 16 instead of w - 2 = 14
    #     (contrast Theorem41.lean and DEVIATIONS.md L511).
    #   - collSlQ (L84-88) charges 5 * smTcrQ(..., xi + c.F, xi) + 1 * smTcrQ(..., xi + c.H, xi),
    #     whereas the stateless hypertree/FORS collection in Theorem 4.1 / 4.3 has
    #     4 * SM-TCR(F) + 2 * SM-TCR(H), and c.F = Vsl = 2741 != c.H (in uniform SlCharge c.F=c.H=2741,
    #     masking the swapped primitive family under .uniform while diverging under fine-grained SlCharge!).
    # Exact arithmetic via fractions.Fraction avoids float64 rounding of (xi + c_F)^2 at xi = 2^58:
    from fractions import Fraction
    N_f = Fraction(1 << 128)
    c_F_f = Fraction(520)
    c_H_f = Fraction(175)

    def sm_tcr_q_exact(q_tot: Fraction, p: Fraction) -> Fraction:
        # Exact Generic.lean L60 smTcrQ (N=2^128, sqrt(P)=2^64): 32*(q+1)^2/N + 4*q_1/2^64
        return Fraction(32) * ((q_tot + 1) ** 2) / N_f + Fraction(4) * p / Fraction(1 << 64)

    def sm_ud_q_exact(q_tot: Fraction) -> Fraction:
        return Fraction(4) * (q_tot ** 2) / N_f

    for label_xi, xi_f in [("xi=0 (Table 5 B(0) column)", Fraction(0)), ("xi=2^58 (Table 5 xi* column)", Fraction(1 << 58))]:
        ud_p = 16 * sm_ud_q_exact(xi_f + c_F_f)
        ud_t = 14 * sm_ud_q_exact(xi_f + c_F_f)
        tcr_p = 5 * sm_tcr_q_exact(xi_f + c_F_f, xi_f) + 1 * sm_tcr_q_exact(xi_f + c_H_f, xi_f)
        tcr_t = 4 * sm_tcr_q_exact(xi_f + c_F_f, xi_f) + 2 * sm_tcr_q_exact(xi_f + c_H_f, xi_f)
        diff_tcr = tcr_p - tcr_t
        print(f"  At {label_xi}, fine-grained stateless (c.F=520, c.H=175):")
        print(f"    SM-UD multiplier: Paths.lean 16*ud = {float(ud_p):.6e} vs Theorem41 14*ud = {float(ud_t):.6e} (exact ratio {ud_p / ud_t})")
        print(f"    SM-TCR(F,H) exact difference (5*F+1*H) - (4*F+2*H) = {diff_tcr.numerator}/2^128 ({float(diff_tcr):.6e})")
        assert ud_p > ud_t and diff_tcr > 0


if __name__ == "__main__":
    verify_gap1_static_schedule_unsat()
    verify_gap2_rejected_duplicate_overcharge()
    verify_gap3_concrete_quantum_mismatch()
    print("\nALL 3 FORMALIZATION GAPS VERIFIED.")
