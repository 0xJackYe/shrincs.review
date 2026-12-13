#!/usr/bin/env python3
"""Independent verification of TASK-003354 / FND-001271.

Verifies two properties of shrincsnet/bdk-dev crates/p521 (PIN-R1-net-wallet,
commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab) against shrincsnet/bitcoin-dev
src/crypto/p521.cpp (PIN-R1-net-node, commit d8b78453361927175ce9c3c4465bd9294659f26a)
and RustCrypto p521 v0.13.3 (commit 24e3306c1aea26ab1b1a565efca066574059ca18):

1. Non-canonical 66-byte x-coordinate rejection (bytes[0] & 0xfe != 0 and x == p):
   Both implementations reject every 66-byte input with integer value >= p = 2^521 - 1.
2. Even-y square-root parity selection in lift_x:
   p521 0.13.3 FieldElement::is_odd reads raw limb 0 bit 0 without modulo-p reduction.
   Whenever fiat_p521_carry_square leaves beta = alpha^(2^519) in non-canonical tight
   form eval(beta) = y_canon + p (possible up to the exact carry bound 16 * 2^58 = 2^62),
   p being odd inverts parity, causing crates/p521::lift_x to return the odd-y point -P
   while bitcoin-dev LiftX normalizes before IsOdd and returns the even-y point +P.
"""

P = (1 << 521) - 1
B = int(
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e1"
    "56193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00",
    16,
)
M58 = (1 << 58) - 1
M57 = (1 << 57) - 1


def eval_fe(limbs):
    return sum(limbs[i] << (58 * i) for i in range(9))


def from_canonical_int(v):
    assert 0 <= v < P
    return [(v >> (58 * i)) & (M57 if i == 8 else M58) for i in range(9)]


def fiat_p521_carry_mul(arg1, arg2):
    """Exact port of fiat_p521_carry_mul in p521/src/arithmetic/field/p521_64.rs."""
    x1 = arg1[8] * (arg2[8] * 2)
    x2 = arg1[8] * (arg2[7] * 2)
    x3 = arg1[8] * (arg2[6] * 2)
    x4 = arg1[8] * (arg2[5] * 2)
    x5 = arg1[8] * (arg2[4] * 2)
    x6 = arg1[8] * (arg2[3] * 2)
    x7 = arg1[8] * (arg2[2] * 2)
    x8 = arg1[8] * (arg2[1] * 2)
    x9 = arg1[7] * (arg2[8] * 2)
    x10 = arg1[7] * (arg2[7] * 2)
    x11 = arg1[7] * (arg2[6] * 2)
    x12 = arg1[7] * (arg2[5] * 2)
    x13 = arg1[7] * (arg2[4] * 2)
    x14 = arg1[7] * (arg2[3] * 2)
    x15 = arg1[7] * (arg2[2] * 2)
    x16 = arg1[6] * (arg2[8] * 2)
    x17 = arg1[6] * (arg2[7] * 2)
    x18 = arg1[6] * (arg2[6] * 2)
    x19 = arg1[6] * (arg2[5] * 2)
    x20 = arg1[6] * (arg2[4] * 2)
    x21 = arg1[6] * (arg2[3] * 2)
    x22 = arg1[5] * (arg2[8] * 2)
    x23 = arg1[5] * (arg2[7] * 2)
    x24 = arg1[5] * (arg2[6] * 2)
    x25 = arg1[5] * (arg2[5] * 2)
    x26 = arg1[5] * (arg2[4] * 2)
    x27 = arg1[4] * (arg2[8] * 2)
    x28 = arg1[4] * (arg2[7] * 2)
    x29 = arg1[4] * (arg2[6] * 2)
    x30 = arg1[4] * (arg2[5] * 2)
    x31 = arg1[3] * (arg2[8] * 2)
    x32 = arg1[3] * (arg2[7] * 2)
    x33 = arg1[3] * (arg2[6] * 2)
    x34 = arg1[2] * (arg2[8] * 2)
    x35 = arg1[2] * (arg2[7] * 2)
    x36 = arg1[1] * (arg2[8] * 2)
    x37 = arg1[8] * arg2[0]
    x38 = arg1[7] * arg2[1]
    x39 = arg1[7] * arg2[0]
    x40 = arg1[6] * arg2[2]
    x41 = arg1[6] * arg2[1]
    x42 = arg1[6] * arg2[0]
    x43 = arg1[5] * arg2[3]
    x44 = arg1[5] * arg2[2]
    x45 = arg1[5] * arg2[1]
    x46 = arg1[5] * arg2[0]
    x47 = arg1[4] * arg2[4]
    x48 = arg1[4] * arg2[3]
    x49 = arg1[4] * arg2[2]
    x50 = arg1[4] * arg2[1]
    x51 = arg1[4] * arg2[0]
    x52 = arg1[3] * arg2[5]
    x53 = arg1[3] * arg2[4]
    x54 = arg1[3] * arg2[3]
    x55 = arg1[3] * arg2[2]
    x56 = arg1[3] * arg2[1]
    x57 = arg1[3] * arg2[0]
    x58 = arg1[2] * arg2[6]
    x59 = arg1[2] * arg2[5]
    x60 = arg1[2] * arg2[4]
    x61 = arg1[2] * arg2[3]
    x62 = arg1[2] * arg2[2]
    x63 = arg1[2] * arg2[1]
    x64 = arg1[2] * arg2[0]
    x65 = arg1[1] * arg2[7]
    x66 = arg1[1] * arg2[6]
    x67 = arg1[1] * arg2[5]
    x68 = arg1[1] * arg2[4]
    x69 = arg1[1] * arg2[3]
    x70 = arg1[1] * arg2[2]
    x71 = arg1[1] * arg2[1]
    x72 = arg1[1] * arg2[0]
    x73 = arg1[0] * arg2[8]
    x74 = arg1[0] * arg2[7]
    x75 = arg1[0] * arg2[6]
    x76 = arg1[0] * arg2[5]
    x77 = arg1[0] * arg2[4]
    x78 = arg1[0] * arg2[3]
    x79 = arg1[0] * arg2[2]
    x80 = arg1[0] * arg2[1]
    x81 = arg1[0] * arg2[0]
    x82 = x81 + x36 + x35 + x33 + x30 + x26 + x21 + x15 + x8
    x83 = x82 >> 58
    x84 = x82 & M58
    x85 = x73 + x65 + x58 + x52 + x47 + x43 + x40 + x38 + x37
    x86 = x74 + x66 + x59 + x53 + x48 + x44 + x41 + x39 + x1
    x87 = x75 + x67 + x60 + x54 + x49 + x45 + x42 + x9 + x2
    x88 = x76 + x68 + x61 + x55 + x50 + x46 + x16 + x10 + x3
    x89 = x77 + x69 + x62 + x56 + x51 + x22 + x17 + x11 + x4
    x90 = x78 + x70 + x63 + x57 + x27 + x23 + x18 + x12 + x5
    x91 = x79 + x71 + x64 + x31 + x28 + x24 + x19 + x13 + x6
    x92 = x80 + x72 + x34 + x32 + x29 + x25 + x20 + x14 + x7
    x93 = x83 + x92
    x94, x95 = x93 >> 58, x93 & M58
    x96 = x94 + x91
    x97, x98 = x96 >> 58, x96 & M58
    x99 = x97 + x90
    x100, x101 = x99 >> 58, x99 & M58
    x102 = x100 + x89
    x103, x104 = x102 >> 58, x102 & M58
    x105 = x103 + x88
    x106, x107 = x105 >> 58, x105 & M58
    x108 = x106 + x87
    x109, x110 = x108 >> 58, x108 & M58
    x111 = x109 + x86
    x112, x113 = x111 >> 58, x111 & M58
    x114 = x112 + x85
    x115, x116 = x114 >> 57, x114 & M57
    x117 = x84 + x115
    x118, x119 = x117 >> 58, x117 & M58
    x120 = x118 + x95
    x121, x122 = x120 >> 58, x120 & M58
    x123 = x121 + x98
    return [x119, x122, x123, x101, x104, x107, x110, x113, x116]


def fiat_p521_carry_square(arg1):
    """Exact port of fiat_p521_carry_square in p521/src/arithmetic/field/p521_64.rs."""
    x1 = arg1[8]
    x2 = x1 * 2
    x3 = arg1[8] * 2
    x4 = arg1[7]
    x5 = x4 * 2
    x6 = arg1[7] * 2
    x7 = arg1[6]
    x8 = x7 * 2
    x9 = arg1[6] * 2
    x10 = arg1[5]
    x11 = x10 * 2
    x12 = arg1[5] * 2
    x13 = arg1[4] * 2
    x14 = arg1[3] * 2
    x15 = arg1[2] * 2
    x16 = arg1[1] * 2
    x17 = arg1[8] * (x1 * 2)
    x18 = arg1[7] * (x2 * 2)
    x19 = arg1[7] * (x4 * 2)
    x20 = arg1[6] * (x2 * 2)
    x21 = arg1[6] * (x5 * 2)
    x22 = arg1[6] * (x7 * 2)
    x23 = arg1[5] * (x2 * 2)
    x24 = arg1[5] * (x5 * 2)
    x25 = arg1[5] * (x8 * 2)
    x26 = arg1[5] * (x10 * 2)
    x27 = arg1[4] * (x2 * 2)
    x28 = arg1[4] * (x5 * 2)
    x29 = arg1[4] * (x8 * 2)
    x30 = arg1[4] * (x11 * 2)
    x31 = arg1[4] * arg1[4]
    x32 = arg1[3] * (x2 * 2)
    x33 = arg1[3] * (x5 * 2)
    x34 = arg1[3] * (x8 * 2)
    x35 = arg1[3] * x12
    x36 = arg1[3] * x13
    x37 = arg1[3] * arg1[3]
    x38 = arg1[2] * (x2 * 2)
    x39 = arg1[2] * (x5 * 2)
    x40 = arg1[2] * x9
    x41 = arg1[2] * x12
    x42 = arg1[2] * x13
    x43 = arg1[2] * x14
    x44 = arg1[2] * arg1[2]
    x45 = arg1[1] * (x2 * 2)
    x46 = arg1[1] * x6
    x47 = arg1[1] * x9
    x48 = arg1[1] * x12
    x49 = arg1[1] * x13
    x50 = arg1[1] * x14
    x51 = arg1[1] * x15
    x52 = arg1[1] * arg1[1]
    x53 = arg1[0] * x3
    x54 = arg1[0] * x6
    x55 = arg1[0] * x9
    x56 = arg1[0] * x12
    x57 = arg1[0] * x13
    x58 = arg1[0] * x14
    x59 = arg1[0] * x15
    x60 = arg1[0] * x16
    x61 = arg1[0] * arg1[0]
    x62 = x61 + x45 + x39 + x34 + x30
    x63, x64 = x62 >> 58, x62 & M58
    x65 = x53 + x46 + x40 + x35 + x31
    x66 = x54 + x47 + x41 + x36 + x17
    x67 = x55 + x48 + x42 + x37 + x18
    x68 = x56 + x49 + x43 + x20 + x19
    x69 = x57 + x50 + x44 + x23 + x21
    x70 = x58 + x51 + x27 + x24 + x22
    x71 = x59 + x52 + x32 + x28 + x25
    x72 = x60 + x38 + x33 + x29 + x26
    x73 = x63 + x72
    x74, x75 = x73 >> 58, x73 & M58
    x76 = x74 + x71
    x77, x78 = x76 >> 58, x76 & M58
    x79 = x77 + x70
    x80, x81 = x79 >> 58, x79 & M58
    x82 = x80 + x69
    x83, x84 = x82 >> 58, x82 & M58
    x85 = x83 + x68
    x86, x87 = x85 >> 58, x85 & M58
    x88 = x86 + x67
    x89, x90 = x88 >> 58, x88 & M58
    x91 = x89 + x66
    x92, x93 = x91 >> 58, x91 & M58
    x94 = x92 + x65
    x95, x96 = x94 >> 57, x94 & M57
    x97 = x64 + x95
    x98, x99 = x97 >> 58, x97 & M58
    x100 = x98 + x75
    x101, x102 = x100 >> 58, x100 & M58
    x103 = x101 + x78
    return [x99, x102, x103, x81, x84, x87, x90, x93, x96]


def fiat_p521_carry_add(arg1, arg2):
    x1 = arg1[0] + arg2[0]
    x2 = (x1 >> 58) + arg1[1] + arg2[1]
    x3 = (x2 >> 58) + arg1[2] + arg2[2]
    x4 = (x3 >> 58) + arg1[3] + arg2[3]
    x5 = (x4 >> 58) + arg1[4] + arg2[4]
    x6 = (x5 >> 58) + arg1[5] + arg2[5]
    x7 = (x6 >> 58) + arg1[6] + arg2[6]
    x8 = (x7 >> 58) + arg1[7] + arg2[7]
    x9 = (x8 >> 58) + arg1[8] + arg2[8]
    x10 = (x1 & M58) + (x9 >> 57)
    x11 = (x10 >> 58) + (x2 & M58)
    x12, x13 = x10 & M58, x11 & M58
    x14 = (x11 >> 58) + (x3 & M58)
    return [x12, x13, x14, x4 & M58, x5 & M58, x6 & M58, x7 & M58, x8 & M58, x9 & M57]


def fiat_p521_carry_opp(arg1):
    x1 = 0x7FFFFFFFFFFFFFE - arg1[0]
    x2 = (x1 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[1])
    x3 = (x2 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[2])
    x4 = (x3 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[3])
    x5 = (x4 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[4])
    x6 = (x5 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[5])
    x7 = (x6 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[6])
    x8 = (x7 >> 58) + (0x7FFFFFFFFFFFFFE - arg1[7])
    x9 = (x8 >> 58) + (0x3FFFFFFFFFFFFFE - arg1[8])
    x10 = (x1 & M58) + (x9 >> 57)
    x11 = (x10 >> 58) + (x2 & M58)
    x12, x13 = x10 & M58, x11 & M58
    x14 = (x11 >> 58) + (x3 & M58)
    return [x12, x13, x14, x4 & M58, x5 & M58, x6 & M58, x7 & M58, x8 & M58, x9 & M57]


EQUATION_A = fiat_p521_carry_opp(from_canonical_int(3))
EQUATION_B = from_canonical_int(B)


def rust_lift_x_bytes(x_bytes):
    """Models crates/p521::lift_x + p521 0.13.3 AffinePoint::decompress(x, 0)."""
    if len(x_bytes) != 66:
        return None
    x_int = int.from_bytes(x_bytes, "big")  # FieldBytesEncoding::decode_field_bytes -> U576
    if not (x_int < P):  # FieldElement::from_uint: uint.ct_lt(&MODULUS)
        return None
    x = from_canonical_int(x_int)
    alpha = fiat_p521_carry_add(
        fiat_p521_carry_add(
            fiat_p521_carry_mul(fiat_p521_carry_mul(x, x), x),
            fiat_p521_carry_mul(EQUATION_A, x),
        ),
        EQUATION_B,
    )
    beta = fiat_p521_carry_square(alpha)
    for _ in range(518):
        beta = fiat_p521_carry_square(beta)
    if (eval_fe(fiat_p521_carry_square(beta)) % P) != (eval_fe(alpha) % P):
        return None
    # p521 v0.13.3 FieldElement::is_odd(&self): Choice::from(self.0[0] as u8 & 1)
    beta_is_odd_buggy = beta[0] & 1
    y = beta if beta_is_odd_buggy == 0 else fiat_p521_carry_opp(beta)
    # point.x()[..] == *x
    x_reencoded = (eval_fe(x) % P).to_bytes(66, "big")
    if x_reencoded != x_bytes:
        return None
    return (x_int, eval_fe(y) % P, beta)


def node_lift_x_bytes(x_bytes):
    """Models shrincsnet/bitcoin-dev src/crypto/p521.cpp FeFromBytes + LiftX."""
    if len(x_bytes) != 66 or x_bytes[0] > 1:
        return None
    x_int = int.from_bytes(x_bytes, "big")
    if x_int == P:
        return None
    rhs = (pow(x_int, 3, P) - 3 * x_int + B) % P
    y = pow(rhs, 1 << 519, P)
    if (y * y) % P != rhs:
        return None
    # bitcoin-dev IsOdd normalizes strictly below p before checking bit 0.
    if (y & 1) != 0:
        y = P - y
    return (x_int, y)


def main():
    # Part 1: Canonical 66-byte x rejection (top 7 bits nonzero, x == p, wrong lengths).
    non_canonical = [
        bytes([0x01]) + bytes([0xFF] * 65),  # x == p = 2^521 - 1
        bytes([0x02]) + bytes([0x00] * 65),  # x == 2^521 (bit 1 of byte 0)
        bytes([0x04]) + bytes([0x00] * 65),
        bytes([0x80]) + bytes([0x00] * 65),
        bytes([0xFE]) + bytes([0x00] * 65),
        bytes([0xFF] * 66),
        bytes([0x00] * 65),
        bytes([0x00] * 67),
    ]
    for b in non_canonical:
        assert rust_lift_x_bytes(b) is None
        assert node_lift_x_bytes(b) is None
    # Exhaustively verify every byte0 in 0x02..=0xff with x mod p = 0 (which is on-curve).
    for hi in range(2, 256):
        b = bytes([hi]) + bytes([0x00] * 65)
        assert rust_lift_x_bytes(b) is None
        assert node_lift_x_bytes(b) is None
    print("Part 1 PASS: all non-canonical encodings (bytes[0] & 0xfe != 0, x == p, bad lengths) rejected by both.")

    # Part 2: Concrete valid P-521 curve points where lift_x diverges on y-parity.
    # Each x satisfies x < p and x^3 - 3x + b == y_small^2 (mod p).
    vectors = [
        (
            5,
            "01ffd8039dc64fe6497ece809915d331305b319b4c0e3e4082a802fac04a1b7fee"
            "5817f10ac2d9aa339f4e38bd7400eadf0732f8849d50046864e77fd8040c523fe5",
        ),
        (
            17,
            "0012e00abca359e83351b18214e2fd3416051c53436ef12d055e994c211702c8a8"
            "9c358aed7009b0ea62c2851cc62e6bace46a6d426270c993bcde6c6b128d6e2e98",
        ),
        (
            18,
            "00bd0c3401e3ca921b7cd0cb5957337b4cd141954eed77a6110c39935b1ed6d8cf"
            "2f854e1b25160a9f18b6c4fb39678bd6d89e9c88bede4b0917c3a49b436e124ac9",
        ),
        (
            20,
            "008f8a873af334de45548489c8e15744f00af8625fece80f2ee3e8f2d64a8e74bb"
            "c9e87ae0165a092fcf11ed96a560606fe37ffc8226ef36f157c1fdb2b86653dca4",
        ),
        (
            (1 << 60) + 5,
            "005d8b0394f6a177a74c458c5633381156ebee42fdfc4f86901045a70578473403"
            "f194cd4b6caca13978e0be8fe2b42150dc342cef0539d7ac6d9ce33fe0cc05fc82",
        ),
        (
            (1 << 61) + 95,
            "01390684a24205cb3d9fbc442ab79de3cfefeaf6d6b7bc8bc35dc03c82d6a0bbac"
            "cfa13b1571bfe0934b0c9f814a72b2b5d9818e116d1d34c4c5fb255cb2274580a4",
        ),
    ]

    for y_small, x_hex in vectors:
        xb = bytes.fromhex(x_hex)
        x_int = int.from_bytes(xb, "big")
        assert 0 <= x_int < P
        assert (pow(x_int, 3, P) - 3 * x_int + B - pow(y_small, 2, P)) % P == 0
        rx, ry, beta = rust_lift_x_bytes(xb)
        nx, ny = node_lift_x_bytes(xb)
        assert rx == nx == x_int
        assert (ny & 1) == 0, "bitcoin-dev LiftX must return even y"
        assert (ry & 1) == 1, "expected crates/p521 lift_x parity inversion"
        assert (ry + ny) % P == 0, "lifted points are strict negations (-P vs +P)"
        assert eval_fe(beta) == P + y_small
        assert beta[2] == (1 << 58)
        print(
            f"Part 2 DIVERGENCE confirmed: y_small={y_small} "
            f"(even={y_small % 2 == 0}), eval(beta)=p+{y_small}, "
            f"beta[0]&1={beta[0] & 1}, rust_y_odd={ry & 1}, node_y_odd={ny & 1}"
        )

    # Exact carry upper bound for fiat_p521_carry_square on tight inputs.
    a = [M58, M58, M58 + 1, M58, M58, M58, M58, M58, M57]
    x62 = a[0] * a[0] + 4 * (a[1] * a[8] + a[2] * a[7] + a[3] * a[6] + a[4] * a[5])
    cols = [
        2 * a[0] * a[1] + 4 * a[2] * a[8] + 4 * a[3] * a[7] + 4 * a[4] * a[6] + 2 * a[5] * a[5],
        2 * a[0] * a[2] + a[1] * a[1] + 4 * a[3] * a[8] + 4 * a[4] * a[7] + 4 * a[5] * a[6],
        2 * a[0] * a[3] + 2 * a[1] * a[2] + 4 * a[4] * a[8] + 4 * a[5] * a[7] + 2 * a[6] * a[6],
        2 * a[0] * a[4] + 2 * a[1] * a[3] + a[2] * a[2] + 4 * a[5] * a[8] + 4 * a[6] * a[7],
        2 * a[0] * a[5] + 2 * a[1] * a[4] + 2 * a[2] * a[3] + 4 * a[6] * a[8] + 2 * a[7] * a[7],
        2 * a[0] * a[6] + 2 * a[1] * a[5] + 2 * a[2] * a[4] + a[3] * a[3] + 4 * a[7] * a[8],
        2 * a[0] * a[7] + 2 * a[1] * a[6] + 2 * a[2] * a[5] + 2 * a[3] * a[4] + 2 * a[8] * a[8],
    ]
    c = x62 >> 58
    for col in cols:
        c = (c + col) >> 58
    x65 = 2 * a[0] * a[8] + 2 * a[1] * a[7] + 2 * a[2] * a[6] + 2 * a[3] * a[5] + a[4] * a[4]
    x95_max = (c + x65) >> 57
    x98_max = (M58 + x95_max) >> 58
    assert x98_max == 16
    print(f"Exact carry bound confirmed: x98_max={x98_max}, max unreduced y_canon <= 16 * 2^58 = 2^62.")


if __name__ == "__main__":
    main()
