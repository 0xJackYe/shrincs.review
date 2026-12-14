#!/usr/bin/env python3
"""Clean-room algebraic & simulation verifier for Claim 4.4 of
SHRINCS-Security-Analysis.pdf (PIN-R1-sa, Section 4.7, p. 56; Algorithm 7, p. 125).

Checks:
  1. Exact hybrid definition H_gamma (p. 56) for gamma in {0, ..., w-2} (w = 16).
  2. Algorithm 7 (p. 125) & Lean Claim44.lean (selUD, B3_real):
     - Queries SM-UD at hash address `gamma` for chains with `gamma < a - 1`.
     - b = 0 (real: F(pk, ADRS^gamma, u)) reproduces H_gamma identically.
     - b = 1 (ideal: uniform u') reproduces H_{gamma+1} identically.
     - Challenge tweaks {gamma} are strictly disjoint from collection tweaks
       {gamma+1, ..., w-1} for all gamma in {0, ..., w-3}.
  3. Literal prose of Claim 4.4 proof (p. 56):
     - World mapping is reversed: uniform (b=1) produces H_{gamma+1}, not H_gamma.
     - Hash address `gamma + 1` evaluates the wrong tweak for every gamma < a - 1
       and collides with Algorithm 7's collection-oracle tweaks on every active pair
       (including boundary gamma = w - 3 = 13, a = 15 colliding with line 18 at a - 1 = 14).
"""

import hashlib

W = 16  # Winternitz parameter w = 16 (w - 2 = 14, w - 3 = 13)


def F(pk_seed: bytes, chain_i: int, hash_addr: int, x: bytes) -> bytes:
    """Domain-separated tweakable hash F(pk_seed, ADRS(chain_i, hash_addr), x)."""
    return hashlib.sha256(pk_seed + bytes([chain_i, hash_addr]) + x).digest()[:16]


def chain_c(start: int, steps: int, x: bytes, chain_i: int, pk_seed: bytes) -> tuple[bytes, list[int]]:
    """Chaining function c_{start, steps} returning (output, list of hash addresses queried)."""
    val = x
    tweaks: list[int] = []
    if steps <= 0:
        return val, tweaks
    for k in range(steps):
        addr = start + k
        tweaks.append(addr)
        val = F(pk_seed, chain_i, addr, val)
    return val, tweaks


def hybrid_phi(gamma: int, a: int, u: bytes, chain_i: int, pk_seed: bytes) -> bytes:
    """Definition of H_gamma (p. 56): phi = c_{gamma, a - 1 - gamma}(u) for a >= 1."""
    assert 1 <= a <= W - 1
    out, _ = chain_c(gamma, a - 1 - gamma, u, chain_i, pk_seed)
    return out


def alg7_reduction(gamma: int, a: int, u: bytes, b: int, chain_i: int, pk_seed: bytes, query_pos: int) -> tuple[bytes, set[int], set[int]]:
    """Run Algorithm 7 for one chain (a >= 1, gamma < a - 1) using SM-UD query at `query_pos`.
    Returns (phi, challenge_tweaks, collection_tweaks_for_phi_and_sigma_and_pk).
    """
    assert gamma < a - 1
    challenge_tweaks = {query_pos}
    if b == 0:
        psi = F(pk_seed, chain_i, query_pos, u)
    else:
        psi = u

    # Alg. 7 line 14: phi <- c_{gamma+1, a - 1 - (gamma + 1)}(psi) via collection oracle Th_lambda
    phi, t_phi = chain_c(gamma + 1, a - 1 - (gamma + 1), psi, chain_i, pk_seed)
    # Alg. 7 line 18: sigma <- c_{a - 1, 1}(phi) via Th_lambda
    sigma, t_sigma = chain_c(a - 1, 1, phi, chain_i, pk_seed)
    # Alg. 7 line 20: pk <- c_{a, w - 1 - a}(sigma) via Th_lambda
    _, t_pk = chain_c(a, W - 1 - a, sigma, chain_i, pk_seed)

    collection_tweaks = set(t_phi) | set(t_sigma) | set(t_pk)
    return phi, challenge_tweaks, collection_tweaks


def main() -> None:
    pk_seed = b"\x11" * 16
    u = b"\x22" * 16
    chain_i = 0

    alg7_checked = 0
    prose_tweak_mismatches = 0
    prose_collisions = []

    for gamma in range(0, W - 2):  # transitions gamma -> gamma + 1, gamma in 0..13
        for a in range(gamma + 2, W):  # chains with a - 1 > gamma
            h_gamma = hybrid_phi(gamma, a, u, chain_i, pk_seed)
            h_gamma_plus_1 = hybrid_phi(gamma + 1, a, u, chain_i, pk_seed)

            # 1. Verify Algorithm 7 / Claim44.lean (query_pos = gamma)
            phi_b0, ch_alg7, col_alg7 = alg7_reduction(gamma, a, u, b=0, chain_i=chain_i, pk_seed=pk_seed, query_pos=gamma)
            phi_b1, _, _ = alg7_reduction(gamma, a, u, b=1, chain_i=chain_i, pk_seed=pk_seed, query_pos=gamma)
            assert phi_b0 == h_gamma
            assert phi_b1 == h_gamma_plus_1
            assert ch_alg7.isdisjoint(col_alg7)
            alg7_checked += 1

            # 2. Verify literal p. 56 prose errors (query_pos = gamma + 1, reversed worlds)
            phi_prose_b0, ch_prose, col_prose = alg7_reduction(gamma, a, u, b=0, chain_i=chain_i, pk_seed=pk_seed, query_pos=gamma + 1)
            phi_prose_b1, _, _ = alg7_reduction(gamma, a, u, b=1, chain_i=chain_i, pk_seed=pk_seed, query_pos=gamma + 1)

            assert phi_prose_b1 == h_gamma_plus_1
            assert phi_prose_b1 != h_gamma
            assert phi_prose_b0 != h_gamma
            assert phi_prose_b0 != h_gamma_plus_1
            prose_tweak_mismatches += 1

            overlap = ch_prose & col_prose
            if overlap:
                prose_collisions.append((gamma, a, sorted(overlap)))

    print(f"Algorithm 7 (query at gamma, b=0->H_gamma, b=1->H_{{gamma+1}}): {alg7_checked} (gamma, a) pairs verified, 0 tweak overlaps.")
    print(f"Literal p. 56 prose (query at gamma+1, swapped worlds):        {prose_tweak_mismatches}/{alg7_checked} pairs disagree with H_gamma AND H_{{gamma+1}}.")
    print(f"Literal p. 56 prose challenge/collection tweak collisions:     {len(prose_collisions)}/{alg7_checked} pairs collide!")
    print("Boundary example (gamma=w-3=13, a=w-1=15): challenge tweak=14, collection tweak at Alg 7 L18 (a-1)=14 -> COLLISION")
    assert len(prose_collisions) == alg7_checked
    assert (13, 15, [14]) in prose_collisions
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
