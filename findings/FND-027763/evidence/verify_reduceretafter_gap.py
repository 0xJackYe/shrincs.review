#!/usr/bin/env python3
"""Clean-room finite-domain quantum-register verification for FND-027763.

Models the standard query-and-reprogramming experiment Repro_b^ret (b in {False, True})
over finite sets X1, X2, Y = Z/2Z, and E = {0}, and compares the two signature-to-Repro^ret
reductions corresponding to ReadsPadding.reduceRet (added calls before verification) and
ReadsPadding.reduceRetAfter (added calls after verification) in two concrete witnesses:

1. Domain-threshold witness (|X2| = s = 2, |X1| = 2, q = 1):
   - A makes 1 hash query reading H_b(x0, 1), 1 genuine signing call on d0 = 0 (leaving
     prev = [0] and 1 added call remaining), and outputs forgery second-component m = 1.
   - B.verify(1) makes 1 hash query at (x0, 1) (cancelling the first query when unchanged)
     and accepts iff the Y-register returns to 0.
   - Because |X2| = 2 = s (matching the exact cardinality threshold s <= |X2| of
     CompleteReads.lem_repro_reads_atMost), the unique fresh label outside prev = [0] is
     pad(1, [0], 0) = 1 = m, violating pad(m, prev, k) != m in reads_reduction_order and
     m not in padInputsR in RetReduction.OrderOn.
   - Exact expectation over all 2^(|X1|*|X2|) = 16 initial oracles H:
       retProb(False, reduceRet)      = 1.0
       retProb(True,  reduceRet)      = 0.75 = 1 - 1 / (2 * |X1|)
       retProb(False, reduceRetAfter) = 1.0
       retProb(True,  reduceRetAfter) = 1.0
     Thus reduceRet != reduceRetAfter in game True (0.75 != 1.0), so reads_reduction_order
     cannot transfer reads_reduction_bound to reduceRetAfter, even though reduceRetAfter
     has at most q + 1 = 2 pre-call queries on every path with 0 repeated call labels
     (KBound 0 [] (fun _ => 2)) and satisfies the lem_repro_reads bound
     |1.0 - 1.0| = 0 <= 2 * sqrt(s * (q + 1) / |X1|).

2. Non-local 1-query verification witness (|X2| = 3 >= s + 1, s = 2, |X1| = 2, q = 1):
   - A makes 1 hash query reading H_b(x0, 2), 1 genuine signing call on d0 = 0, and outputs
     forgery second-component m = 1.
   - Fresh padding avoiding both prev = [0] and m = 1 is forced on |X2| = {0, 1, 2} to pick
     pad(1, [0], 0) = 2 != m.
   - B.verify(1) makes 1 auxiliary hash query at (x0, 2) (violating VerifiesAt and StableOn,
     while still making <= 1 query).
   - Exact expectation over all 2^(2*3) = 64 initial oracles H:
       retProb(True, reduceRet)      = 0.75
       retProb(True, reduceRetAfter) = 1.0
     Again reduceRet != reduceRetAfter, yet reduceRetAfter directly satisfies KBound with
     per-call query bound q + 1 = 2 and zero repeated call inputs.

Authored clean-room using only the Python 3 standard library; zero CC-BY-4.0 Lean code copied.
"""

from fractions import Fraction
import itertools
import math


def all_oracles(points):
    """Yield every oracle H : points -> {0, 1} as a dict."""
    n = len(points)
    for bits in itertools.product((0, 1), repeat=n):
        yield dict(zip(points, bits))


def update_oracle(H, pt, val):
    H2 = dict(H)
    H2[pt] = val
    return H2


def run_witness_domain_threshold():
    """Witness 1: |X1| = 2, |X2| = s = 2, Y = {0, 1}, q = 1."""
    X1 = (0, 1)
    X2 = (0, 1)  # |X2| = 2 = s
    s = 2
    q = 1
    x0 = 0
    points = [(x1, x2) for x1 in X1 for x2 in X2]
    oracles = list(all_oracles(points))
    assert len(oracles) == 16

    # Unique fresh padding rule picking x not in prev (exists whenever len(prev) < s <= |X2|):
    def pad(_m, prev, _k):
        fresh = [x for x in X2 if x not in prev]
        assert len(fresh) >= 1
        return fresh[0]

    # When genuine call used d0 = 0 and forgery is m = 1, unique fresh x not in [0] is 1 == m:
    assert pad(1, [0], 0) == 1

    def ret_prob(game_b, added_after):
        total = Fraction(0, 1)
        max_k_before_call = 0
        for H0 in oracles:
            # Initial basis register: point = (x0, 1), y_reg = 0
            y_reg = 0
            queries_so_far = 0

            # Adversary A: 1 hash query at (x0, 1)
            y_reg ^= H0[(x0, 1)]
            queries_so_far += 1

            # Genuine signing call #1 on d0 = 0 (prev = [])
            prev = []
            assert 0 not in prev
            k1 = queries_so_far + prev.count(0)
            max_k_before_call = max(max_k_before_call, k1)

            call1_acc = Fraction(0, 1)
            for x1_1 in X1:
                for y1 in (0, 1):
                    H1 = update_oracle(H0, (x1_1, 0), y1) if game_b else H0
                    _ret1 = H1[(x1_1, 0)]
                    prev1 = [0]
                    # Forgery output: m = 1
                    m = 1

                    if not added_after:
                        # reduceRet: added call runs BEFORE verify(m)
                        d_pad = pad(m, prev1, 0)
                        assert d_pad not in prev1
                        k2 = queries_so_far + prev1.count(d_pad)
                        max_k_before_call = max(max_k_before_call, k2)

                        sub = Fraction(0, 1)
                        for x1_2 in X1:
                            for y2 in (0, 1):
                                H2 = update_oracle(H1, (x1_2, d_pad), y2) if game_b else H1
                                # verify(1): 1 hash query at (x0, 1), accept iff y_reg == 0
                                y_after = y_reg ^ H2[(x0, 1)]
                                accept = 1 if y_after == 0 else 0
                                sub += Fraction(accept, len(X1) * 2)
                        call1_acc += sub / (len(X1) * 2)
                    else:
                        # reduceRetAfter: verify(m) runs BEFORE added call
                        y_after = y_reg ^ H1[(x0, 1)]
                        q_after_verify = queries_so_far + 1
                        accept = 1 if y_after == 0 else 0

                        d_pad = pad(m, prev1, 0)
                        assert d_pad not in prev1
                        k2 = q_after_verify + prev1.count(d_pad)
                        max_k_before_call = max(max_k_before_call, k2)

                        sub = Fraction(0, 1)
                        for x1_2 in X1:
                            for y2 in (0, 1):
                                _H2 = update_oracle(H1, (x1_2, d_pad), y2) if game_b else H1
                                sub += Fraction(accept, len(X1) * 2)
                        call1_acc += sub / (len(X1) * 2)
            total += call1_acc
        return total / len(oracles), max_k_before_call

    p0_before, k_before = ret_prob(False, added_after=False)
    p1_before, _ = ret_prob(True, added_after=False)
    p0_after, k_after = ret_prob(False, added_after=True)
    p1_after, _ = ret_prob(True, added_after=True)

    assert p0_before == Fraction(1, 1), p0_before
    assert p1_before == Fraction(3, 4), p1_before  # 1 - 1 / (2 * |X1|)
    assert p0_after == Fraction(1, 1), p0_after
    assert p1_after == Fraction(1, 1), p1_after
    assert p1_before != p1_after
    assert k_before == q == 1
    assert k_after == q + 1 == 2

    bound_after = 2.0 * math.sqrt(s * (q + 1) / len(X1))
    assert abs(float(p0_after - p1_after)) <= bound_after
    print(
        f"[OK] Witness 1 (|X2| = s = 2): reduceRet probs=({p0_before}, {p1_before}) "
        f"!= reduceRetAfter probs=({p0_after}, {p1_after}); "
        f"reduceRetAfter max pre-call k={k_after} <= q+1={q+1}"
    )


def run_witness_nonlocal_verify():
    """Witness 2: |X1| = 2, |X2| = 3 >= s + 1 (s = 2), non-VerifiesAt 1-query verify."""
    X1 = (0, 1)
    X2 = (0, 1, 2)  # |X2| = 3 = s + 1
    s = 2
    q = 1
    x0 = 0
    points = [(x1, x2) for x1 in X1 for x2 in X2]
    oracles = list(all_oracles(points))
    assert len(oracles) == 64

    # Fresh padding rule satisfying exists_pad (pad not in prev AND pad != m):
    def pad(m, prev, _k):
        fresh = [x for x in X2 if x not in prev and x != m]
        assert len(fresh) == 1
        return fresh[0]

    assert pad(1, [0], 0) == 2

    def ret_prob(game_b, added_after):
        total = Fraction(0, 1)
        max_k_before_call = 0
        for H0 in oracles:
            y_reg = H0[(x0, 2)]  # 1 adversary query at (x0, 2)
            queries_so_far = 1
            max_k_before_call = max(max_k_before_call, queries_so_far)

            call1_acc = Fraction(0, 1)
            for x1_1 in X1:
                for y1 in (0, 1):
                    H1 = update_oracle(H0, (x1_1, 0), y1) if game_b else H0
                    prev1 = [0]
                    m = 1
                    d_pad = pad(m, prev1, 0)  # d_pad == 2 != m
                    assert d_pad not in prev1 and d_pad != m

                    if not added_after:
                        max_k_before_call = max(max_k_before_call, queries_so_far + prev1.count(d_pad))
                        sub = Fraction(0, 1)
                        for x1_2 in X1:
                            for y2 in (0, 1):
                                H2 = update_oracle(H1, (x1_2, d_pad), y2) if game_b else H1
                                # 1-query verify(1) reading auxiliary point (x0, 2) outside X1 x {1}
                                accept = 1 if (y_reg ^ H2[(x0, 2)]) == 0 else 0
                                sub += Fraction(accept, len(X1) * 2)
                        call1_acc += sub / (len(X1) * 2)
                    else:
                        accept = 1 if (y_reg ^ H1[(x0, 2)]) == 0 else 0
                        q_after_verify = queries_so_far + 1
                        max_k_before_call = max(max_k_before_call, q_after_verify + prev1.count(d_pad))
                        sub = Fraction(0, 1)
                        for x1_2 in X1:
                            for y2 in (0, 1):
                                _H2 = update_oracle(H1, (x1_2, d_pad), y2) if game_b else H1
                                sub += Fraction(accept, len(X1) * 2)
                        call1_acc += sub / (len(X1) * 2)
            total += call1_acc
        return total / len(oracles), max_k_before_call

    p1_before, _ = ret_prob(True, added_after=False)
    p0_after, k_after = ret_prob(False, added_after=True)
    p1_after, _ = ret_prob(True, added_after=True)

    assert p1_before == Fraction(3, 4), p1_before
    assert p0_after == Fraction(1, 1), p0_after
    assert p1_after == Fraction(1, 1), p1_after
    assert p1_before != p1_after
    assert k_after == q + 1 == 2
    assert s == 2
    print(
        f"[OK] Witness 2 (|X2| = s+1 = 3, non-VerifiesAt 1-query verify): "
        f"reduceRet game-1 prob={p1_before} != reduceRetAfter game-1 prob={p1_after}; "
        f"reduceRetAfter max pre-call k={k_after} <= q+1={q+1}"
    )


if __name__ == "__main__":
    run_witness_domain_threshold()
    run_witness_nonlocal_verify()
    print("ALL FND-027763 VERIFICATION CHECKS PASSED.")
