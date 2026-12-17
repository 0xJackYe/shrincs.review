# Own stdlib-only model of p521::VerifySchnorr in shrincsnet/bitcoin-dev at
# d8b78453361927175ce9c3c4465bd9294659f26a (src/crypto/p521.cpp L459-494), with the
# size gate at L461 swappable. Usage: python3 size_gate_model.py src/test/data/p521_schnorr_vectors.json
# Prints, for the node's exact gate and two weakened gates, how many of the 64 shared vectors
# change outcome and whether re-encoded valid signatures (r || 0x00 || s, 133 bytes) verify.
import hashlib, json, sys
p = 2**521 - 1
n = int("01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff" "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e9138" "6409", 16)
b = 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00
Gx = 0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66
Gy = 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650
G = (Gx, Gy)
assert (Gy*Gy - (Gx**3 - 3*Gx + b)) % p == 0
N_BYTES = n.to_bytes(66, 'big')
def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    if P[0] == Q[0]:
        if (P[1] + Q[1]) % p == 0: return None
        l = (3*P[0]*P[0] - 3) * pow(2*P[1], -1, p) % p
    else:
        l = (Q[1]-P[1]) * pow(Q[0]-P[0], -1, p) % p
    x = (l*l - P[0] - Q[0]) % p
    return (x, (l*(P[0]-x) - P[1]) % p)
def mul(k, P):
    R = None
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P); k >>= 1
    return R
def lift_x(pk):
    if len(pk) != 66: return None
    x = int.from_bytes(pk, 'big')
    if x >= p: return None
    c = (x**3 - 3*x + b) % p
    y = pow(c, (p+1)//4, p)
    if y*y % p != c: return None
    return (x, y if y % 2 == 0 else p - y)
TAG = hashlib.sha512(b"P521Schnorr/challenge").digest()
def getbits(be):  # GetBit over bits 0..520, reading from the end of the span
    return int.from_bytes(be, 'big') % (1 << 521)
def verify(msg, sig, pk):
    # Everything VerifySchnorr does after the signature size gate (L462-493); the gate itself is applied in run().
    if len(pk) != 66: return False
    if len(sig) < 66: return False  # the weakened gates below never pass fewer than 132 bytes anyway
    P = lift_x(pk)
    if P is None: return False
    r_b, s_b = sig[:66], sig[66:]
    if r_b[0] > 1 or r_b == b"\x01" + b"\xff"*65: return False   # FeFromBytes: r < p
    if not (list(s_b) < list(N_BYTES)): return False           # std::ranges::lexicographical_compare
    e = int.from_bytes(hashlib.sha512(TAG + TAG + r_b + pk + msg).digest(), 'big')
    s = getbits(s_b)
    R = add(mul(s, G), mul(e, (P[0], (-P[1]) % p)))
    if R is None or R[1] % 2: return False
    return R[0].to_bytes(66, 'big') == r_b

# ---- gate comparison ----
# For each valid vector: build r || 0x00 || s (133 bytes) and, when s[0] == 0, r || s[1:] (131 bytes),
# and check them under the node's exact rule and under weakened size rules. Own model, stdlib only.
V = json.load(open(sys.argv[1] if len(sys.argv) > 1 else 'p521_schnorr_vectors.json'))
def run(mode_len):
    # mode_len: function(len) -> bool (size gate); rest of verify is the node's logic
    def v(msg, sig, pk):
        if not mode_len(len(sig)): return False
        return verify(msg, sig, pk)
    return v
gates = {"exact ==132 (node)": lambda L: L == 132, ">=132": lambda L: L >= 132, "132..133": lambda L: L in (132, 133)}
valid = [v for v in V if v["valid"]]
print("valid rows:", len(valid))
for name, g in gates.items():
    f = run(g)
    vec_mism = sum(1 for v in V if f(bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"]), bytes.fromhex(v["pubkey"])) != v["valid"])
    long_ok = short_ok = short_try = 0
    for v in valid:
        m, s, pk = bytes.fromhex(v["msg"]), bytes.fromhex(v["sig"]), bytes.fromhex(v["pubkey"])
        long_ok += bool(f(m, s[:66] + b"\x00" + s[66:], pk))
        if s[66] == 0:
            short_try += 1
            short_ok += bool(f(m, s[:66] + s[67:], pk))
    print(f"{name}: vector mismatches {vec_mism}/64; r||00||s (133 B) accepted {long_ok}/{len(valid)}; r||s[1:] (131 B, rows with s[0]=0) accepted {short_ok}/{short_try}")
