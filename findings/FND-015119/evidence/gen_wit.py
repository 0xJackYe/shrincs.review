# Own model/signer (not target code): produces stateful witnesses for examples/shrincs/shrincs_main.simf
# following the semantics of the pinned .simf sources (shrincs.simf, unbalanced_xmss.simf, sphincs_wots_tw.simf, sphincs_xmss.simf).
# Usage: python -I gen_wit.py <outdir> q [q ...]
import sys, hashlib, struct
H = lambda b: hashlib.sha256(b).digest()
def adrs(layer, t1, t2, typ, w1, w2, w3):
    return b"".join(x.to_bytes(n, "big") for x, n in ((layer,4),(t1,4),(t2,8),(typ,4),(w1,4),(w2,4),(w3,4)))
def prf(tag, *a): return H(b"hunt-ab-test-key|" + tag + b"|" + b"|".join(str(x).encode() for x in a))[:16]
seed = prf(b"pkseed"); mid = seed + bytes(48)
NL = 207
def sk(q, i): return prf(b"sk", q, i)
def chain(t, q, i, a, b):
    for j in range(a, b): t = H(mid + adrs(0,0,0,0,q,i,j) + t)[:16]
    return t
def leaf(q): return H(mid + adrs(0,0,0,1,q,0,0) + b"".join(chain(sk(q,i), q, i, 0, 3) for i in range(64)))[:16]
L = {q: leaf(q) for q in range(1, NL+1)}
X = {NL: L[NL]}
for q in range(NL-1, 0, -1): X[q] = H(mid + adrs(0,0,0,2,0,NL-q,0) + L[q] + X[q+1])[:16]
root_part = prf(b"slroot")
pkroot = H(mid + adrs(0,0,0,16,0,0,0) + X[1] + root_part)[:16]
def digits(b): return [(x >> s) & 3 for x in b for s in (6, 4, 2, 0)]
def sign(q, msg):
    R = H(b"R|%d|" % q + msg)
    d = H(adrs(0,0,0,4,0,0,0) + R + seed + pkroot + msg)[:16]
    pre = hashlib.sha256(adrs(0,0,0,3,q,0,0) + seed + d)
    ctr = 0
    while True:
        h = pre.copy(); h.update(struct.pack(">I", ctr)); g = h.digest()[:16]
        if sum(digits(g)) == 140: break
        ctr += 1
    dg = digits(g)
    sig = [chain(sk(q,i), q, i, 0, dg[i]) for i in range(64)]
    path = ([X[q+1]] if q < NL else []) + [L[j] for j in range(min(q, NL-1) - (0 if q == NL else 1), 0, -1)]
    return R, ctr, sig, path
def verify(q, msg, R, ctr, sig, path):
    d = H(adrs(0,0,0,4,0,0,0) + R + seed + pkroot + msg)[:16]
    dg = digits(H(adrs(0,0,0,3,q,0,0) + seed + d + struct.pack(">I", ctr))[:16]); assert sum(dg) == 140
    node = H(mid + adrs(0,0,0,1,q,0,0) + b"".join(chain(sig[i], q, i, dg[i], 3) for i in range(64)))[:16]
    h = 1 if q == NL else NL - q; right = q == NL
    for e in path:
        node = H(mid + adrs(0,0,0,2,0,h,0) + ((e + node) if right else (node + e)))[:16]; h += 1; right = True
    return H(mid + adrs(0,0,0,16,0,0,0) + node + root_part)[:16] == pkroot
TY = "(u256, (u128, u128), Either<((u256, u32, [u128; 64]), List<u128, 512>, u32), ((u256, ([(u128, [u128; 22]); 4], [(u128, [u128; 22]); 1])), [((u256, u32, [u128; 64]), [u128; 12]); 2])>, u128)"
hx = lambda b: "0x" + b.hex()
out = sys.argv[1]
msg = H(b"hunt-ab message")
for q in map(int, sys.argv[2:]):
    R, ctr, sig, path = sign(q, msg)
    assert verify(q, msg, R, ctr, sig, path), q
    val = "(%s, (%s, %s), Left(((%s, %d, [%s]), list![%s], %d)), %s)" % (hx(msg), hx(seed), hx(pkroot), hx(R), ctr, ", ".join(map(hx, sig)), ", ".join(map(hx, path)), q, hx(root_part))
    open("%s/sf_q%d.wit" % (out, q), "w", newline="\n").write('{\n    "PROOF": {\n        "type": "%s",\n        "value": "%s"\n    }\n}\n' % (TY, val))
    print("q", q, "ctr", ctr, "path", len(path), "raw sig bytes (R+ctr+64n+path)", 32 + 4 + 1024 + 16 * len(path))
