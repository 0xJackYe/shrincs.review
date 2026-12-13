# Family-B stateless PORS+FP: which H_msg_pors digest length do the pinned KAT signatures satisfy?
# Written from the family-B spec (5-functions-and-addresses.tex, 9-pors.tex) and parameters; stdlib only.
import hashlib, sys, random
N, R_LEN, T, B, K, M_MAX, MARGIN = 16, 32, 9245141, 24, 6, 91, 7   # SHRINCS-B and SHRINCS-L share these
SL_H_MSG, PORS_XOF = 0x0F, 0x0A
C = 256 // B
XOF_BITS = (((1 << B) * K + T - 1) // T + MARGIN) * B + 16
XOF_BLOCKS = (XOF_BITS + 32 + 255) >> 8           # blocks the verifier always produces

def adrs(typ):                                      # layer 0, tree 0, type, cleared words
    return bytes(16) + typ.to_bytes(4, 'big') + bytes(12)

def bits(x, start, n):
    v = 0
    for i in range(start, start + n):
        v = (v << 1) | ((x[i // 8] >> (7 - i % 8)) & 1)
    return v

def indices(seed, digest):
    base = seed + bytes(48) + adrs(PORS_XOF) + digest
    out = []
    for blk in range(1 << 32):
        block = hashlib.sha256(base + blk.to_bytes(4, 'big')).digest()
        for i in range(C):
            if len(out) == K: break
            c = bits(block, i * B, B)
            if c < T and c not in out: out.append(c)
        if blk >= XOF_BLOCKS and len(out) == K:
            return sorted(out)

def octopus_size(idx):                              # spec 9-pors.tex Algorithm pors_octopus
    s = T - (1 << (B - 1))
    I = [i for i in idx if i < 2 * s]; P = [i - s for i in idx if i >= 2 * s]
    A = 0
    for lvl in range(B):
        nxt, i = [], 0
        while i < len(I):
            if i + 1 < len(I) and I[i + 1] == I[i] ^ 1: step = 2      # sibling also known
            else: A += 1; step = 1                                     # sibling goes into A
            nxt.append(I[i] >> 1); i += step
        I = nxt + P; P = []
        if len(I) == 1 and I[0] == 0: break
    return A

def digest_of(seed, root, r, msg, nbytes):
    return hashlib.sha256(seed + bytes(48) + adrs(SL_H_MSG) + r + root + msg).digest()[:nbytes]

def kats(path):
    rec, out = {}, []
    for line in open(path):
        if '=' in line and not line.startswith('#'):
            k, v = [x.strip() for x in line.split('=', 1)]; rec[k] = v
            if k == 'result': out.append(rec); rec = {}
    return out

for path in sys.argv[1:]:
    for k in kats(path):
        if 'stateless' not in k['label']: continue
        pk, sig, msg = bytes.fromhex(k['pk']), bytes.fromhex(k['sig']), bytes.fromhex(k['msg'])
        seed, root, r = pk[:16], pk[16:], sig[N:N + R_LEN]
        for nb in (32, 16):
            a = octopus_size(indices(seed, digest_of(seed, root, r, msg, nb)))
            print(f"{k['label']} siglen {len(sig)}: digest {nb} bytes -> octopus |A| = {a}: "
                  + ("passes |A| <= 91" if a <= M_MAX else "fails |A| <= 91, verifier rejects"))
rnd = random.Random(1); sizes = [octopus_size(indices(bytes(16), rnd.randbytes(32))) for _ in range(2000)]
print(f"2000 random digests: min |A| {min(sizes)}, mean {sum(sizes)/len(sizes):.1f}, at most 91: {sum(s <= M_MAX for s in sizes)}")
