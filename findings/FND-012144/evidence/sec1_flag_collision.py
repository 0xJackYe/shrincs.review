#!/usr/bin/env python3
"""Clean-room model of the CHECKSIGMUX leaf-0xc2 OP_CHECKSIG flag dispatch.

Own code, MIT. Pure Python 3, standard library only, no network.
Assumption: the 32-byte message below stands in for the BIP 341/342 sighash
(the property shown does not depend on the message value).

Model of the pinned text (PIN-R1-csm):
  - empty signature            -> push empty vector (false)     [L70]
  - flag = pubkey[0], data = pubkey[1:]
  - flag reserved              -> success, sigops cost 0         [L72, L115, L186]
  - flag 0x02 (BIP 340)        -> len(data)==32, BIP 340 Verify  [schnorr L30-35], cost 50
"""
import hashlib

P = 2**256 - 2**32 - 977
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def add(a, b):
    if a is None: return b
    if b is None: return a
    if a[0] == b[0] and (a[1] + b[1]) % P == 0: return None
    if a == b: l = 3 * a[0] * a[0] * pow(2 * a[1], -1, P) % P
    else: l = (b[1] - a[1]) * pow(b[0] - a[0], -1, P) % P
    x = (l * l - a[0] - b[0]) % P
    return (x, (l * (a[0] - x) - a[1]) % P)

def mul(k, pt):
    r = None
    while k:
        if k & 1: r = add(r, pt)
        pt = add(pt, pt); k >>= 1
    return r

def tagged(tag, *parts):
    t = hashlib.sha256(tag.encode()).digest()
    return hashlib.sha256(t + t + b"".join(parts)).digest()

def lift_x(x):
    if x >= P: return None
    y2 = (pow(x, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    if y * y % P != y2: return None
    return (x, y if y % 2 == 0 else P - y)

def bip340_sign(d, msg):
    pt = mul(d, G)
    if pt[1] % 2: d = N - d
    px = pt[0].to_bytes(32, "big")
    k = int.from_bytes(tagged("BIP0340/nonce", d.to_bytes(32, "big"), px, msg), "big") % N
    r = mul(k, G)
    if r[1] % 2: k = N - k
    rx = r[0].to_bytes(32, "big")
    e = int.from_bytes(tagged("BIP0340/challenge", rx, px, msg), "big") % N
    return rx + ((k + e * d) % N).to_bytes(32, "big")

def bip340_verify(px, msg, sig):
    if len(px) != 32 or len(sig) != 64: return False
    pt = lift_x(int.from_bytes(px, "big"))
    r = int.from_bytes(sig[:32], "big"); s = int.from_bytes(sig[32:], "big")
    if pt is None or r >= P or s >= N: return False
    e = int.from_bytes(tagged("BIP0340/challenge", sig[:32], px, msg), "big") % N
    q = add(mul(s, G), mul(N - e, pt))
    return q is not None and q[1] % 2 == 0 and q[0] == r

def mux_checksig(pubkey, sig, msg):
    """Returns (result_true, sigops_cost). Hash_type handling is omitted for
    reserved flags (the text dispatches before parsing it) and folded away for
    flag 0x02 (a 64-byte sig is verified directly)."""
    if len(pubkey) == 0: raise ValueError("fail")
    if len(sig) == 0: return (False, 0)
    flag, data = pubkey[0], pubkey[1:]
    if flag != 0x02:                      # every flag except defined ones is reserved
        return (True, 0)
    return (bip340_verify(data, msg, sig[:64]), 50)

def sec1_compressed(d):
    x, y = mul(d, G)
    return bytes([2 + (y & 1)]) + x.to_bytes(32, "big")

MSG = hashlib.sha256(b"stand-in sighash").digest()
COUNT = 1000
even = odd = 0
for i in range(1, COUNT + 1):
    d = int.from_bytes(hashlib.sha256(b"key" + i.to_bytes(4, "big")).digest(), "big") % (N - 1) + 1
    pk = sec1_compressed(d)
    sig = bip340_sign(d, MSG)
    bad = bytes([sig[0] ^ 1]) + sig[1:]
    if pk[0] == 0x02:
        even += 1
        assert mux_checksig(pk, sig, MSG) == (True, 50)      # genuine sig verifies
        assert mux_checksig(pk, bad, MSG)[0] is False        # corrupted sig rejected
        assert mux_checksig(pk, b"\x01", MSG)[0] is False    # junk sig rejected
    else:
        odd += 1
        assert pk[0] == 0x03
        assert mux_checksig(pk, sig, MSG) == (True, 0)       # positive test passes
        assert mux_checksig(pk, bad, MSG) == (True, 0)       # corrupted sig ALSO accepted
        assert mux_checksig(pk, b"\x01", MSG) == (True, 0)   # 1-byte junk accepted, cost 0
print(f"keys={COUNT} even_y(0x02)={even} odd_y(0x03)={odd}")
print("even-y: raw SEC1 key == 0x02||x-only; genuine sig verifies; corrupted and 1-byte junk sigs rejected (cost 50)")
print("odd-y : raw SEC1 key == 0x03||x-only (reserved flag); genuine, corrupted and 1-byte junk sigs ALL accepted (cost 0)")
print("ALL ASSERTIONS PASSED")
