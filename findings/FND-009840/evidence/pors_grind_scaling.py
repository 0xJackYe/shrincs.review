#!/usr/bin/env python3
"""Clean-room model and measurement of Family-B PORS+FP grinding message scaling.

Uses only the Python 3 standard library. Does not build or execute any upstream
code. Demonstrates:
1. Per-attempt SHA-256 input layout for both PRF_msg_ctr (implementation
   counter-mode SHA-256 and specification HMAC-SHA-256) and H_msg_pors, showing
   that ctr precedes message in PRF_msg_ctr and R precedes message in H_msg_pors.
2. Live SHRINCS-B32 pors_grind runs for a 32-byte message and a 64 KiB message,
   recording exact iteration counts, exact bytes absorbed into SHA-256, exact
   SHA-256 compressions, pure message-hash timing, and full-loop timing.
3. Exact analytical byte-absorption and compression tables for SHRINCS-B/L
   (2,526,130 expected iterations) and SHRINCS-B32 (17,718 spec; 74,455
   complete-Octopus iterations) at 32 B, 1 KiB, 64 KiB, and 1 MiB.
"""

import argparse
import hashlib
import struct
import time

N = 16
R_LEN = 32
PORS_XOF = 0x0A
SL_H_MSG = 0x0F

PARAMS = {
    "SHRINCS-B/L": dict(
        T=9_245_141, B=24, K=6, M_MAX=91, MARGIN=7, HSL=24, SPEC_ITERS=2_526_130
    ),
    "SHRINCS-B32": dict(
        T=109_571, B=17, K=11, M_MAX=111, MARGIN=10, HSL=32, SPEC_ITERS=17_718
    ),
}


def sha256_compressions(num_bytes: int) -> int:
    """Exact FIPS 180-4 SHA-256 compression count for an input of num_bytes."""
    return (num_bytes + 8) // 64 + 1


def make_adrs(layer: int = 0, tree1: int = 0, tree2: int = 0, ty: int = 0) -> bytes:
    return struct.pack(">IIQI12s", layer, tree1, tree2, ty, b"\x00" * 12)


def extract_bits(buf: bytes, start_bit: int, count: int) -> int:
    res = 0
    for i in range(count):
        bit_idx = start_bit + i
        bit = (buf[bit_idx >> 3] >> (7 - (bit_idx & 7))) & 1
        res = (res << 1) | bit
    return res


def xof_params(p: dict) -> tuple[int, int, int]:
    c = 256 // p["B"]
    xof_offset_bits = (
        (((1 << p["B"]) * p["K"] + p["T"] - 1) // p["T"]) + p["MARGIN"]
    ) * p["B"] + 16
    xof_block_idx = (xof_offset_bits + 32 + 255) >> 8
    return c, xof_offset_bits, xof_block_idx


def pors_msg_to_indices(digest: bytes, base_hasher, p: dict) -> tuple[list[int], int]:
    """Model of pors_msg_to_indices (shrincs-c/shrincs-cpp/shrincs-rs)."""
    c, _, xof_block_idx = xof_params(p)
    ctx = base_hasher.copy()
    ctx.update(make_adrs(ty=PORS_XOF))
    ctx.update(digest)
    indices: list[int] = []
    blocks_hashed = 0
    blk = 0
    while True:
        h = ctx.copy()
        h.update(struct.pack(">I", blk))
        block = h.digest()
        blocks_hashed += 1
        for i in range(c):
            if len(indices) == p["K"]:
                break
            cand = extract_bits(block, i * p["B"], p["B"])
            if cand < p["T"] and cand not in indices:
                indices.append(cand)
        if blk >= xof_block_idx and len(indices) == p["K"]:
            indices.sort()
            return indices, blocks_hashed
        blk += 1


def pors_octopus(indices: list[int], p: dict) -> list[tuple[int, int]] | None:
    """Model of pors_octopus (shrincs-c/shrincs-cpp/shrincs-rs)."""
    t, b, m_max = p["T"], p["B"], p["M_MAX"]
    s = t - (1 << (b - 1))
    i_list = []
    p_list = []
    auth = []
    for idx in indices:
        if idx < 2 * s:
            i_list.append((0, idx))
        else:
            p_list.append((1, idx - s))
    for cur_lvl in range(b):
        p_next = []
        i = 0
        while i < len(i_list):
            _, idx = i_list[i]
            sib = idx ^ 1
            if i + 1 < len(i_list) and i_list[i + 1][1] == sib:
                i += 2
            else:
                if len(auth) >= m_max:
                    return None
                auth.append((cur_lvl, sib))
                i += 1
            p_next.append((cur_lvl + 1, idx >> 1))
        i_list = p_next + p_list
        p_list = []
        if len(i_list) == 1 and i_list[0][1] == 0:
            break
    return auth


def prf_msg_impl(
    sk_prf: bytes,
    pk_seed: bytes,
    opt_rand: bytes,
    ctr: int,
    message: bytes,
    le_ctr: bool = True,
) -> bytes:
    """Model of shrincs-c/shrincs-cpp (le_ctr=True) and shrincs-rs (le_ctr=False)."""
    fmt = "<I" if le_ctr else ">I"
    h = hashlib.sha256()
    h.update(sk_prf)
    h.update(pk_seed)
    h.update(opt_rand)
    h.update(struct.pack(fmt, ctr))
    h.update(message)
    h.update(struct.pack(">I", 0))
    return h.digest()


def run_b32_grind(msg_len: int, sk_prf: bytes, pk_seed: bytes, pk_root: bytes) -> dict:
    """Execute SHRINCS-B32 pors_grind and measure exact hashes and timings."""
    p = PARAMS["SHRINCS-B32"]
    message = bytes((i * 37 + 11) & 0xFF for i in range(msg_len))
    opt_rand = pk_seed

    base = hashlib.sha256()
    base.update(pk_seed + b"\x00" * 48)
    h_msg_base = base.copy()
    h_msg_base.update(make_adrs(ty=SL_H_MSG))

    attempts = 0
    total_xof_blocks = 0
    msg_hash_time = 0.0
    t0 = time.perf_counter()
    win_ctr = None
    win_a_len = None

    for ctr in range(1 << 32):
        attempts += 1
        tm0 = time.perf_counter()
        r = prf_msg_impl(sk_prf, pk_seed, opt_rand, ctr, message, le_ctr=True)
        h = h_msg_base.copy()
        h.update(r)
        h.update(pk_root)
        h.update(message)
        digest = h.digest()
        msg_hash_time += time.perf_counter() - tm0

        indices, xof_blks = pors_msg_to_indices(digest, base, p)
        total_xof_blocks += xof_blks
        auth = pors_octopus(indices, p)
        if auth is not None:
            win_ctr = ctr
            win_a_len = len(auth)
            break

    elapsed = time.perf_counter() - t0

    # Exact byte and compression accounting per attempt (uncached after PK.seed*):
    # prf_msg: 16 (sk_prf) + 16 (pk_seed) + 16 (opt_rand) + 4 (ctr) + msg_len + 4 (i_be) = msg_len + 56
    prf_bytes = msg_len + 56
    prf_comp = sha256_compressions(prf_bytes)
    # H_msg_pors: cached 64 B PK.seed*, then 32 (ADRS) + 32 (r) + 16 (pk_root) + msg_len = msg_len + 80
    hmsg_bytes = msg_len + 80
    hmsg_comp = sha256_compressions(hmsg_bytes)
    # Each XOF block: cached 64 B PK.seed*, then 32 (ADRS) + 32 (digest) + 4 (blk_be) = 68 B -> 2 comp
    xof_comp_total = total_xof_blocks * sha256_compressions(68)

    msg_pair_bytes = attempts * (prf_bytes + hmsg_bytes)
    total_comp = attempts * (prf_comp + hmsg_comp) + xof_comp_total
    return dict(
        msg_len=msg_len,
        attempts=attempts,
        win_ctr=win_ctr,
        win_a_len=win_a_len,
        elapsed_s=elapsed,
        msg_hash_s=msg_hash_time,
        msg_pair_bytes=msg_pair_bytes,
        prf_comp=prf_comp,
        hmsg_comp=hmsg_comp,
        xof_blocks_per_iter=total_xof_blocks / attempts,
        total_comp=total_comp,
    )


def fmt_bytes(n: int) -> str:
    if n >= 1024**4:
        return f"{n / 1024**4:.2f} TiB"
    if n >= 1024**3:
        return f"{n / 1024**3:.2f} GiB"
    if n >= 1024**2:
        return f"{n / 1024**2:.2f} MiB"
    return f"{n / 1024:.2f} KiB"


def verify_kat(kat_path: str) -> None:
    txt = open(kat_path).read()
    blocks = [b.strip() for b in txt.split("\n\n") if "=" in b]
    stateless_rec = None
    for b in blocks:
        kv = {}
        for line in b.splitlines():
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                kv[k.strip()] = v.strip()
        if "sig" in kv and len(bytes.fromhex(kv["sig"])) == 2568:
            stateless_rec = kv
            break
    assert stateless_rec is not None, "no stateless SHRINCS-B KAT record found"
    pk = bytes.fromhex(stateless_rec["pk"])
    msg = bytes.fromhex(stateless_rec["msg"])
    sig = bytes.fromhex(stateless_rec["sig"])
    pk_seed, pk_root = pk[:16], pk[16:32]
    r = sig[16:48]

    base = hashlib.sha256()
    base.update(pk_seed + b"\x00" * 48)
    h_ctx = base.copy()
    h_ctx.update(make_adrs(ty=SL_H_MSG))
    h_ctx.update(r)
    h_ctx.update(pk_root)
    h_ctx.update(msg)
    digest = h_ctx.digest()
    p = PARAMS["SHRINCS-B/L"]
    indices, xof_blks = pors_msg_to_indices(digest, base, p)
    auth = pors_octopus(indices, p)
    assert auth is not None and len(auth) <= p["M_MAX"]
    print(
        f"[KAT] SHRINCS-B stateless count={stateless_rec.get('count', '?')}: "
        f"indices={indices}, |A|={len(auth)} <= {p['M_MAX']}, xof_blocks={xof_blks} OK"
    )


def print_analytical_table() -> None:
    print("\n=== Analytical Scaling Table (per stateless signature) ===")
    cases = [
        ("SHRINCS-B/L (spec E[iter] = 2,526,130)", 2_526_130),
        ("SHRINCS-B32 (spec E[iter] = 17,718)", 17_718),
        ("SHRINCS-B32 (complete Octopus, 74,455)", 74_455),
    ]
    msg_sizes = [32, 1024, 65536, 1048576]
    for label, iters in cases:
        print(f"\n{label}:")
        print(
            f"  {'msg_len':>10s} | {'impl B/iter':>11s} | {'impl total':>11s} | "
            f"{'spec HMAC*':>11s} | {'comp/iter':>9s} | {'total comp':>14s} | {'vs 32B':>8s}"
        )
        base_comp = None
        for msg_len in msg_sizes:
            # Impl: prf_msg = L + 56, H_msg_pors (after PK.seed*) = L + 80 -> 2L + 136
            b_impl = 2 * msg_len + 136
            tot_impl = iters * b_impl
            # Spec HMAC-SHA-256 (caching ipad/opad key blocks):
            # inner uncached = 16 (PK.seed) + 16 (opt_rand) + 4 (ctr) + L = L + 36
            # outer uncached = 32 (inner digest)
            # H_msg_pors uncached (after PK.seed*) = 32 (ADRS) + 32 (R) + 16 (PK.root) + L = L + 80
            # total uncached bytes per attempt = 2L + 148
            tot_spec = iters * (2 * msg_len + 148)
            c_prf = sha256_compressions(msg_len + 56)
            c_hmsg = sha256_compressions(msg_len + 80)
            c_xof = 3 * sha256_compressions(68)
            c_iter = c_prf + c_hmsg + c_xof
            tot_c = iters * c_iter
            if base_comp is None:
                base_comp = tot_c
            print(
                f"  {msg_len:10,d} | {b_impl:11,d} | {fmt_bytes(tot_impl):>11s} | "
                f"{fmt_bytes(tot_spec):>11s} | {c_iter:9,d} | {tot_c:14,d} | "
                f"{tot_c / base_comp:7.1f}x"
            )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--kat", help="Optional path to SHRINCS-B_pass.rsp")
    args = parser.parse_args()
    if args.kat:
        verify_kat(args.kat)

    sk_prf = bytes(range(0x10, 0x20))
    pk_seed = bytes(range(0x20, 0x30))
    pk_root = bytes(range(0x30, 0x40))

    print("=== Live Clean-Room SHRINCS-B32 Grinding Measurement ===")
    r32 = run_b32_grind(32, sk_prf, pk_seed, pk_root)
    r64k = run_b32_grind(65536, sk_prf, pk_seed, pk_root)
    for r in (r32, r64k):
        ratio_2al = r["msg_pair_bytes"] / (2 * r["attempts"] * r["msg_len"])
        ms_hash = (r["msg_hash_s"] / r["attempts"]) * 1000.0
        ms_wall = (r["elapsed_s"] / r["attempts"]) * 1000.0
        print(
            f"  L={r['msg_len']:6d} B: attempts={r['attempts']:6,d} "
            f"(ctr={r['win_ctr']}, |A|={r['win_a_len']}), "
            f"msg_pair_input={fmt_bytes(r['msg_pair_bytes'])} ({ratio_2al:.4f} x 2*attempts*L), "
            f"total_comp={r['total_comp']:11,d} ({r['total_comp'] / r['attempts']:.1f}/iter), "
            f"msg_hash={r['msg_hash_s']:.3f}s ({ms_hash:.4f} ms/iter), "
            f"wall={r['elapsed_s']:.3f}s ({ms_wall:.4f} ms/iter)"
        )
    hash_ratio = (r64k["msg_hash_s"] / r64k["attempts"]) / (r32["msg_hash_s"] / r32["attempts"])
    comp_ratio = (r64k["total_comp"] / r64k["attempts"]) / (r32["total_comp"] / r32["attempts"])
    print(f"  Per-attempt msg-hash time ratio (64 KiB / 32 B): {hash_ratio:.1f}x")
    print(f"  Per-attempt compression ratio (64 KiB / 32 B):   {comp_ratio:.1f}x")
    print_analytical_table()


if __name__ == "__main__":
    main()
