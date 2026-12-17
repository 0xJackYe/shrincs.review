#!/usr/bin/env python3
"""Clean-room verification of RFC 9496 decaf448 MAP element-derivation vectors.

Usage:
  python3 -I map_vectors_check.py path/to/draft-irtf-cfrg-ristretto255-decaf448.md
"""
import hashlib
import re
import sys

P448 = (1 << 448) - (1 << 224) - 1
D = (-39081) % P448
ONE_MINUS_D = (1 - D) % P448
ONE_MINUS_TWO_D = (1 - 2 * D) % P448
SQRT_MINUS_D = 98944233647732219769177004876929019128417576295529901074099889598043702116001257856802131563896515373927712232092845883226922417596214
INVSQRT_MINUS_D = 315019913931389607337177038330951043522456072897266928557328499619017160722351061360252776265186336876723201881398623946864393857820716
P255 = (1 << 255) - 19


def ct_abs(x: int) -> int:
    x %= P448
    return (-x) % P448 if (x & 1) else x


def sqrt_ratio_m1(u: int, v: int) -> tuple[bool, int]:
    u %= P448
    v %= P448
    r = (u * pow((u * v) % P448, (P448 - 3) // 4, P448)) % P448
    was_square = ((v * r * r) % P448) == u
    return was_square, ct_abs(r)


def ed_add(p1: tuple[int, int, int, int], p2: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
    x1, y1, z1, t1 = p1
    x2, y2, z2, t2 = p2
    a = (x1 * x2) % P448
    b = (y1 * y2) % P448
    c = (D * t1 * t2) % P448
    dp = (z1 * z2) % P448
    e = (((x1 + y1) * (x2 + y2)) - a - b) % P448
    f = (dp - c) % P448
    g = (dp + c) % P448
    h = (b - a) % P448
    return ((e * f) % P448, (g * h) % P448, (f * g) % P448, (e * h) % P448)


def encode_decaf(pt: tuple[int, int, int, int]) -> bytes:
    x0, _, z0, t0 = pt
    u1 = ((x0 + t0) * (x0 - t0)) % P448
    _, invsqrt = sqrt_ratio_m1(1, (u1 * ONE_MINUS_D * x0 * x0) % P448)
    ratio = ct_abs((invsqrt * u1 * SQRT_MINUS_D) % P448)
    u2 = (INVSQRT_MINUS_D * ratio * z0 - t0) % P448
    s = ct_abs((ONE_MINUS_D * invsqrt * x0 * u2) % P448)
    return s.to_bytes(56, "little")


def decaf_map(b56: bytes, *, reject_noncanon: bool = False, mask_top_bit: bool = False) -> tuple[int, int, int, int]:
    assert len(b56) == 56
    buf = bytearray(b56)
    if mask_top_bit:
        buf[55] &= 0x7F
    r_int = int.from_bytes(buf, "little")
    if reject_noncanon and r_int >= P448:
        raise ValueError("rejected non-canonical r >= p")
    t = r_int % P448
    r = (-t * t) % P448
    u0 = (D * (r - 1)) % P448
    u1 = ((u0 + 1) * (u0 - r)) % P448
    was_square, v = sqrt_ratio_m1(ONE_MINUS_TWO_D, ((r + 1) * u1) % P448)
    v_prime = v if was_square else (t * v) % P448
    sgn = 1 if was_square else (-1) % P448
    s = (v_prime * (r + 1)) % P448
    w0 = (2 * ct_abs(s)) % P448
    w1 = (s * s + 1) % P448
    w2 = (s * s - 1) % P448
    w3 = (v_prime * s * (r - 1) * ONE_MINUS_TWO_D + sgn) % P448
    return ((w0 * w3) % P448, (w2 * w1) % P448, (w1 * w3) % P448, (w0 * w2) % P448)


def from_uniform(b112: bytes, **kw: bool) -> bytes:
    return encode_decaf(ed_add(decaf_map(b112[:56], **kw), decaf_map(b112[56:], **kw)))


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: map_vectors_check.py <draft-irtf-cfrg-ristretto255-decaf448.md>")
    raw = open(sys.argv[1], "rb").read()
    git_blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    print(f"Input file git-blob SHA-1: {git_blob}")
    txt = raw.decode("utf-8")

    # 1. Inspect decaf448 uniform-byte-string vectors (lines 1151-1205)
    b3_start = txt.index("## Group elements from uniform byte strings")
    b3 = txt[b3_start:]
    pairs = re.findall(r"I:\s*([0-9a-f\s]+?)\nO:\s*([0-9a-f\s]+?)(?:\n\n|\n```)", b3)
    assert len(pairs) == 7, f"expected 7 decaf448 vectors, got {len(pairs)}"

    pass_conform = 0
    pass_reject_noncanon = 0
    pass_mask_msb = 0
    noncanon_halves = 0
    msb_set_halves = 0
    max_top_byte = 0

    print("\n=== decaf448 uniform-byte-string vectors (7 vectors, 14 halves) ===")
    for idx, (inp_s, out_s) in enumerate(pairs, 1):
        b_in = bytes.fromhex(re.sub(r"\s+", "", inp_s))
        b_out = bytes.fromhex(re.sub(r"\s+", "", out_s))
        assert len(b_in) == 112 and len(b_out) == 56
        h1, h2 = b_in[:56], b_in[56:]
        r1 = int.from_bytes(h1, "little")
        r2 = int.from_bytes(h2, "little")
        for h, rv in ((h1, r1), (h2, r2)):
            if rv >= P448:
                noncanon_halves += 1
            if h[55] & 0x80:
                msb_set_halves += 1
            max_top_byte = max(max_top_byte, h[55])
        print(f"  V{idx}: half1>=p={r1 >= P448} (byte55=0x{h1[55]:02x}), half2>=p={r2 >= P448} (byte55=0x{h2[55]:02x})")
        if from_uniform(b_in) == b_out:
            pass_conform += 1
        try:
            if from_uniform(b_in, reject_noncanon=True) == b_out:
                pass_reject_noncanon += 1
        except ValueError:
            pass
        if from_uniform(b_in, mask_top_bit=True) == b_out:
            pass_mask_msb += 1

    print(f"\nSummary on decaf448 uniform-byte-string vectors:")
    print(f"  non-canonical halves (r >= p):     {noncanon_halves}/14 (max top byte: 0x{max_top_byte:02x})")
    print(f"  halves with bit 447 set:           {msb_set_halves}/14")
    print(f"  conforming MAP passes:             {pass_conform}/7")
    print(f"  buggy MAP (rejects r >= p) passes: {pass_reject_noncanon}/7")
    print(f"  buggy MAP (masks bit 447) passes:  {pass_mask_msb}/7")

    # 2. Contrast with ristretto255 equivalence-class vectors (lines 977-991)
    eq_start = txt.index("The following element derivation function inputs all produce")
    eq_end = txt.index("## Square root of a ratio", eq_start)
    a3_eq = txt[eq_start:eq_end]
    r255_blocks = re.findall(r"I:\s*([0-9a-f]{64})\s+([0-9a-f]{64})", a3_eq)
    assert len(r255_blocks) == 4, f"expected 4 ristretto255 eq vectors, got {len(r255_blocks)}"
    print(f"\n=== ristretto255 equivalence-class vectors (contrast: {len(r255_blocks)} inputs) ===")
    for idx, (h1_hex, h2_hex) in enumerate(r255_blocks, 1):
        r1 = int.from_bytes(bytes.fromhex(h1_hex), "little")
        r2 = int.from_bytes(bytes.fromhex(h2_hex), "little")
        r1m = r1 & ((1 << 255) - 1)
        r2m = r2 & ((1 << 255) - 1)
        print(
            f"  R{idx}: h1_masked>=p255={r1m >= P255} (msb={r1 >> 255}, mod_p={r1m % P255}), "
            f"h2_masked>=p255={r2m >= P255} (msb={r2 >> 255}, mod_p={r2m % P255})"
        )

    # 3. Concrete proposed decaf448 equivalence-class vectors
    def b56(n: int) -> bytes:
        return n.to_bytes(56, "little")

    noncanon_count = (1 << 448) - P448
    print(f"\nNon-canonical 56-byte range [p, 2^448 - 1]: {noncanon_count} = 2^224 + 1 values")
    eq_pairs = [
        ("canonical (2, 2^224)", b56(2) + b56(1 << 224)),
        ("half1 non-canonical (p+2, 2^224)", b56(P448 + 2) + b56(1 << 224)),
        ("half2 non-canonical (2, 2^448-1)", b56(2) + b56((1 << 448) - 1)),
        ("both non-canonical (p+2, 2^448-1)", b56(P448 + 2) + b56((1 << 448) - 1)),
    ]
    outs = [from_uniform(inp) for _, inp in eq_pairs]
    assert len(set(outs)) == 1
    print("Proposed decaf448 equivalence class (all 4 map to the same non-identity output):")
    print(f"  Common O: {outs[0].hex()}")
    for label, inp in eq_pairs:
        rejected = False
        try:
            from_uniform(inp, reject_noncanon=True)
        except ValueError:
            rejected = True
        print(f"  - {label}: reject_noncanon_fails={rejected}")

    p_out = from_uniform(b56(P448) + b56((1 << 448) - 1))
    z_out = from_uniform(b56(0) + b56(1 << 224))
    assert p_out == z_out
    print(f"Boundary check (p, 2^448-1) == (0, 2^224): {p_out.hex()}")


if __name__ == "__main__":
    main()
