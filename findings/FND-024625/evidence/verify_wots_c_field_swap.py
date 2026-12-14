#!/usr/bin/env python3
"""
Clean-room verification script for FND-024625 (TASK-902674 / ASK-000421).

1. Recomputes all 37 committed test vectors of `SHRINCS/libshrincs` `test/spec/vectors/wots_c.kat`
   from scratch using only Python 3 stdlib (`hashlib.sha256`) — zero upstream code executed.
2. Evaluates three distinct `node_height <-> tree_depth` transposition mutations:
   - Mutation A (`WotsCPrf` address packing swaps `addr[0]` and `addr[11]`):
     * Passes 37/37 `wots_c.kat` cases!
     * Passes 64/64 random `(node_height != tree_depth)` round-trip and tamper checks
       mirroring `test/wots/wots.c` (`pubkey_from_sig` takes no `tree_depth`)!
   - Mutation B (`wots_c_pubkey_gen` and `wots_c_sign` pass `(tree_depth, ..., node_height)`
     into an UNSWAPPED `WotsCPrf`, while passing `node_height` to `F`, `H_grind`, `T_sf`):
     * Passes 37/37 `wots_c.kat` cases!
     * ALSO passes 5/5 of FND-024504's proposed `PRF`-only vectors (cases 38-42)!
     * ALSO passes 64/64 random `(node_height != tree_depth)` round-trip and tamper checks
       mirroring `test/wots/wots.c`!
     * Yet produces wrong public keys and signatures on every BXMSS leaf (`1 <= D <= 64`) and
       every UXMSS bottom leaf (`1 <= D <= 255`)!
   - Mutation C (`wots_c_pubkey_gen` and `wots_c_sign` swap `node_height` and `tree_depth`
     across their entire function bodies, affecting `F`, `H_grind`, `PRF`, and `T_sf`):
     * Passes 37/37 `wots_c.kat` cases!
     * Caught with probability 255/256 by `test/wots/wots.c` `test_wots_self_roundtrip` because
       `wots_c_pubkey_from_sig` runs `H_grind`, `F`, `T_sf` at `node_height`.
3. Generates minimal reachable `PRF`, `wots_c_pubkey_gen`, and `wots_c_sign` vectors at
   `(node_height=245, node_index=1, tree_balanced=0, tree_depth=10)` (UXMSS depth 10, counter 9)
   that immediately detect Mutations A, B, and C.
"""

import hashlib
import os
import random
import sys

WOTS_C_CHAIN_BITS = 4
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CONSTANT_SUM = 240

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22


def base_2b(x: bytes, b: int, outlen: int):
    out = []
    j = 0
    acc = 0
    bits = 0
    mask = (1 << b) - 1
    for _ in range(outlen):
        while bits < b:
            val = x[j] if j < len(x) else 0
            j += 1
            acc = (acc << 8) | val
            bits += 8
        bits -= b
        out.append((acc >> bits) & mask)
        acc &= (1 << bits) - 1
    return out


def pack_adrs(height: int, index: int, adrs_type: int, w1: int = 0, w2: int = 0, w3: int = 0) -> bytes:
    return (
        height.to_bytes(1, "big")
        + index.to_bytes(8, "big")
        + adrs_type.to_bytes(1, "big")
        + w1.to_bytes(4, "big")
        + w2.to_bytes(4, "big")
        + w3.to_bytes(4, "big")
    )


def adrs_hash(h: int, idx: int, chain_idx: int, hash_idx: int) -> bytes:
    return pack_adrs(h, idx, SF_WOTS_C_HASH, 0, chain_idx, hash_idx)


def adrs_pk(h: int, idx: int) -> bytes:
    return pack_adrs(h, idx, SF_WOTS_C_PK, 0, 0, 0)


def adrs_grind(h: int, idx: int) -> bytes:
    return pack_adrs(h, idx, SF_WOTS_C_GRIND, 0, 0, 0)


def adrs_prf(h: int, idx: int, bal: bool, depth: int, chain_idx: int, swap_prf_bytes: bool = False) -> bytes:
    if swap_prf_bytes:
        h, depth = depth, h
    w1 = ((1 if bal else 0) << 24) | (depth << 16)
    return pack_adrs(h, idx, SF_WOTS_C_PRF, w1, chain_idx, 0)


def thash_f(pk_seed: bytes, adrs: bytes, m1: bytes) -> bytes:
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + m1).digest()[:16]


def thash_tsf(pk_seed: bytes, adrs: bytes, ml: bytes) -> bytes:
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + ml).digest()[:16]


def thash_h_grind(pk_seed: bytes, adrs: bytes, digest: bytes, counter: int) -> bytes:
    return hashlib.sha256(
        pk_seed + b"\x00" * 48 + adrs[:10] + digest + b"\x00" * 4 + counter.to_bytes(2, "big")
    ).digest()[:16]


def thash_prf(pk_seed: bytes, sk_seed: bytes, adrs: bytes) -> bytes:
    return hashlib.sha256(pk_seed + b"\x00" * 48 + adrs + sk_seed).digest()[:16]


def chain_iter(node: bytes, start: int, stop: int, pk_seed: bytes, h: int, idx: int, chain_idx: int) -> bytes:
    cur = node
    for j in range(start, stop):
        cur = thash_f(pk_seed, adrs_hash(h, idx, chain_idx, j), cur)
    return cur


def grind_to_constant_sum(pk_seed: bytes, digest: bytes, h: int, idx: int):
    adrs = adrs_grind(h, idx)
    for i in range(1 << 16):
        hashed = thash_h_grind(pk_seed, adrs, digest, i)
        indexes = base_2b(hashed, WOTS_C_CHAIN_BITS, WOTS_C_CHAIN_COUNT)
        if sum(indexes) == WOTS_C_CONSTANT_SUM:
            return i, indexes
    return None


def map_digest(pk_seed: bytes, digest: bytes, h: int, idx: int, counter: int):
    hashed = thash_h_grind(pk_seed, adrs_grind(h, idx), digest, counter)
    indexes = base_2b(hashed, WOTS_C_CHAIN_BITS, WOTS_C_CHAIN_COUNT)
    return indexes if sum(indexes) == WOTS_C_CONSTANT_SUM else None


def pubkey_gen(
    sk_seed: bytes,
    pk_seed: bytes,
    h: int,
    idx: int,
    bal: bool,
    depth: int,
    mode: str = "normal",
) -> bytes:
    if mode == "mut_c_full_param_swap":
        h, depth = depth, h
    prf_h, prf_d = (depth, h) if mode == "mut_b_callsite_swap" else (h, depth)
    swap_prf = mode == "mut_a_prf_bytes_swap"
    ends = []
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = thash_prf(pk_seed, sk_seed, adrs_prf(prf_h, idx, bal, prf_d, i, swap_prf_bytes=swap_prf))
        ends.append(chain_iter(sk, 0, 15, pk_seed, h, idx, i))
    return thash_tsf(pk_seed, adrs_pk(h, idx), b"".join(ends))


def sign_wots(
    digest: bytes,
    sk_seed: bytes,
    pk_seed: bytes,
    h: int,
    idx: int,
    bal: bool,
    depth: int,
    mode: str = "normal",
):
    if mode == "mut_c_full_param_swap":
        h, depth = depth, h
    prf_h, prf_d = (depth, h) if mode == "mut_b_callsite_swap" else (h, depth)
    swap_prf = mode == "mut_a_prf_bytes_swap"
    g = grind_to_constant_sum(pk_seed, digest, h, idx)
    if g is None:
        return None
    counter, indexes = g
    parts = [counter.to_bytes(2, "big")]
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = thash_prf(pk_seed, sk_seed, adrs_prf(prf_h, idx, bal, prf_d, i, swap_prf_bytes=swap_prf))
        parts.append(chain_iter(sk, 0, indexes[i], pk_seed, h, idx, i))
    return b"".join(parts)


def pubkey_from_sig(sig: bytes, digest: bytes, pk_seed: bytes, h: int, idx: int):
    counter = int.from_bytes(sig[:2], "big")
    indexes = map_digest(pk_seed, digest, h, idx, counter)
    if indexes is None:
        return None
    ends = []
    for i in range(WOTS_C_CHAIN_COUNT):
        chunk = sig[2 + 16 * i : 2 + 16 * (i + 1)]
        ends.append(chain_iter(chunk, indexes[i], 15, pk_seed, h, idx, i))
    return thash_tsf(pk_seed, adrs_pk(h, idx), b"".join(ends))


def parse_kat(text: str):
    cases = []
    cur = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            if cur:
                cases.append(cur)
                cur = {}
            continue
        k, v = line.split(" = ", 1)
        cur[k] = v
    if cur:
        cases.append(cur)
    return cases


def hex_bytes(s: str) -> bytes:
    return b"" if s == "empty" else bytes.fromhex(s)


def eval_kat_case(c: dict, mode: str) -> str:
    fn = c["function"]
    if fn == "base_2b":
        res = base_2b(hex_bytes(c["x"]), int(c["b"]), int(c["outlen"]))
        return " ".join(str(v) for v in res)
    if fn == "F":
        return thash_f(
            hex_bytes(c["pk_seed"]),
            adrs_hash(int(c["height"]), int(c["index"]), int(c["chain_index"]), int(c["hash_index"])),
            hex_bytes(c["M_1"]),
        ).hex()
    if fn == "PRF":
        swap_prf = mode == "mut_a_prf_bytes_swap"
        return thash_prf(
            hex_bytes(c["pk_seed"]),
            hex_bytes(c["sk_seed"]),
            adrs_prf(
                int(c["height"]),
                int(c["index"]),
                c["tree_balanced"] == "1",
                int(c["tree_depth"]),
                int(c["chain_index"]),
                swap_prf_bytes=swap_prf,
            ),
        ).hex()
    if fn == "T_sf":
        return thash_tsf(
            hex_bytes(c["pk_seed"]),
            adrs_pk(int(c["height"]), int(c["index"])),
            hex_bytes(c["M_l"]),
        ).hex()
    if fn == "H_grind":
        return thash_h_grind(
            hex_bytes(c["pk_seed"]),
            adrs_grind(int(c["height"]), int(c["index"])),
            hex_bytes(c["digest"]),
            int(c["counter"]),
        ).hex()
    if fn == "wots_c_chain_iter":
        return chain_iter(
            hex_bytes(c["node"]),
            int(c["start"]),
            int(c["stop"]),
            hex_bytes(c["pk_seed"]),
            int(c["node_height"]),
            int(c["node_index"]),
            int(c["chain_index"]),
        ).hex()
    if fn == "wots_c_grind_to_constant_sum":
        g = grind_to_constant_sum(
            hex_bytes(c["pk_seed"]),
            hex_bytes(c["message_digest"]),
            int(c["node_height"]),
            int(c["node_index"]),
        )
        return "none" if g is None else f"{g[0]} : " + " ".join(str(x) for x in g[1])
    if fn == "wots_c_map_digest":
        m = map_digest(
            hex_bytes(c["pk_seed"]),
            hex_bytes(c["message_digest"]),
            int(c["node_height"]),
            int(c["node_index"]),
            int(c["counter"]),
        )
        return "none" if m is None else " ".join(str(x) for x in m)
    if fn == "wots_c_pubkey_gen":
        return pubkey_gen(
            hex_bytes(c["sk_seed"]),
            hex_bytes(c["pk_seed"]),
            int(c["node_height"]),
            int(c["node_index"]),
            c["tree_balanced"] == "1",
            int(c["tree_depth"]),
            mode=mode,
        ).hex()
    if fn == "wots_c_sign":
        s = sign_wots(
            hex_bytes(c["message_digest"]),
            hex_bytes(c["sk_seed"]),
            hex_bytes(c["pk_seed"]),
            int(c["node_height"]),
            int(c["node_index"]),
            c["tree_balanced"] == "1",
            int(c["tree_depth"]),
            mode=mode,
        )
        return "none" if s is None else s.hex()
    if fn == "wots_c_pubkey_from_sig":
        p = pubkey_from_sig(
            hex_bytes(c["signature"]),
            hex_bytes(c["message_digest"]),
            hex_bytes(c["pk_seed"]),
            int(c["node_height"]),
            int(c["node_index"]),
        )
        return "none" if p is None else p.hex()
    raise ValueError(f"Unknown KAT function {fn}")


def run_c_style_roundtrip_and_tamper(mode: str, trials: int = 64):
    """Mirrors test/wots/wots.c random self-roundtrip and TAMPER_NODE_HEIGHT checks."""
    rng = random.Random(0xF024625)
    roundtrip_passes = 0
    tamper_catches = 0
    distinct_hd = 0
    for _ in range(trials):
        sk_seed = rng.randbytes(16)
        pk_seed = rng.randbytes(16)
        digest = rng.randbytes(32)
        h = rng.randrange(256)
        d = rng.randrange(256)
        while d == h:
            d = rng.randrange(256)
        distinct_hd += 1
        idx = rng.getrandbits(64)
        bal = bool(rng.randrange(2))
        pk = pubkey_gen(sk_seed, pk_seed, h, idx, bal, d, mode=mode)
        sig = sign_wots(digest, sk_seed, pk_seed, h, idx, bal, d, mode=mode)
        assert sig is not None
        rec = pubkey_from_sig(sig, digest, pk_seed, h, idx)
        if rec == pk:
            roundtrip_passes += 1
        tampered_h = h ^ 1
        rec_tampered = pubkey_from_sig(sig, digest, pk_seed, tampered_h, idx)
        if rec_tampered != pk:
            tamper_catches += 1
    return distinct_hd, roundtrip_passes, tamper_catches


def main():
    pk_s = bytes(range(16))
    sk_s = bytes(range(16, 32))
    fnd024504_coords = [
        (245, 1, False, 10),
        (246, 1, False, 10),
        (245, 1, False, 11),
        (245, 1, True, 10),
        (245, 258, True, 10),
    ]
    mut_a_prf38_pass = 0
    mut_b_prf38_pass = 0
    for (h, idx, bal, d) in fnd024504_coords:
        ref = thash_prf(pk_s, sk_s, adrs_prf(h, idx, bal, d, 17, swap_prf_bytes=False))
        ma = thash_prf(pk_s, sk_s, adrs_prf(h, idx, bal, d, 17, swap_prf_bytes=True))
        mb = thash_prf(pk_s, sk_s, adrs_prf(h, idx, bal, d, 17, swap_prf_bytes=False))
        if ma == ref:
            mut_a_prf38_pass += 1
        if mb == ref:
            mut_b_prf38_pass += 1

    kat_path = sys.argv[1] if len(sys.argv) > 1 else None
    if kat_path and os.path.isfile(kat_path):
        with open(kat_path, "r", encoding="utf-8") as f:
            cases = parse_kat(f.read())
        assert len(cases) == 37, f"Expected 37 cases, got {len(cases)}"
        for mode in ["normal", "mut_a_prf_bytes_swap", "mut_b_callsite_swap", "mut_c_full_param_swap"]:
            passed = sum(1 for c in cases if eval_kat_case(c, mode) == c["output"])
            print(f"[KAT 37 cases] mode={mode:<24}: {passed}/37 passed")
            assert passed == 37

    for mode in ["normal", "mut_a_prf_bytes_swap", "mut_b_callsite_swap", "mut_c_full_param_swap"]:
        tot, rt, tp = run_c_style_roundtrip_and_tamper(mode, trials=64)
        print(f"[wots.c random h!=d] mode={mode:<24}: roundtrip={rt}/{tot}, tamper_caught={tp}/{tot}")
        if mode in ("normal", "mut_a_prf_bytes_swap", "mut_b_callsite_swap"):
            assert rt == tot and tp == tot
        else:
            assert rt == 0

    print(f"[FND-024504 5 PRF cases] mut_a_prf_bytes_swap: {mut_a_prf38_pass}/5 pass; mut_b_callsite_swap: {mut_b_prf38_pass}/5 pass")
    assert mut_a_prf38_pass == 0 and mut_b_prf38_pass == 5

    digest_fix = hashlib.sha256(b"libshrincs-fnd-024625-asymmetric-height-depth").digest()
    pk_ref = pubkey_gen(sk_s, pk_s, 245, 1, False, 10, mode="normal")
    sig_ref = sign_wots(digest_fix, sk_s, pk_s, 245, 1, False, 10, mode="normal")
    assert sig_ref is not None and pubkey_from_sig(sig_ref, digest_fix, pk_s, 245, 1) == pk_ref
    for bad_mode in ["mut_a_prf_bytes_swap", "mut_b_callsite_swap", "mut_c_full_param_swap"]:
        assert pubkey_gen(sk_s, pk_s, 245, 1, False, 10, mode=bad_mode) != pk_ref
        assert sign_wots(digest_fix, sk_s, pk_s, 245, 1, False, 10, mode=bad_mode) != sig_ref
    print(f"[New pubkey_gen vector h=245,d=10] output = {pk_ref.hex()} (catches Mutations A, B, and C!)")
    print(f"[New sign counter/prefix h=245,d=10] counter = {int.from_bytes(sig_ref[:2], 'big')}, first_chain = {sig_ref[2:18].hex()}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
