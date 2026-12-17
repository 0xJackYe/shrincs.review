#!/usr/bin/env python3
"""Recover Ed448 clamped secret scalar from two signatures with identical R and distinct pubkeys, then forge and verify."""
import ctypes
import hashlib
import os
import sys

try:
    from cryptography.hazmat.primitives.asymmetric.ed448 import Ed448PublicKey
    HAS_CRYPTO = True
except ImportError:
    HAS_CRYPTO = False

# RFC 8032 Section 5.2 Ed448 curve constants
P = 2**448 - 2**224 - 1
D = -39081 % P
L = 2**446 - 0x8335DC163BB124B65129C96FDE933D8D723A70AADC873D6D54A7BB0D
BX = 224580040295924300187604334099896036246789641632564134246125461686950415467406032909029192869357953282578032075146446173674602635247710
BY = 298819210078481492676017930443930673437544040154080242095928241372331506189835876003536878655418784733982303233503462500531545062832660

def pt_add(p1, p2):
    x1, y1, z1 = p1
    x2, y2, z2 = p2
    A = (z1 * z2) % P
    B = (A * A) % P
    C = (x1 * x2) % P
    D_ = (y1 * y2) % P
    E = (D * C * D_) % P
    F = (B - E) % P
    G = (B + E) % P
    H = ((x1 + y1) * (x2 + y2)) % P
    X3 = (A * F * (H - C - D_)) % P
    Y3 = (A * G * (D_ - C)) % P
    Z3 = (F * G) % P
    return (X3, Y3, Z3)

def pt_dbl(p1):
    x1, y1, z1 = p1
    B = ((x1 + y1) ** 2) % P
    C = (x1 * x1) % P
    D_ = (y1 * y1) % P
    E = (C + D_) % P
    H = (z1 * z1) % P
    J = (E - 2 * H) % P
    X3 = ((B - E) * J) % P
    Y3 = (E * (C - D_)) % P
    Z3 = (E * J) % P
    return (X3, Y3, Z3)

def pt_mul(k, pt):
    acc = (0, 1, 1)
    addend = pt
    while k > 0:
        if k & 1:
            acc = pt_add(acc, addend)
        addend = pt_dbl(addend)
        k >>= 1
    return acc

def pt_encode(pt):
    x, y, z = pt
    zi = pow(z, P - 2, P)
    x = (x * zi) % P
    y = (y * zi) % P
    b = bytearray(y.to_bytes(57, "little"))
    if x & 1:
        b[56] |= 0x80
    return bytes(b)

def challenge(R, pk, msg, ctx=b"", phflag=0):
    h = hashlib.shake_256()
    h.update(b"SigEd448" + bytes([phflag, len(ctx)]) + ctx + R + pk + msg)
    return int.from_bytes(h.digest(114), "little") % L

def main():
    kv = {}
    for line in sys.stdin:
        line = line.strip()
        if "=" in line and " " not in line:
            k, v = line.split("=", 1)
            kv[k] = v
    sk = bytes.fromhex(kv["sk"])
    pk_real = bytes.fromhex(kv["pk_real"])
    pk_wrong = bytes.fromhex(kv["pk_wrong"])
    sig1 = bytes.fromhex(kv["sig1"])
    sig2 = bytes.fromhex(kv["sig2"])
    msg = b"transfer 100"

    R1, s1_b = sig1[:57], sig1[57:]
    R2, s2_b = sig2[:57], sig2[57:]
    assert R1 == R2, "R mismatch"
    s1 = int.from_bytes(s1_b, "little")
    s2 = int.from_bytes(s2_b, "little")

    # Ground-truth clamped scalar from sk (RFC 8032 Section 5.2.5)
    az = bytearray(hashlib.shake_256(sk).digest(114))
    az[0] &= 0xFC
    az[55] |= 0x80
    az[56] = 0x00
    a_true = int.from_bytes(az[:57], "little") % L

    # Recover a purely from (R, s1, s2, pk_real, pk_wrong, msg)
    h1 = challenge(R1, pk_real, msg)
    h2 = challenge(R2, pk_wrong, msg)
    a_rec = ((s1 - s2) * pow((h1 - h2) % L, -1, L)) % L
    print(f"a_rec == a_true (mod L): {a_rec == a_true}")
    print(f"a_rec={a_rec.to_bytes(56, 'little').hex()}")
    assert a_rec == a_true

    # Forge signature on arbitrary message using only a_rec
    forge_msg = b"forged: send all coins to attacker"
    r_forge = 0x1337
    R_forge = pt_encode(pt_mul(r_forge, (BX, BY, 1)))
    h_forge = challenge(R_forge, pk_real, forge_msg)
    s_forge = (r_forge + h_forge * a_rec) % L
    forged_sig = R_forge + s_forge.to_bytes(57, "little")
    print(f"forged_sig={forged_sig.hex()}")

    # Verify with libgoldilocks
    lib_path = os.environ.get("LIBGOLDILOCKS", "build/lib/libgoldilocks.so")
    lib = ctypes.CDLL(lib_path)
    lib.goldilocks_ed448_verify.argtypes = [
        ctypes.c_char_p, ctypes.c_char_p, ctypes.c_char_p,
        ctypes.c_size_t, ctypes.c_uint8, ctypes.c_char_p, ctypes.c_uint8,
    ]
    lib.goldilocks_ed448_verify.restype = ctypes.c_int
    rc_ok = lib.goldilocks_ed448_verify(forged_sig, pk_real, forge_msg, len(forge_msg), 0, b"", 0)
    bad_sig = bytearray(forged_sig)
    bad_sig[0] ^= 0x01
    rc_bad = lib.goldilocks_ed448_verify(bytes(bad_sig), pk_real, forge_msg, len(forge_msg), 0, b"", 0)
    print(f"libgoldilocks_verify_forged={rc_ok}")
    print(f"libgoldilocks_verify_flipped={rc_bad}")
    assert rc_ok == -1 and rc_bad == 0

    if HAS_CRYPTO:
        Ed448PublicKey.from_public_bytes(pk_real).verify(forged_sig, forge_msg)
        print("openssl_ed448_verify_forged=OK")
        try:
            Ed448PublicKey.from_public_bytes(pk_real).verify(bytes(bad_sig), forge_msg)
            print("openssl_ed448_verify_flipped=UNEXPECTED_OK")
            sys.exit(1)
        except Exception:
            print("openssl_ed448_verify_flipped=REJECTED")

if __name__ == "__main__":
    main()
