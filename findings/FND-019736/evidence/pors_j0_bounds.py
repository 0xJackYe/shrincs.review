"""
Analytical dynamic-programming and combinatorial invariant verification for
Family B SHRINCS stateless PORS+FP tree_address = 0 pooling, leaf J = 0 root
coincidence, Octopus sibling reconstruction, and PreparedStatelessKey storage.

Standard library arithmetic and combinatorics only; no upstream code is run
and no signature payloads are constructed.
"""

import math
import random
from functools import lru_cache


def exact_octopus_dp(t_leaves: int, k_indices: int, m_max: int):
    """
    Exact arbitrary-precision tree dynamic programming over all C(T, k) subsets
    of a left-filled binary Merkle tree of T leaves:
      - p_full: fraction of k-subsets whose full-tree Octopus authentication
        set has size <= m_max across all levels 0..B-1.
      - p_stop: fraction of k-subsets accepted by the premature-stop Octopus
        loop (`i_list.len() == 1 && i_list[0].idx == 0` in shrincs-c,
        shrincs-cpp, and shrincs-rs), partitioned by stopping height H.
    """
    b_height = (t_leaves - 1).bit_length()

    @lru_cache(None)
    def dp_by_shape(h: int, cap: int, is_leftmost: bool):
        if h == 0:
            return {(1, 0): 1}, {}
        if h == 1:
            if cap == 1:
                return {(1, 0): 1}, {}
            assert cap == 2
            full = {(1, 1): 2}
            stops = {}
            if k_indices >= 2:
                full[(2, 0)] = 1
                if k_indices == 2 and is_leftmost:
                    stops[(1, 0)] = 1
            return full, stops

        slots_half = 1 << (h - 2)
        extra = cap - (1 << (h - 1))
        extra_left = min(max(extra, 0), slots_half)
        extra_right = max(extra - slots_half, 0)
        cap_left = slots_half + extra_left
        cap_right = slots_half + extra_right

        left, stops_left = dp_by_shape(h - 1, cap_left, is_leftmost)
        right, _ = dp_by_shape(h - 1, cap_right, False)

        out = {}
        stops = dict(stops_left)

        for (k_l, a_l), cnt_l in left.items():
            out[(k_l, a_l + 1)] = out.get((k_l, a_l + 1), 0) + cnt_l
        for (k_r, a_r), cnt_r in right.items():
            out[(k_r, a_r + 1)] = out.get((k_r, a_r + 1), 0) + cnt_r
            if is_leftmost and k_r == k_indices:
                stops[(h, a_r + 1)] = stops.get((h, a_r + 1), 0) + cnt_r

        for (k_l, a_l), cnt_l in left.items():
            for (k_r, a_r), cnt_r in right.items():
                if k_l + k_r <= k_indices:
                    ways = cnt_l * cnt_r
                    out[(k_l + k_r, a_l + a_r)] = out.get((k_l + k_r, a_l + a_r), 0) + ways
                    if is_leftmost and k_l + k_r == k_indices:
                        stops[(h, a_l + a_r)] = stops.get((h, a_l + a_r), 0) + ways

        return out, stops

    full_dict, stops_dict = dp_by_shape(b_height, t_leaves, True)
    total = math.comb(t_leaves, k_indices)
    assert sum(cnt for (k_v, _), cnt in full_dict.items() if k_v == k_indices) == total
    assert sum(stops_dict.values()) == total

    accepted_full = sum(
        cnt for (k_v, auth), cnt in full_dict.items() if k_v == k_indices and auth <= m_max
    )
    accepted_stop_by_h = {}
    for (h_stop, auth), cnt in stops_dict.items():
        if auth <= m_max:
            accepted_stop_by_h[h_stop] = accepted_stop_by_h.get(h_stop, 0) + cnt
    accepted_stop = sum(accepted_stop_by_h.values())

    return {
        "B": b_height,
        "p_full": accepted_full / total,
        "p_stop": accepted_stop / total,
        "stop_H_cond": {
            h_v: cnt / accepted_stop for h_v, cnt in sorted(accepted_stop_by_h.items())
        },
    }


def simulate_octopus_coords(indices, t_leaves: int):
    """Combinatorial coordinate trace of Octopus sibling consumption."""
    b_height = (t_leaves - 1).bit_length()
    split = t_leaves - (1 << (b_height - 1))
    i_list = []
    p_list = []
    for idx in sorted(indices):
        if idx < 2 * split:
            i_list.append((0, idx))
        else:
            p_list.append((1, idx - split))
    auth_coords = []
    lvl = 0
    while lvl < b_height:
        paired = [False] * len(i_list)
        for pos in range(len(i_list) - 1):
            if i_list[pos + 1][1] == (i_list[pos][1] ^ 1):
                paired[pos] = True
                paired[pos + 1] = True
        next_p = []
        for pos, (_, idx) in enumerate(i_list):
            if paired[pos] and (idx & 1) == 0:
                continue
            if not paired[pos]:
                auth_coords.append((lvl, idx ^ 1))
            next_p.append((lvl + 1, idx >> 1))
        i_list = next_p + p_list
        p_list = []
        lvl += 1
        if len(i_list) == 1 and i_list[0][1] == 0:
            break
    return auth_coords, i_list[0][0]


def check_sibling_reconstruction(t_leaves: int = 109571, k_indices: int = 11, trials: int = 500):
    """
    Verifies on 500 random target k-subsets I* that if each leaf in I* appeared
    in at least one observed tree_address = 0 signature and one observed
    signature reached stopping height >= H(I*), every Octopus sibling coordinate
    required by I* is contained in the union of nodes computed during the
    tree_address = 0 Octopus climbs of those observed signatures.
    """
    rng = random.Random(20261214)
    b_height = (t_leaves - 1).bit_length()
    split = t_leaves - (1 << (b_height - 1))

    def known_coords(indices):
        auth_coords, stop_h = simulate_octopus_coords(indices, t_leaves)
        known = set(auth_coords)
        for idx in indices:
            h_v, node = (0, idx) if idx < 2 * split else (1, idx - split)
            while h_v <= stop_h:
                known.add((h_v, node))
                node >>= 1
                h_v += 1
        return known, stop_h

    for _ in range(trials):
        target = sorted(rng.sample(range(t_leaves), k_indices))
        req_auth, target_h = simulate_octopus_coords(target, t_leaves)
        known_union = set()
        for leaf in target:
            others = rng.sample([x for x in range(t_leaves) if x != leaf], k_indices - 1)
            coords, _ = known_coords(sorted([leaf] + others))
            known_union |= coords
        while True:
            ref = sorted(rng.sample(range(t_leaves), k_indices))
            coords_ref, h_ref = known_coords(ref)
            if h_ref >= target_h:
                known_union |= coords_ref
                break
        missing = [c for c in req_auth if c not in known_union]
        assert not missing, f"missing sibling coordinate: {missing}"


def main():
    check_sibling_reconstruction()
    print("Octopus sibling reconstruction invariant: PASS (500/500 trials, 0 missing nodes)\n")

    suites = [
        ("SHRINCS-B32", 109571, 11, 111, 32, 1 << 32),
        ("SHRINCS-B/L", 9245141, 6, 91, 24, 1 << 20),
    ]
    for name, t_v, k_v, m_v, hsl, q_max in suites:
        dp = exact_octopus_dp(t_v, k_v, m_v)
        b_v = dp["B"]
        p_full = dp["p_full"]
        p_stop = dp["p_stop"]
        p_top = dp["stop_H_cond"][b_v]
        p_pool = -math.expm1(q_max * math.log1p(-k_v / t_v))
        p_cover = p_pool ** k_v
        p_hit_j0 = -math.expm1(-q_max / (1 << hsl))

        # Unmodified code/spec: single honest signature at J = 0 (r = 1) with H_0 = B
        p_trial_j0 = (2.0 ** (-hsl)) * p_stop * p_top * p_cover
        cl_j0 = -math.log2(p_trial_j0)
        grover_j0 = math.log2((math.pi / 4.0) / math.sqrt(p_trial_j0))

        # Single-tree PORS+FP branch (VerifyStateless also at tree_address = 0, full Octopus)
        p_trial_single = p_hit_j0 * p_full * p_cover
        cl_single = -math.log2(p_trial_single)
        grover_single = math.log2((math.pi / 4.0) / math.sqrt(p_trial_single))

        # Per-leaf PreparedStatelessKey::pors_roots storage (512 * 16 = 8192 bytes per leaf J)
        spsk_bytes = (1 << hsl) * 8192

        print(f"=== {name} (t={t_v}, k={k_v}, m_max={m_v}, hsl={hsl}, q=2^{int(math.log2(q_max))}) ===")
        print(f"  p_FP,full            = 2^{math.log2(p_full):.4f}")
        print(f"  p_FP,stop            = 2^{math.log2(p_stop):.4f}")
        print(f"  Pr[H_0 = {b_v} | stop]  = {p_top:.5f}")
        print(f"  Pr[>=1 sig at J = 0] = {p_hit_j0:.4f}")
        print(f"  p_pool^k at q_max    = 2^{math.log2(p_cover):.4f} (p_pool = {p_pool:.6f})")
        print(f"  J = 0 forgery cost   = 2^{cl_j0:.2f} classical, 2^{grover_j0:.2f} Grover")
        print(f"  Single-tree branch   = 2^{cl_single:.2f} classical, 2^{grover_single:.2f} Grover")
        print(f"  Per-leaf pors_roots  = {spsk_bytes / (1024**3):,.1f} GiB\n")

    # Early-budget check for SHRINCS-B32 single-tree branch at q = 2^18
    dp_b32 = exact_octopus_dp(109571, 11, 111)
    q_early = 1 << 18
    p_pool_18 = -math.expm1(q_early * math.log1p(-11 / 109571))
    frac_j_18 = -math.expm1(-q_early / (1 << 32))
    p_single_18 = frac_j_18 * dp_b32["p_full"] * (p_pool_18 ** 11)
    print(f"SHRINCS-B32 single-tree branch at q=2^18: 2^{-math.log2(p_single_18):.2f} classical")


if __name__ == "__main__":
    main()
