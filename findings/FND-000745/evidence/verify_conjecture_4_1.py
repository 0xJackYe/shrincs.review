#!/usr/bin/env python3
"""
Verification script for FND-000745 (zero third-party dependencies, Python 3 stdlib only).

Checks:
  1. Exact SHA-256 2-block Merkle-Damgard prefix identity between H_grind(P, T_g, md, ctr)
     and Th_10 (160B), Th_32 (512B), Th_35 (560B) on T_other = T_g[0:10] || md[0:12] != T_g,
     for both PIN-R1-sa's 112-byte H_grind layout and PIN-R1-bip-impl's 116-byte layout,
     plus exact p_240 combinatorial probability for S-TCR(Prop).
  2. Exact conditional Table 5 leading-term threshold shifts (Theorems 4.1-4.2, Table 6, Eq. 10)
     when replacing Conjecture 4.1 term-by-term with Lemma 4.1.
  3. Small-domain (N=64, p=1, q_lambda=2) Monte Carlo illustration of the ideal-model gap.
"""
import hashlib
import math
import random
import struct

TWO64 = 2**64
TWO128 = 2**128
TWO256 = 2**256
V_SF = 497
V_SL = 2741
P_SL = 2**40
GAMMA = 6.2307488749e-40


def sha256_compress(iv_words: list[int], block: bytes) -> list[int]:
    K = [
        0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
        0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
        0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
        0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
        0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
        0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
        0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
        0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
    ]
    rotr = lambda x, n: ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF
    w = list(struct.unpack(">16I", block)) + [0] * 48
    for i in range(16, 64):
        s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >> 3)
        s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >> 10)
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) & 0xFFFFFFFF
    a, b, c, d, e, f, g, h = iv_words
    for i in range(64):
        S1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)
        ch = (e & f) ^ ((~e & 0xFFFFFFFF) & g)
        t1 = (h + S1 + ch + K[i] + w[i]) & 0xFFFFFFFF
        S0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)
        maj = (a & b) ^ (a & c) ^ (b & c)
        t2 = (S0 + maj) & 0xFFFFFFFF
        h, g, f, e, d, c, b, a = g, f, e, (d + t1) & 0xFFFFFFFF, c, b, a, (t1 + t2) & 0xFFFFFFFF
    return [(x + y) & 0xFFFFFFFF for x, y in zip(iv_words, (a, b, c, d, e, f, g, h))]


def sha256_pad(total_len: int, msg_tail: bytes) -> bytes:
    out = msg_tail + b"\x80"
    while len(out) % 64 != 56:
        out += b"\x00"
    return out + struct.pack(">Q", total_len * 8)


def verify_sha256_prefix_overlap() -> None:
    P = bytes.fromhex("0123456789abcdef0123456789abcdef")
    adrs10 = bytes([254]) + (0).to_bytes(8, "big") + bytes([22])  # SF_WOTS_C_GRIND = 22
    T_g = adrs10 + bytes(12)
    md = hashlib.sha256(b"challenge-digest").digest()
    ctr = 0
    T_other = adrs10 + md[0:12]
    assert T_other != T_g

    for pad_zeros, label in [(4, "PDF 112B"), (8, "impl/shrincs.py 116B")]:
        h_grind_in = P + bytes(48) + adrs10 + md + bytes(pad_zeros) + ctr.to_bytes(2, "big")
        assert len(h_grind_in) == 108 + pad_zeros
        h2 = hashlib.sha256(h_grind_in).digest()
        pad_len = 128 - len(h_grind_in)
        md_pad = b"\x80" + bytes(pad_len - 9) + struct.pack(">Q", len(h_grind_in) * 8)
        for m_len in (160, 512, 560):  # Th_10 (T_k), Th_32 (T_sf), Th_35 (T_sl)
            prefix_m = md[12:32] + bytes(pad_zeros) + ctr.to_bytes(2, "big") + md_pad
            assert len(prefix_m) == 42
            Z = bytes([0x5A]) * (m_len - len(prefix_m))
            th_out = hashlib.sha256(P + bytes(48) + T_other + prefix_m + Z).digest()[:16]
            state = list(struct.unpack(">8I", h2))
            padded_Z = sha256_pad(128 + len(Z), Z)
            for off in range(0, len(padded_Z), 64):
                state = sha256_compress(state, padded_Z[off : off + 64])
            assert th_out == struct.pack(">8I", *state)[:16]
        print(f"[PASS] SHA-256 2-block identity ({label}): Th_10/Th_32/Th_35 on T_other != T_g == G_Z(h2)")

    n_sum_240 = sum(((-1) ** j) * math.comb(32, j) * math.comb(271 - 16 * j, 31) for j in range(16))
    p_240 = n_sum_240 / TWO128
    assert abs(p_240 - 0.01522630) < 1e-6
    print(f"[PASS] Exact p_240 = {p_240:.8f} = 2^{math.log2(p_240):.4f}")


def solve_log2_root(f) -> float:
    lo, hi = 0.0, 140.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if f(2.0**mid) < 1.0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def S_func(p: float, q: float) -> float:
    return p * q + p * (p - 1.0) / 2.0 + 1.0


def sf_q(xi: float, add_lin: float, L: float, e_r: float, e_h: float) -> float:
    sr = S_func(L, xi + 1.0)
    rtcr = (4.0 * math.sqrt(sr / TWO128) + 8.0 * (xi + 2.0) ** 2 / TWO256) if e_r == 1 else (
        32.0 * sr / TWO128 + 16.0 * (xi + 2.0) ** 2 / TWO256
    )
    coll = (18.0 + add_lin) * xi / TWO64 + (64.0 * (xi + V_SF) ** 2 + 148.0 * (xi + V_SF + 1.0) ** 2) / TWO128
    sh = S_func(L, xi)
    return rtcr + (4.0 * math.sqrt(sh / TWO128) + coll if e_h == 1 else 32.0 * sh / TWO128 + 2.0 * coll)


def full_q(xi: float, add_sf: float, add_sl: float, L: float, e_r: float, e_h: float, e_i: float) -> float:
    sr = S_func(L, xi + 1.0)
    t0 = 4.0 * xi / TWO64 + (
        (4.0 * math.sqrt(sr / TWO128) + 8.0 * (xi + 2.0) ** 2 / TWO256)
        if e_r == 1
        else (32.0 * sr / TWO128 + 16.0 * (xi + 2.0) ** 2 / TWO256)
    )
    ssf = (18.0 + add_sf) * xi / TWO64 + (64.0 * (xi + V_SF) ** 2 + 148.0 * (xi + V_SF + 1.0) ** 2) / TWO128
    ssl_s = S_func(P_SL, xi + 1.0)
    itsr = (4.0 * math.sqrt(ssl_s / TWO128) + 8.0 * (xi + 2.0) ** 2 * GAMMA) if e_i == 1 else (
        32.0 * ssl_s / TWO128 + 16.0 * (xi + 2.0) ** 2 * GAMMA
    )
    ssl = (32.0 + add_sl) * xi / TWO64 + (64.0 * (xi + V_SL) ** 2 + 300.0 * (xi + V_SL + 1.0) ** 2) / TWO128 + itsr
    sh = S_func(L, xi)
    return t0 + (4.0 * math.sqrt(sh / TWO128) + ssf + ssl if e_h == 1 else 32.0 * sh / TWO128 + 2.0 * (ssf + ssl))


def verify_table5_shifts() -> None:
    L = 2.0**20
    checks = [
        (
            "Full scheme, quantum min (e=1)",
            lambda x: min(full_q(x, 0, 0, L, a, b, c) for a in (1, 0.5) for b in (1, 0.5) for c in (1, 0.5)),
            lambda x: min(full_q(x, 76, 86, L, a, b, c) for a in (1, 0.5) for b in (1, 0.5) for c in (1, 0.5)),
            58.0199,
            56.2276,
        ),
        (
            "Full scheme, quantum e=1/2 (doubled)",
            lambda x: full_q(x, 0, 0, L, 0.5, 0.5, 0.5),
            lambda x: full_q(x, 76, 86, L, 0.5, 0.5, 0.5),
            57.1659,
            55.2495,
        ),
        (
            "Stateful (Thm 4.2), quantum min",
            lambda x: min(sf_q(x, 0, L, a, b) for a in (1, 0.5) for b in (1, 0.5)),
            lambda x: min(sf_q(x, 76, L, a, b) for a in (1, 0.5) for b in (1, 0.5)),
            59.2931,
            57.4120,
        ),
        (
            "Full scheme, classical",
            lambda x: (92.0 * x + 112115.0) / TWO128 + (x + 2.0) * GAMMA + (x + 12.0) / TWO256,
            lambda x: ((92.0 + 81.0) * x + 112115.0) / TWO128 + (x + 2.0) * GAMMA + (x + 12.0) / TWO256,
            121.4764,
            120.5654,
        ),
        (
            "Stateful, classical",
            lambda x: (38.0 * x + 13427.0) / TWO128 + (x + 2.0) / TWO256,
            lambda x: ((38.0 + 38.0) * x + 13427.0) / TWO128 + (x + 2.0) / TWO256,
            122.7521,
            121.7521,
        ),
    ]
    for name, f_orig, f_new, exp_orig, exp_new in checks:
        t_orig = solve_log2_root(f_orig)
        t_new = solve_log2_root(f_new)
        assert abs(t_orig - exp_orig) < 0.005, f"{name}: orig {t_orig:.4f} != {exp_orig}"
        assert abs(t_new - exp_new) < 0.005, f"{name}: new {t_new:.4f} != {exp_new}"
        print(f"[PASS] {name}: {t_orig:.4f} -> {t_new:.4f} (shift {t_new - t_orig:+.4f} bits)")


def illustrate_small_domain() -> None:
    rng = random.Random(42)
    N, trials = 64, 4000
    sa_tcr = col_tcr = sa_dspr = col_dspr = 0
    for _ in range(trials):
        f0 = [[rng.randrange(N) for _ in range(N)] for _ in range(N)]
        f1 = [[rng.randrange(N) for _ in range(N)] for _ in range(N)]
        P_true = rng.randrange(N)
        has_sp = any(f1[P_true][m] == f1[P_true][0] for m in range(1, N))
        sa_tcr += int(has_sp)
        sa_dspr += int(not has_sp)
        z = (f0[P_true][0], f0[P_true][1])
        P_hat = next(p for p in range(N) if (f0[p][0], f0[p][1]) == z)
        counts: dict[int, list[int]] = {}
        for m in range(N):
            counts.setdefault(f1[P_hat][m], []).append(m)
        col_m = next((ms[0] for ms in counts.values() if len(ms) >= 2), 0)
        uniq_m = next((ms[0] for ms in counts.values() if len(ms) == 1), 0)
        col_tcr += int(any(f1[P_true][m] == f1[P_true][col_m] for m in range(N) if m != col_m))
        col_dspr += int(all(f1[P_true][m] != f1[P_true][uniq_m] for m in range(N) if m != uniq_m))
    print(
        f"[PASS] Small-domain illustration (N={N}, p=1, q_lambda=2): "
        f"fixed-target SM-TCR={sa_tcr / trials:.4f} vs collection={col_tcr / trials:.4f}; "
        f"fixed-target SM-DSPR={sa_dspr / trials:.4f} vs collection={col_dspr / trials:.4f}"
    )


if __name__ == "__main__":
    verify_sha256_prefix_overlap()
    verify_table5_shifts()
    illustrate_small_domain()
