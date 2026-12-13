# Checks Section 9.7 (pors_treehash) step 4 of BlockstreamResearch/shrincs-specification at
# 85e77944 against the SHRINCS-B stateless pass response file of shrincs-rs at f597f799.
# Python 3 stdlib only; the response file is read as data. Runtime about one minute.
# Usage: python3 -I pors_treehash_check.py path/to/SHRINCS-B_pass.rsp
#
# It builds the whole PORS+FP tree of the test key (t = 9245141 leaves) two ways:
#   "as written": step 4 derives the height-1 leaf from idx (steps 4b and 4f)
#   "s + idx":    step 4 uses leaf_idx = s + idx, which step 4a computes and the code uses
# Test 1 builds at tree address 0, where Section 10 SignStateless steps 2-4 call pors_sign,
#   and compares the 90 authentication nodes with those in the published signature.
# Test 2 builds at the hypertree address (layer 0, tree_idx[0]*2^h' + leaf_idx[0]) that
#   SignStateless step 8 sets before step 9 recomputes pors_pk, so the address used for
#   building and for recomputing is the same. It then signs three different sets of revealed
#   leaves from this one tree and recomputes pors_pk from each signature, as step 9 does.
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from famb_verify import Scheme, Adrs, read_rsp, PORS_PRF, PORS_HASH, PORS_TREE, PORS_PK

rec = [d for d in read_rsp(sys.argv[1]) if d['label'].startswith('SHRINCS-B stateless')][0]
pk, sk = bytes.fromhex(rec['pk']), bytes.fromhex(rec['sk'])
msg, sig = bytes.fromhex(rec['msg']), bytes.fromhex(rec['sig'])
SK_seed = sk[:16]
sch = Scheme('B', pk[:16], pk[16:])
tr = {}
print('published signature verifies with my verifier:', sch.verify_stateless(msg, sig, tr))
indices, A, tree, leaf = tr['indices'], tr['A'], tr['tree'], tr['leaf']
t, h, n = sch.p['T'], sch.b, 16
s = t - 2 ** (h - 1)
X = tree[0] * 2 ** sch.hp + leaf[0]
print(f't={t} h={h} s={s}: leaves 0..{2*s-1} at height 0, leaves {2*s}..{t-1} at height 1')
print('revealed leaves:', indices, '| at height 1:', sum(i >= 2 * s for i in indices))
print('authentication nodes in the signature:', len(A), '| hypertree address X =', X)
sig_auth = [sig[16 + 32 + (6 + j) * n:16 + 32 + (7 + j) * n] for j in range(len(A))]

T0 = time.time()
def run(tree_addr):
    prefix = (0).to_bytes(4, 'big') + tree_addr.to_bytes(12, 'big')
    def H(typ, height, index, m):
        c = sch.base.copy()
        c.update(prefix + typ.to_bytes(4, 'big') + bytes(4) + height.to_bytes(4, 'big') + index.to_bytes(4, 'big') + m)
        return c.digest()[:n]
    sk_gen = lambda i: H(PORS_PRF, 0, i, SK_seed)          # pors_SKgen: PORS_PRF, keypair 0, index i
    leaf_val = lambda i: H(PORS_HASH, 0, i, sk_gen(i))      # Section 9.7 step 3 / step 4 body
    lvl0 = bytearray()
    for i in range(2 * s): lvl0 += leaf_val(i)
    def build(variant):
        L1 = bytearray()
        for p in range(s):
            L1 += H(PORS_TREE, 1, p, bytes(lvl0[2 * p * n:(2 * p + 2) * n]))
        for p in range(s, 2 ** (h - 1)):
            L1 += leaf_val(s + p) if variant == 's + idx' else leaf_val(p)
        lv = [lvl0, L1]
        for L in range(2, h + 1):
            prev, cur = lv[-1], bytearray()
            for p in range(len(prev) // (2 * n)):
                cur += H(PORS_TREE, L, p, bytes(prev[2 * p * n:(2 * p + 2) * n]))
            lv.append(cur)
        return lambda L, p: bytes(lv[L][p * n:(p + 1) * n])
    return sk_gen, build

print('\nTest 1: tree built at tree address 0, as SignStateless steps 2-4 do')
_, build = run(0)
for variant in ('as written', 's + idx'):
    node = build(variant)
    same = sum(node(L, p) == a for (L, p), a in zip(A, sig_auth))
    print(f'  {variant:10s}: {same}/{len(A)} authentication nodes equal the published signature  ({time.time()-T0:.0f} s)')

print('\nTest 2: tree built at address X, the address SignStateless step 9 recomputes pors_pk at')
sets = [indices,
        sorted([10, 11, 2 * s + 5, 2 * s + 6, t - 2, t - 1]),
        sorted([5, 400000, 800000, 1200000, 1600000, t - 1])]
for x in sets: print('  revealed set', x, '| at height 1:', sum(i >= 2 * s for i in x))
sk_gen, build = run(X)
for variant in ('as written', 's + idx'):
    node = build(variant)
    a = Adrs(); a.layer(0); a.tree(X); a.type_clear(PORS_PK)
    tree_pk = sch.Tw(a, node(h, 0))                       # pors_pk from the tree root
    got = []
    for x in sets:                                        # pors_sign steps 3-7, then step 9
        A2 = sch.octopus(x)
        psig = bytes(32) + b''.join(sk_gen(i) for i in x) + b''.join(node(L, p) for (L, p) in A2)
        psig += bytes(n * max(0, sch.p['M_MAX'] - len(A2)))
        b = Adrs(); b.layer(0); b.tree(X)
        got.append(sch.pors_pk_from_sig(psig, x, b)[0])
    print(f'  {variant:10s}: pors_pk recomputed from each signature: {[g.hex()[:16] for g in got]}')
    print(f'  {"":10s}  all three equal: {len(set(got)) == 1}; each equals pors_pk of the tree root: {[g == tree_pk for g in got]}  ({time.time()-T0:.0f} s)')
