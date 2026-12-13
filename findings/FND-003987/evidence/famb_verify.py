# Stateless verifier for SHRINCS-B / SHRINCS-L, written from the LaTeX pseudocode of
# BlockstreamResearch/shrincs-specification at 85e77944 (chapters 5-10). Python 3 stdlib only.
# Where the three implementations knowingly differ from the text, it follows the code so that
# the published response files can be checked: the 32-byte H_msg digest (FND-001676), the
# sampler stop rule (FND-003222), padding after the authentication nodes (FND-003620), and the
# PORS loop exit at the root (FND-003651).
# Usage: python3 -I famb_verify.py B path/to/SHRINCS-B_pass.rsp
import hashlib, re, sys, math

PARAMS = {
    'B':   dict(N=16, R=32, C=4, W=256, L=16, SWN=2040, HSF=141, HSL=24, D=2,
                T=9245141, K=6, M_MAX=91, MARGIN=7, OFFSET=16),
    'L':   dict(N=16, R=32, C=4, W=4,   L=64, SWN=140,  HSF=189, HSL=24, D=2,
                T=9245141, K=6, M_MAX=91, MARGIN=7, OFFSET=16),
    'B32': dict(N=16, R=32, C=4, W=256, L=16, SWN=2040, HSF=210, HSL=32, D=4,
                T=109571, K=11, M_MAX=111, MARGIN=10, OFFSET=16),
}
(SF_WOTS_HASH, SF_WOTS_PK, SF_TREE, SF_WOTS_GRIND, SF_H_MSG, SF_WOTS_PRF, PORS_HASH, PORS_TREE,
 PORS_PK, PORS_PRF, PORS_XOF, SL_WOTS_HASH, SL_WOTS_PK, SL_TREE, SL_WOTS_GRIND, SL_H_MSG,
 SL_WOTS_PRF, ROOT) = range(0x12)

def tob(x, n): return x.to_bytes(n, 'big')

class Adrs:
    def __init__(s): s.b = bytearray(32)
    def layer(s, v): s.b[0:4] = tob(v, 4)
    def tree(s, v): s.b[4:16] = tob(v, 12)
    def type_clear(s, t): s.b[16:20] = tob(t, 4); s.b[20:32] = bytes(12)
    def keypair(s, v): s.b[20:24] = tob(v, 4)
    def chain(s, v): s.b[24:28] = tob(v, 4)
    def hash(s, v): s.b[28:32] = tob(v, 4)
    def height(s, v): s.b[24:28] = tob(v, 4)
    def index(s, v): s.b[28:32] = tob(v, 4)

class Scheme:
    def __init__(s, name, pk_seed, pk_root, digest_bytes=32):
        s.p = PARAMS[name]; p = s.p
        s.n = p['N']; s.seed = pk_seed; s.root = pk_root
        s.base = hashlib.sha256(pk_seed + bytes(48))   # PK.seed* (section 5.1)
        s.hp = p['HSL'] // p['D']
        s.lgw = int(math.log2(p['W']))
        s.b = math.ceil(math.log2(p['T']))
        s.c = 256 // s.b
        s.digest_bytes = digest_bytes   # spec says n (16); all code uses 32 (FND-001676)
    def sha(s, adrs, m):
        h = s.base.copy(); h.update(bytes(adrs.b)); h.update(m); return h.digest()
    def Tw(s, adrs, m): return s.sha(adrs, m)[:s.n]
    # 6.2 base_w
    def base_w(s, m, out_len):
        w = s.p['W']; out = []; in_idx = 0; bits = 0; total = 0
        for _ in range(out_len):
            if bits == 0:
                total = m[in_idx]; in_idx += 1; bits = 8
            bits -= s.lgw
            out.append((total >> bits) & (w - 1))
        return out
    def chain(s, x, start, steps, adrs):
        for i in range(start, start + steps):
            adrs.hash(i); x = s.Tw(adrs, x)
        return x
    # 6.5 wots_digest, 6.7 wots_pkFromSig
    def wots_pk_from_sig(s, sig, m, adrs, keypair, sf, internal):
        p = s.p; n = s.n
        HASH, PK, HMSG, GRIND = (SF_WOTS_HASH, SF_WOTS_PK, SF_H_MSG, SF_WOTS_GRIND) if sf else \
                                (SL_WOTS_HASH, SL_WOTS_PK, SL_H_MSG, SL_WOTS_GRIND)
        R = sig[:p['R']]; ctr = sig[p['R']:p['R'] + p['C']]; cs = p['R'] + p['C']
        if internal:
            digest = m
        else:
            adrs.type_clear(HMSG)
            digest = s.sha(adrs, R + s.root + m)[:n]           # H_msg, n bytes
        adrs.type_clear(GRIND); adrs.keypair(keypair)
        g = s.sha(adrs, digest + ctr)[:n]                       # H_grind
        msg = s.base_w(g, p['L'])
        if sum(msg) != p['SWN']:
            return None
        tmp = b''
        for i in range(p['L']):
            adrs.type_clear(HASH); adrs.keypair(keypair); adrs.chain(i)
            tmp += s.chain(sig[cs + i * n: cs + (i + 1) * n], msg[i], p['W'] - 1 - msg[i], adrs)
        adrs.type_clear(PK); adrs.keypair(keypair)
        return s.Tw(adrs, tmp)
    # 7.6 xmss_pkFromSig
    def xmss_pk_from_sig(s, wots_sig, auth, m, adrs, idx):
        node = s.wots_pk_from_sig(wots_sig, m, adrs, idx, False, True)
        if node is None: return None
        n = s.n
        for h in range(s.hp):
            adrs.type_clear(SL_TREE); adrs.height(h + 1); adrs.index(idx >> 1)
            a = auth[h * n:(h + 1) * n]
            node = s.Tw(adrs, node + a) if (idx & 1) == 0 else s.Tw(adrs, a + node)
            idx >>= 1
        return node
    # 9.3 extract_bits / digest_to_indices (implementation stopping rule, see FND-003222)
    @staticmethod
    def extract_bits(x, off, ln):
        v = int.from_bytes(x, 'big'); tot = len(x) * 8
        return (v >> (tot - off - ln)) & ((1 << ln) - 1)
    def total_bits(s):
        p = s.p
        return (-(-(2 ** s.b * p['K']) // p['T']) + p['MARGIN']) * s.b + p['OFFSET'] + p['HSL']
    def digest_to_indices(s, digest, adrs):
        p = s.p
        adrs.type_clear(PORS_XOF)
        min_blk = -(-(-(-(2 ** s.b * p['K']) // p['T'])) // s.c)
        need_blocks = -(-s.total_bits() // 256)
        idx = []; xof = b''; blk = 0
        while True:
            block = s.sha(adrs, digest + tob(blk, 4))
            xof += block
            for i in range(s.c):
                if len(idx) == p['K']: break
                cand = s.extract_bits(block, i * s.b, s.b)
                if cand < p['T'] and cand not in idx: idx.append(cand)
            blk += 1
            if len(idx) == p['K'] and blk >= max(min_blk, need_blocks):
                return sorted(idx), xof
    # 9.4 octopus
    def octopus(s, indices):
        h = s.b; t = s.p['T']; sp = t - 2 ** (h - 1)
        I = []; P = []; A = []
        for i in indices:
            (I if i < 2 * sp else P).append((0, i) if i < 2 * sp else (1, i - sp))
        for lvl in range(h):
            nxt = []; i = 0
            while i < len(I):
                _, idx = I[i]
                if i + 1 < len(I) and I[i + 1][1] == idx ^ 1:
                    i += 2
                else:
                    A.append((lvl, idx ^ 1)); i += 1
                nxt.append((lvl + 1, idx >> 1))
            I = nxt + P; P = []
            if len(I) == 1 and I[0][1] == 0: break
        return A
    # 9.10 pors_pkFromSig
    def pors_pk_from_sig(s, sig, indices, adrs):
        p = s.p; n = s.n; t = p['T']; h = s.b; sp = t - 2 ** (h - 1)
        off = p['R']; I = []; P = []
        for i in range(p['K']):
            sk = sig[off:off + n]; off += n
            adrs.type_clear(PORS_HASH); adrs.keypair(0); adrs.height(0); adrs.index(indices[i])
            val = s.Tw(adrs, sk)
            if indices[i] < 2 * sp: I.append((0, indices[i], val))
            else: P.append((1, indices[i] - sp, val))
        for lvl in range(h):
            paired = [False] * len(I)
            for i in range(len(I)):
                if i + 1 < len(I) and I[i + 1][1] == I[i][1] ^ 1:
                    paired[i] = paired[i + 1] = True
            nxt = []
            for i in range(len(I)):
                _, idx, val = I[i]
                if paired[i] and (idx & 1) == 0: continue
                adrs.type_clear(PORS_TREE); adrs.keypair(0); adrs.height(lvl + 1); adrs.index(idx >> 1)
                if paired[i]:
                    par = s.Tw(adrs, I[i - 1][2] + val)
                else:
                    a = sig[off:off + n]; off += n
                    par = s.Tw(adrs, val + a) if (idx & 1) == 0 else s.Tw(adrs, a + val)
                nxt.append((lvl + 1, idx >> 1, par))
            I = nxt + P; P = []
            if len(I) == 1 and I[0][1] == 0: break   # implementations' loop exit (see FND-003651)
        root = I[0][2]
        adrs.type_clear(PORS_PK)
        return s.Tw(adrs, root), root
    def parse_idx(s, xof):
        p = s.p
        off = (-(-(2 ** s.b * p['K']) // p['T']) + p['MARGIN']) * s.b + p['OFFSET']
        v = s.extract_bits(xof, off, p['HSL'])
        tree = []; leaf = []
        for _ in range(p['D']):
            leaf.append(v & ((1 << s.hp) - 1)); v >>= s.hp; tree.append(v)
        return tree, leaf
    # 10.7 VerifyStateless
    def verify_stateless(s, m, sig, trace=None):
        p = s.p; n = s.n
        adrs = Adrs()
        sf = sig[:n]; off = n
        pors_len = p['R'] + (p['K'] + p['M_MAX']) * n
        pors_sig = sig[off:off + pors_len]; off += pors_len
        R = pors_sig[:p['R']]
        adrs.type_clear(SL_H_MSG)
        digest = s.sha(adrs, R + s.root + m)[:s.digest_bytes]
        indices, xof = s.digest_to_indices(digest, adrs)
        A = s.octopus(indices)
        if len(A) > p['M_MAX']: return False
        for j in range(len(A), p['M_MAX']):    # padding at the end of pors_sig (see FND-003620)
            blk = pors_sig[p['R'] + (p['K'] + j) * n: p['R'] + (p['K'] + j + 1) * n]
            if blk != bytes(n): return False
        tree, leaf = s.parse_idx(xof)
        adrs.layer(0); adrs.tree(tree[0] * 2 ** s.hp + leaf[0])
        pors_pk, pors_root = s.pors_pk_from_sig(pors_sig, indices, adrs)
        if trace is not None:
            trace.update(indices=indices, A=A, tree=tree, leaf=leaf, pors_pk=pors_pk,
                         pors_root=pors_root, pors_sig=pors_sig)
        msg = pors_pk
        xl = p['R'] + p['C'] + p['L'] * n + s.hp * n
        wl = p['R'] + p['C'] + p['L'] * n
        for layer in range(p['D']):
            xs = sig[off:off + xl]; off += xl
            adrs.layer(layer); adrs.tree(tree[layer])
            msg = s.xmss_pk_from_sig(xs[:wl], xs[wl:], msg, adrs, leaf[layer])
            if msg is None: return False
        adrs.layer(0); adrs.tree(0); adrs.type_clear(ROOT)
        return s.Tw(adrs, sf + msg) == s.root

def read_rsp(path):
    out = []
    for r in open(path).read().split('\ncount')[1:]:
        d = {}
        for line in r.splitlines():
            m = re.match(r'\s*([a-z_]+(?: corrupted)?)\s*=\s*(.*)', line)
            if m: d[m.group(1)] = m.group(2).strip()
        out.append(d)
    return out

if __name__ == '__main__':
    name, path = sys.argv[1], sys.argv[2]
    for d in read_rsp(path):
        if 'stateless' not in d.get('label', ''): continue
        if 'cross-type' in d['label']:
            print(d['label'][:70], '| kat:', d['result'], '| mine: skipped (stateful check, not modelled)'); continue
        g = lambda k: d.get(k + ' corrupted') or d.get(k)
        if g('sig') in (None, 'N/A'): continue
        pk = bytes.fromhex(g('pk')); msg = bytes.fromhex(g('msg')); sig = bytes.fromhex(g('sig'))
        sch = Scheme(name, pk[:16], pk[16:])
        ok = len(sig) == 16 + PARAMS[name]['R'] + (PARAMS[name]['K'] + PARAMS[name]['M_MAX']) * 16 + PARAMS[name]['D'] * (PARAMS[name]['R'] + PARAMS[name]['C'] + (PARAMS[name]['L'] + PARAMS[name]['HSL'] // PARAMS[name]['D']) * 16) and sch.verify_stateless(msg, sig)
        print(d['label'][:70], '| kat:', d['result'], '| mine:', 'Pass' if ok else 'Fail')
