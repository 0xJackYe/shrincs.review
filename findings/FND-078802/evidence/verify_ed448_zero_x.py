#!/usr/bin/env python3
"""Clean-room verification of OpenSSL Ed448 zero-x decoding (y = 1 and y = -1).

Models RFC 8032 Section 5.2 Ed448 alongside OpenSSL's pinned implementation
(openssl/openssl ab056904134ab9f6e6b624426531e3331ce46e5e,
crypto/ec/curve448/curve448.c L320-377 and f_generic.c L167-199).
Pure Python standard library only; no upstream C code is compiled or run.
"""

import hashlib

P = (1 << 448) - (1 << 224) - 1
EDWARDS_D = (-39081) % P
TWISTED_D = (-39082) % P
L = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885

# RFC 8032 Section 5.2 base point B on x^2 + y^2 = 1 + EDWARDS_D * x^2 * y^2
BX = 224580040295924300187604334099896036246789641632564134246125461686950415467406032909029192869357953282578032075146446173674602635247710
BY = 298819210078481492676017930443930673437544040154080242095928241372331506189835876003536878655418784733982303233503462500531545062832660
B = (BX, BY)
IDENTITY = (0, 1)
TWO_TORSION = (0, P - 1)


def inv(x: int) -> int:
    return pow(x % P, P - 2, P)


def ed448_add(p1: tuple[int, int], p2: tuple[int, int]) -> tuple[int, int]:
    x1, y1 = p1
    x2, y2 = p2
    dx = (EDWARDS_D * x1 * x2 * y1 * y2) % P
    x3 = ((x1 * y2 + x2 * y1) * inv((1 + dx) % P)) % P
    y3 = ((y1 * y2 - x1 * x2) * inv((1 - dx) % P)) % P
    return (x3, y3)


def ed448_scalarmul(pt: tuple[int, int], k: int) -> tuple[int, int]:
    acc = IDENTITY
    cur = pt
    n = k
    while n > 0:
        if n & 1:
            acc = ed448_add(acc, cur)
        cur = ed448_add(cur, cur)
        n >>= 1
    return acc


def on_ed448(pt: tuple[int, int]) -> bool:
    x, y = pt
    return (x * x + y * y) % P == (1 + EDWARDS_D * x * x * y * y) % P


def ed448_encode(pt: tuple[int, int]) -> bytes:
    x, y = pt
    b = bytearray(y.to_bytes(57, "little"))
    if x & 1:
        b[56] |= 0x80
    return bytes(b)


def rfc8032_decode(enc: bytes) -> tuple[int, int] | None:
    """RFC 8032 Section 5.2.3 point decoding."""
    if len(enc) != 57:
        return None
    if (enc[56] & 0x7F) != 0:
        return None
    x0 = (enc[56] >> 7) & 1
    y = int.from_bytes(enc[:56], "little")
    if y >= P:
        return None
    u = (y * y - 1) % P
    v = (EDWARDS_D * y * y - 1) % P
    if u == 0:
        return None if x0 == 1 else (0, y)
    # p = 3 mod 4 => (u/v)^((p+1)/4) via t = (u*v)^((p-3)/4), x = u*v*t ? No: u^3*v * (u^5*v^3)^((p-3)/4)
    # RFC 8032 Section 5.2.3 explicitly uses x = (u / v)^((p + 1) / 4) when u != 0:
    inv_v = pow(v, P - 2, P)
    x = pow((u * inv_v) % P, (P + 1) // 4, P)
    if (v * x * x) % P != u:
        return None
    if (x & 1) != x0:
        x = (-x) % P
    return (x, y)


def ossl_gf_isr(x: int) -> tuple[int, int]:
    """Exact exponent model of crypto/ec/curve448/f_generic.c gf_isr (L167-199).

    Computes L1 = x^((p-3)/4) and L0 = L1^2 * x, returning (L1, 1 if L0 == 1 else 0).
    For x = 0: L1 = 0, L0 = 0 != 1, so mask = 0 (C448_FAILURE).
    """
    x_mod = x % P
    l1 = pow(x_mod, (P - 3) // 4, P) if x_mod != 0 else 0
    l0 = (l1 * l1 * x_mod) % P
    return l1, (1 if l0 == 1 else 0)


def ossl_point_valid_twisted(X: int, Y: int, Z: int, T: int) -> bool:
    """Model of curve448.c ossl_curve448_point_valid (L199-221) on a=-1, d=TWISTED_D."""
    cond1 = (X * Y) % P == (Z * T) % P
    cond2 = (Y * Y - X * X) % P == (Z * Z + TWISTED_D * T * T) % P
    cond3 = (Z % P) != 0
    return cond1 and cond2 and cond3


def ossl_decode_like_eddsa_and_mul_by_ratio(
    enc: bytes, apply_zero_x_fix: bool = False
) -> dict:
    """Model of curve448.c L320-377."""
    enc2 = bytearray(enc)
    low = 1 if (enc2[56] & 0x80) else 0
    enc2[56] &= 0x7F

    y = int.from_bytes(enc2[:56], "little")
    succ_deser = 1 if y < P else 0
    succ_pad = 1 if enc2[56] == 0 else 0

    y2 = (y * y) % P
    num = (1 - y2) % P          # p->z before isogeny
    dy2 = (EDWARDS_D * y2) % P
    denom = (1 - dy2) % P       # p->t before isogeny
    prod = (num * denom) % P    # p->x before isogeny

    t_isr, succ_isr = ossl_gf_isr(prod)
    if apply_zero_x_fix:
        succ_isr_effective = succ_isr | (1 if (num == 0 and low == 0) else 0)
    else:
        succ_isr_effective = succ_isr

    succ = succ_deser & succ_pad & succ_isr_effective

    x = (t_isr * num) % P
    if (x & 1) ^ low:
        x = (-x) % P
    z = 1

    # 4-isogeny (curve448.c L353-366)
    c = (x * x) % P
    a = (y * y) % P
    d = (c + a) % P
    t = (y + x) % P
    b = ((t * t) - d) % P
    t = (a - c) % P
    z = 2
    a = (z - d) % P
    X = (a * b) % P
    Z = (t * a) % P
    Y = (t * d) % P
    T = (b * d) % P

    return {
        "succ": bool(succ),
        "succ_deser": bool(succ_deser),
        "succ_pad": bool(succ_pad),
        "succ_isr": bool(succ_isr),
        "low": low,
        "num": num,
        "prod": prod,
        "isogeny_out": (X, Y, Z, T),
        "isogeny_valid_twisted": ossl_point_valid_twisted(X, Y, Z, T),
    }


def shake256_scalar(dom_tag: bytes) -> int:
    digest = hashlib.shake_256(dom_tag).digest(114)
    return int.from_bytes(digest, "little") % L


def keypair_from_seed(seed: bytes) -> tuple[int, bytes, tuple[int, int]]:
    h = hashlib.shake_256(seed).digest(114)
    a_buf = bytearray(h[:57])
    a_buf[0] &= 0xFC
    a_buf[55] |= 0x80
    a_buf[56] = 0
    s = int.from_bytes(a_buf, "little")
    A = ed448_scalarmul(B, s)
    return s, ed448_encode(A), A


def main() -> None:
    assert on_ed448(B)
    assert on_ed448(IDENTITY)
    assert on_ed448(TWO_TORSION)
    assert ed448_scalarmul(B, L) == IDENTITY

    # RFC 8032 Section 7.4 test vector 1 seed/keypair
    seed = bytes.fromhex(
        "6c82a562cb808d10d632be89c8513ebf6c929f34ddfa8c9f63c9960ef6e348a3"
        "528c8a3fcc2f044e39a3fc5b94492f8f032e7549a20098f95b"
    )
    expected_pk = (
        "5fd7449b59b461fd2ce787ec616ad46a1da1342485a70e1f8a0ea75d80e96778"
        "edf124769b46c7061bd6783df1e50f6cd1fa1abeafe8256180"
    )
    s, pk_bytes, A = keypair_from_seed(seed)
    assert pk_bytes.hex() == expected_pk, f"Unexpected pk: {pk_bytes.hex()}"

    msg = b""
    dom2_prefix = b"SigEd448\x00\x00"  # phflag=0, context=b""

    for label, R in [("identity (0, 1)", IDENTITY), ("2-torsion (0, -1)", TWO_TORSION)]:
        R_enc = ed448_encode(R)
        k = shake256_scalar(dom2_prefix + R_enc + pk_bytes + msg)
        S = (k * s) % L
        assert 0 <= S < L
        S_enc = S.to_bytes(57, "little")
        sig = R_enc + S_enc
        assert len(sig) == 114

        # Verify RFC 8032 Equations
        lhs_strict = ed448_scalarmul(B, S)
        rhs_strict = ed448_add(R, ed448_scalarmul(A, k))
        strict_ok = lhs_strict == rhs_strict

        lhs_cof = ed448_scalarmul(B, (4 * S) % L)
        rhs_cof = ed448_scalarmul(rhs_strict, 4)
        cof_ok = lhs_cof == rhs_cof

        assert cof_ok, f"Cofactored check failed for {label}"
        if R == IDENTITY:
            assert strict_ok, "Strict check should also hold for R=(0,1)"

        rfc_dec = rfc8032_decode(R_enc)
        ossl_dec = ossl_decode_like_eddsa_and_mul_by_ratio(R_enc, apply_zero_x_fix=False)
        ossl_fixed = ossl_decode_like_eddsa_and_mul_by_ratio(R_enc, apply_zero_x_fix=True)

        assert rfc_dec == R
        assert ossl_dec["succ"] is False
        assert ossl_dec["succ_deser"] is True and ossl_dec["succ_pad"] is True
        assert ossl_dec["succ_isr"] is False and ossl_dec["prod"] == 0
        # 4-isogeny already collapses cleanly to twisted identity (0, 1, 1, 0)
        assert ossl_dec["isogeny_out"] == (0, 1, 1, 0)
        assert ossl_dec["isogeny_valid_twisted"] is True
        assert ossl_fixed["succ"] is True

        print(f"=== Witness: R = {label} ===")
        print(f"pk_hex       : {pk_bytes.hex()}")
        print(f"R_enc_hex    : {R_enc.hex()}")
        print(f"S_enc_hex    : {S_enc.hex()}")
        print(f"sig_hex      : {sig.hex()}")
        print(f"rfc8032_dec  : ACCEPTED {rfc_dec == R}")
        print(f"strict_eq    : {strict_ok}, cofactored_eq: {cof_ok}")
        print(
            f"ossl_decode  : succ={ossl_dec['succ']} "
            f"(deser={ossl_dec['succ_deser']}, pad={ossl_dec['succ_pad']}, gf_isr={ossl_dec['succ_isr']})"
        )
        print(f"4-isogeny_pt : {ossl_dec['isogeny_out']} valid_twisted={ossl_dec['isogeny_valid_twisted']}")
        print(f"with_fix     : succ={ossl_fixed['succ']}")

    # Negative/non-buggy boundary checks (for companion null-result verification)
    # 1. Zero-x with sign bit low=1 must remain rejected per RFC 8032 Section 5.2.3
    for y_val, name in [(1, "y=1,low=1"), (P - 1, "y=-1,low=1")]:
        bad = bytearray(y_val.to_bytes(57, "little"))
        bad[56] = 0x80
        assert rfc8032_decode(bytes(bad)) is None
        assert ossl_decode_like_eddsa_and_mul_by_ratio(bytes(bad), apply_zero_x_fix=False)["succ"] is False
        assert ossl_decode_like_eddsa_and_mul_by_ratio(bytes(bad), apply_zero_x_fix=True)["succ"] is False
        print(f"Sanity reject ({name}): RFC8032=None, OpenSSL=False, Fixed=False")

    # 2. Order-4 points y=0 with low in {0, 1} succeed in OpenSSL and map to identity projectively (0, -1, -1, 0) ~ (0, 1, 1, 0)
    for sign_byte, name in [(0x00, "y=0,low=0"), (0x80, "y=0,low=1")]:
        enc_ord4 = bytes([0] * 56 + [sign_byte])
        dec4 = ossl_decode_like_eddsa_and_mul_by_ratio(enc_ord4)
        X4, Y4, Z4, T4 = dec4["isogeny_out"]
        assert dec4["succ"] is True and dec4["isogeny_valid_twisted"] is True
        assert X4 == 0 and T4 == 0 and Z4 != 0 and Y4 == Z4
        assert rfc8032_decode(enc_ord4) is not None
        print(f"Sanity accept ({name}): succ={dec4['succ']}, Y==Z!=0={Y4 == Z4 != 0}, X==T==0={X4 == T4 == 0}")

    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
