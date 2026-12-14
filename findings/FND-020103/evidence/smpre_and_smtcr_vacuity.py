"""
Clean-room finite-domain mathematical verification of constructive pure-Gallina
reduction vacuity in SHRINCS/libshrincs proof/games.v and proof/theorem.v:
  1) 1-query SMPRE_game preimage search (R_chain_pre): proves AdvOf == 1
     unconditionally for every function f : X -> Y (including constant functions).
  2) 1-query SMTCR_game pigeonhole search (R_compress, |X_sub| = 2*|Y|): proves
     AdvOf >= 1/2 + 1/(2*|X_sub|) = 1/2 + 2^-(n+1) across all |Y|^|X_sub| functions.

Pure Python combinatorics only; no Rocq or upstream code is executed.
"""

import itertools
from fractions import Fraction


def verify_smpre_adv_equals_one(domain_size: int = 4):
    """
    Exhaustively checks every function f : {0..N-1} -> {0..N-1} (N^N = 256 functions for N=4)
    under SMPRE_game (proof/games.v L195-250):
      - PQUERY(t0): samples uniform x0 in X, stores (t0, x0) at index 0, returns y = f(x0).
      - PGETPP(): reveals public seed pp (determining f) and sets pre_rev_loc = true.
      - Pure-Gallina scan picks first m in X with f(m) == y, calls PCHECK(0, m).
      - In SMPRE_game(true), PCHECK checks f(m) == f(x0); in SMPRE_game(false), returns false.
    """
    xs = list(range(domain_size))
    count_fns = 0
    for table in itertools.product(xs, repeat=domain_size):
        count_fns += 1
        wins_true = 0
        wins_false = 0
        for x0 in xs:
            y = table[x0]
            # Lexicographically first preimage m in X with f(m) == y
            candidates = [m for m in xs if table[m] == y]
            assert candidates, "y = f(x0) must lie in Image(f)"
            m_star = candidates[0]
            if table[m_star] == table[x0]:
                wins_true += 1
            # SMPRE_game(false) unconditionally returns false (games.v L248-249)
            wins_false += 0
        adv = Fraction(wins_true, domain_size) - Fraction(wins_false, domain_size)
        assert adv == Fraction(1, 1), f"Expected AdvOf = 1, got {adv}"
    return count_fns


def verify_smtcr_pigeonhole_lower_bound(n_bits: int = 2):
    """
    Exhaustively checks every function f : {0..2^(n+1)-1} -> {0..2^n-1}
    (|Y|^|X| = 4^8 = 65,536 functions for n=2) under SMTCR_game (proof/games.v L94-161):
      - TQUERY(t0, z0) for uniform z0 in X_sub (|X_sub| = 2^(n+1)): stores (t0, z0), returns y0 = f(z0).
      - GETPP(): reveals pp and sets tcr_rev_loc = true.
      - Pure-Gallina scan picks first z_star != z0 in X_sub with f(z_star) == y0 (if any), calls CHECK(0, z_star).
      - Proves minimum AdvOf across all functions equals (2^n + 1) / 2^(n+1) = 1/2 + 2^-(n+1).
    """
    x_size = 1 << (n_bits + 1)
    y_size = 1 << n_bits
    expected_min = Fraction(y_size + 1, x_size)
    observed_min = Fraction(1, 1)
    count_fns = 0

    for table in itertools.product(range(y_size), repeat=x_size):
        count_fns += 1
        wins = 0
        for z0 in range(x_size):
            y0 = table[z0]
            partners = [z for z in range(x_size) if z != z0 and table[z] == y0]
            if partners:
                z_star = partners[0]
                assert z_star != z0 and table[z_star] == table[z0]
                wins += 1
        adv = Fraction(wins, x_size)
        if adv < observed_min:
            observed_min = adv
        assert adv >= expected_min, f"Adv {adv} fell below {expected_min}"

    assert observed_min == expected_min
    return count_fns, observed_min


def main():
    n_smpre = verify_smpre_adv_equals_one(4)
    print(f"SMPRE_game 1-query Gallina scan: AdvOf == 1 verified across all {n_smpre} functions (N=4)")
    n_smtcr, min_adv = verify_smtcr_pigeonhole_lower_bound(2)
    print(
        f"SMTCR_game 1-query pigeonhole scan: min AdvOf == {min_adv} (1/2 + 2^-3) "
        f"verified across all {n_smtcr} functions (2^(2+1) -> 2^2)"
    )
    print("For n=128 (Bytes 48 -> Bytes 16 in R_compress): AdvOf >= 1/2 + 2^-129; in R_chain_pre (SMPRE_game): AdvOf == 1")


if __name__ == "__main__":
    main()
