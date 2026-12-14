# Own re-implementation of the bdk_p521 verify steps (crates/p521/src/lib.rs 248-271), for checking vectors.
import hashlib, json, sys
p = 2**521 - 1
n = 0x1fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e91386409
a = p - 3
b = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
G = (0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66,
     0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650)
def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    (x1, y1), (x2, y2) = P, Q
    if x1 == x2 and (y1 + y2) % p == 0: return None
    if P == Q: l = (3 * x1 * x1 + a) * pow(2 * y1, -1, p) % p
    else: l = (y2 - y1) * pow(x2 - x1, -1, p) % p
    x3 = (l * l - x1 - x2) % p
    return (x3, (l * (x1 - x3) - y1) % p)
def mul(k, P):
    R = None
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P); k >>= 1
    return R
def neg(P): return None if P is None else (P[0], (-P[1]) % p)
def lift_x_value(x):  # even-y point for field value x, or None
    c = (x * x * x + a * x + b) % p
    y = pow(c, (p + 1) // 4, p)
    if y * y % p != c: return None
    return (x, y if y % 2 == 0 else p - y)
def th(tag, *parts):
    t = hashlib.sha512(tag.encode()).digest()
    return hashlib.sha512(t + t + b"".join(parts)).digest()
def verify_with_point(pk_bytes, point, sig, msg):
    if point is None or len(sig) != 132: return False
    r, s = sig[:66], int.from_bytes(sig[66:], "big")
    if s >= n: return False
    e = int.from_bytes(th("P521Schnorr/challenge", r, pk_bytes, msg), "big") % n
    R = add(mul(s, G), neg(mul(e, point)))
    if R is None: return False
    return R[1] % 2 == 0 and R[0].to_bytes(66, "big") == r
vecs = json.load(open(sys.argv[1]))
ok = 0
for v in vecs:  # validate the re-implementation on every row with a canonical on-curve key
    pk = bytes.fromhex(v["pubkey"])
    if len(pk) != 66 or int.from_bytes(pk, "big") >= p: continue
    pt = lift_x_value(int.from_bytes(pk, "big"))
    got = verify_with_point(pk, pt, bytes.fromhex(v["sig"]), bytes.fromhex(v["msg"]))
    ok += got == v["valid"]
    if got != v["valid"] and v["valid"]: print("MISMATCH on valid row:", v["comment"])
print("rows whose key is 66 bytes with X below p; verdicts matching:", ok)
row = next(v for v in vecs if v["comment"] == "public key = p")
pk = bytes.fromhex(row["pubkey"])
print("x = p as integer equals p:", int.from_bytes(pk, "big") == p)
reduced = lift_x_value(int.from_bytes(pk, "big") % p)
print("x reduced mod p = 0 lifts to a curve point:", reduced is not None)
print("verify with that reduced point (parser that reduces instead of rejecting):",
      verify_with_point(pk, reduced, bytes.fromhex(row["sig"]), bytes.fromhex(row["msg"])))
for v in vecs:
    pk = bytes.fromhex(v["pubkey"])
    if len(pk) != 66 or int.from_bytes(pk, "big") >= p: continue
    got = verify_with_point(pk, lift_x_value(int.from_bytes(pk, "big")), bytes.fromhex(v["sig"]), bytes.fromhex(v["msg"]))
    if got != v["valid"]: print("DIFF:", v["comment"], "expected", v["valid"], "got", got, "r>=p?", int(v["sig"][:132],16) >= p)
