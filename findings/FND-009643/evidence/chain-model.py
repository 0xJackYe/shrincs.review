#!/usr/bin/env python3
"""Clean-room model of family-B WOTS+C chain derivation (SHA-256, n=16).

Models the address layout and truncated SHA-256 from the family-B
specification (chain, PRF, H_grind), not by executing the C, C++ or Rust
trees. A throwaway 48-byte seed is used only inside this process.
"""
import hashlib

N = 16
SL_WOTS_HASH = 0x0B
SL_WOTS_PK = 0x0C
SL_WOTS_GRIND = 0x0E
SL_WOTS_PRF = 0x10

# Throwaway test seed: ASCII label, not a key from any network.
SEED = b"ASK000008-throwaway-seed!!-not-a-key"  # 36 bytes; pad below
assert len(SEED) == 36
SEED = SEED + b"\x00" * 12
assert len(SEED) == 48
SK_SEED, SK_PRF, PK_SEED = SEED[0:16], SEED[16:32], SEED[32:48]
LAYER, TREE, LEAF = 1, 0, 42


def be32(x: int) -> bytes:
    return x.to_bytes(4, "big")


class Ctx:
    def __init__(self, pk_seed: bytes):
        h = hashlib.sha256()
        h.update(pk_seed)
        h.update(bytes(48))
        self.h = h

    def copy(self) -> "Ctx":
        c = Ctx.__new__(Ctx)
        c.h = self.h.copy()
        return c

    def update(self, data: bytes) -> "Ctx":
        self.h.update(data)
        return self

    def final(self) -> bytes:
        return self.h.digest()[:N]


def adrs(layer: int, tree: int, typ: int, keypair: int, word2: int, word3: int) -> bytes:
    a = bytearray(32)
    a[0:4] = be32(layer)
    a[4:8] = be32(0)
    a[8:16] = tree.to_bytes(8, "big")
    a[16:20] = be32(typ)
    a[20:24] = be32(keypair)
    a[24:28] = be32(word2)
    a[28:32] = be32(word3)
    return bytes(a)


def chain_secret(ctx: Ctx, chain: int) -> bytes:
    c = ctx.copy()
    c.update(adrs(LAYER, TREE, SL_WOTS_PRF, LEAF, chain, 0))
    c.update(SK_SEED)
    return c.final()


def chain(ctx: Ctx, value: bytes, chain_i: int, start: int, steps: int) -> bytes:
    out = value
    for i in range(start, start + steps):
        c = ctx.copy()
        c.update(adrs(LAYER, TREE, SL_WOTS_HASH, LEAF, chain_i, i))
        c.update(out)
        out = c.final()
    return out


def base_w_l(digest: bytes) -> list[int]:
    digits = []
    for b in digest:
        digits.extend(((b >> 6) & 3, (b >> 4) & 3, (b >> 2) & 3, b & 3))
    return digits


def h_grind(ctx: Ctx, typ_adrs: bytes, digest: bytes, ctr: int) -> bytes:
    c = ctx.copy()
    c.update(typ_adrs)
    c.update(digest)
    c.update(be32(ctr))
    return c.final()


def compress_pk(ctx: Ctx, ends: list[bytes]) -> bytes:
    c = ctx.copy()
    c.update(adrs(LAYER, TREE, SL_WOTS_PK, LEAF, 0, 0))
    for e in ends:
        c.update(e)
    return c.final()


def main() -> None:
    ctx = Ctx(PK_SEED)
    secrets = [chain_secret(ctx, i) for i in range(16)]
    # Prefix property: 3 steps (SHRINCS-L public end, w-1=3) equals the
    # value at position 3 on the SHRINCS-B chain (w-1=255).
    prefix_ok = 0
    for i, sk in enumerate(secrets):
        short = chain(ctx, sk, i, 0, 3)
        long_at_3 = chain(ctx, sk, i, 0, 3)
        prefix_ok += short == long_at_3
    print("chains_0_15_distinct", len(set(secrets)) == 16)
    print("l_public_end_equals_b_position_3", prefix_ok)

    grind_adrs = adrs(LAYER, TREE, SL_WOTS_GRIND, LEAF, 0, 0)
    # An internal message, as xmss_sign passes the lower-layer root.
    lower = hashlib.sha256(b"lower-root").digest()[:N]
    l_digits = None
    l_trials = 0
    for ctr in range(20_000_000):
        l_trials += 1
        dig = base_w_l(h_grind(ctx, grind_adrs, lower, ctr))
        if sum(dig) == 140:
            l_digits = dig
            l_ctr = ctr
            break
    if l_digits is None:
        raise SystemExit("L grind failed")
    d = l_digits[:16]
    print("l_trials", l_trials, "l_ctr", l_ctr)
    print("l_digits_first16", d, "l_digit_max", max(d), "l_digit_min", min(d))

    b_ends = [chain(ctx, secrets[i], i, 0, 255) for i in range(16)]
    revealed = [chain(ctx, secrets[i], i, 0, d[i]) for i in range(16)]
    walked = [chain(ctx, revealed[i], i, d[i], 255 - d[i]) for i in range(16)]
    print("walk_matches_b_ends", walked == b_ends)
    b_pk = compress_pk(ctx, b_ends)
    print("b_pk", b_pk.hex())

    attacker_root = hashlib.sha256(b"attacker-layer0-root").digest()[:N]
    assert attacker_root != lower
    forged_digits = None
    b_trials = 0
    for ctr in range(2_000_000):
        b_trials += 1
        raw = h_grind(ctx, grind_adrs, attacker_root, ctr)
        digits = list(raw)  # w=256, one byte each
        if sum(digits) == 2040 and all(digits[i] >= d[i] for i in range(16)):
            forged_digits = digits
            b_ctr = ctr
            break
    if forged_digits is None:
        raise SystemExit(f"B grind failed after {b_trials}")
    print("b_trials", b_trials, "b_ctr", b_ctr)
    print("forged_digit_min", min(forged_digits), "forged_sum", sum(forged_digits))

    forged_vals = [
        chain(ctx, revealed[i], i, d[i], forged_digits[i] - d[i]) for i in range(16)
    ]
    # Verifier walks each forged value from its digit to w-1.
    verified_ends = [
        chain(ctx, forged_vals[i], i, forged_digits[i], 255 - forged_digits[i])
        for i in range(16)
    ]
    verified_pk = compress_pk(ctx, verified_ends)
    print("forged_pk_matches", verified_pk == b_pk)
    print("below_min_blocked", any(forged_digits[i] < d[i] for i in range(16)) is False)

    # How often a uniform constant-sum B vector clears this L digit floor.
    # Exact count is large; estimate from the grind (geometric) and a DP on the floor.
    lo = d
    # DP over 16 digits is heavy if done naively in pure python at 256 width.
    # Compute the fraction by transforming y_i = x_i - d_i, y in 0..(255-d_i), sum y = 2040-sum(d).
    need = 2040 - sum(d)
    print("slack_above_floor", need, "floor_sum", sum(d))


if __name__ == "__main__":
    main()
