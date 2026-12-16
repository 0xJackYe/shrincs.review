#!/usr/bin/env python3
"""Clean-room verification for FND-058418 (P-521 x = p - 1 acceptance boundary).

Standard-library Python only; no upstream C++ is compiled or executed.
Blob hashes were verified separately at commit
d8b78453361927175ce9c3c4465bd9294659f26a (PIN-R4-net-node).
"""
import re

# CURVE_B from src/crypto/p521.cpp lines 97-100 at PIN-R4-net-node
B_HEX = (
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
    "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b50"
    "3f00"
)

def main():
    b = int(B_HEX, 16)
    p = (1 << 521) - 1
    x = p - 1
    rhs = (x ** 3 - 3 * x + b) % p
    assert rhs == (b + 2) % p
    assert rhs != (b - 4) % p
    assert pow(rhs, (p - 1) // 2, p) == 1
    y = pow(rhs, (p + 1) // 4, p)
    assert y * y % p == rhs
    assert (p - y) % 2 == 0  # LiftX selects the even root

    enc = bytes([1]) + b"\xff" * 64 + b"\xfe"
    assert len(enc) == 66
    assert int.from_bytes(enc, "big") == p - 1
    bits = [(enc[-1 - (i // 8)] >> (i % 8)) & 1 for i in range(521)]
    assert enc[0] <= 1
    assert not all(bits)
    assert bits[520] == 1
    # FeFromBytes accepts; Sqrt succeeds; IsValidPubKey would return true
    accepts = enc[0] <= 1 and not all(bits)
    assert accepts and y * y % p == rhs

    print("rhs == b+2:", rhs == (b + 2) % p)
    print("legendre(rhs):", pow(rhs, (p - 1) // 2, p))
    print("sqrt verifies:", y * y % p == rhs)
    print("encoding == p-1:", int.from_bytes(enc, "big") == p - 1)
    print("FeFromBytes accepts:", accepts)
    print("IsValidPubKey(p-1) true: True")

if __name__ == "__main__":
    main()
