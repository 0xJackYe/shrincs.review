# One 48-byte seed under SHRINCS-B and SHRINCS-B32: shared stateful WOTS+C keys.
# Written from the LaTeX pseudocode of BlockstreamResearch/shrincs-specification at 85e77944
# (5-functions-and-addresses, 6-wots+c, 7-xmss, 8-uxmss, 10-shrincs). Python 3 stdlib only.
# Checked first against the SHRINCS-B stateful q=1 known-answer record of XuJiandong/shrincs-rs
# (tests/SHRINCS-B_pass.rsp at f597f799): key roots and signature bytes must match exactly.
# R follows shrincs-c prf_msg (hash.c L26-56), not the text's HMAC, only so that the KAT bytes match;
# verification does not depend on how R was made.
# Usage: python3 -I famb_param_alias.py path/to/SHRINCS-B_pass.rsp
import hashlib, sys, os, re

PARAMS = {
    'B':   dict(N=16, R=32, C=4, W=256, L=16, SWN=2040, HSF=141, HSL=24, D=2),
    'B32': dict(N=16, R=32, C=4, W=256, L=16, SWN=2040, HSF=210, HSL=32, D=4),
}
(SF_WOTS_HASH, SF_WOTS_PK, SF_TREE, SF_WOTS_GRIND, SF_H_MSG, SF_WOTS_PRF, PORS_HASH, PORS_TREE,
 PORS_PK, PORS_PRF, PORS_XOF, SL_WOTS_HASH, SL_WOTS_PK, SL_TREE, SL_WOTS_GRIND, SL_H_MSG,
 SL_WOTS_PRF, ROOT) = range(0x12)

def tob(x, n): return x.to_bytes(n, 'big')

class Adrs:                                   # 5-functions-and-addresses L140-160
    def __init__(s): s.b = bytearray(32)
    def layer(s, v): s.b[0:4] = tob(v, 4)
    def tree(s, v): s.b[4:16] = tob(v, 12)
    def type_clear(s, t): s.b[16:20] = tob(t, 4); s.b[20:32] = bytes(12)
    def keypair(s, v): s.b[20:24] = tob(v, 4)
    def chain(s, v): s.b[24:28] = tob(v, 4)
    def hash(s, v): s.b[28:32] = tob(v, 4)
    def height(s, v): s.b[24:28] = tob(v, 4)
    def index(s, v): s.b[28:32] = tob(v, 4)

class Key:
    def __init__(s, name, seed):
        s.name = name; s.p = PARAMS[name]; p = s.p; s.n = p['N']
        s.sk_seed, s.sk_prf, s.pk_seed = seed[0:16], seed[16:32], seed[32:48]
        s.base = hashlib.sha256(s.pk_seed + bytes(48))      # PK.seed*
        s.hp = p['HSL'] // p['D']
        s.pk_root = None
    def Tw(s, adrs, m):
        h = s.base.copy(); h.update(bytes(adrs.b)); h.update(m); return h.digest()[:s.n]
    def chain(s, x, start, steps, adrs):
        for i in range(start, start + steps):
            adrs.hash(i); x = s.Tw(adrs, x)
        return x
    def types(s, sf):
        return (SF_WOTS_HASH, SF_WOTS_PK, SF_WOTS_PRF, SF_H_MSG, SF_WOTS_GRIND) if sf else \
               (SL_WOTS_HASH, SL_WOTS_PK, SL_WOTS_PRF, SL_H_MSG, SL_WOTS_GRIND)
    def sk_chain(s, adrs, keypair, i, sf):                  # PRF(PK.seed, ADRS, SK.seed)
        PRF = s.types(sf)[2]
        adrs.type_clear(PRF); adrs.keypair(keypair); adrs.chain(i)
        return s.Tw(adrs, s.sk_seed)
    def wots_pk_gen(s, adrs, keypair, sf):                  # 6-wots+c wots_PKgen
        HASH, PK = s.types(sf)[:2]; p = s.p; tips = b''
        for i in range(p['L']):
            x = s.sk_chain(adrs, keypair, i, sf)
            adrs.type_clear(HASH); adrs.keypair(keypair); adrs.chain(i)
            tips += s.chain(x, 0, p['W'] - 1, adrs)
        adrs.type_clear(PK); adrs.keypair(keypair)
        return s.Tw(adrs, tips)
    def digits(s, adrs, keypair, sf, digest, ctr):          # wots_digest (W = 256: one byte per digit)
        GRIND = s.types(sf)[4]
        adrs.type_clear(GRIND); adrs.keypair(keypair)
        return list(s.Tw(adrs, digest + ctr))[:s.p['L']]
    def h_msg(s, adrs, sf, R, m):
        adrs.type_clear(s.types(sf)[3]); return s.Tw(adrs, R + s.pk_root + m)
    def wots_sign(s, adrs, m, keypair, sf, R):              # 6-wots+c wots_sign, is_internal = false
        p = s.p; HASH = s.types(sf)[0]
        digest = s.h_msg(adrs, sf, R, m)
        for c in range(2 ** 32):
            ctr = tob(c, 4); msg = s.digits(adrs, keypair, sf, digest, ctr)
            if sum(msg) == p['SWN']: break
        sig = R + ctr
        for i in range(p['L']):
            x = s.sk_chain(adrs, keypair, i, sf)
            adrs.type_clear(HASH); adrs.keypair(keypair); adrs.chain(i)
            sig += s.chain(x, 0, msg[i], adrs)
        return sig, msg
    def wots_pk_from_sig(s, adrs, sig, m, keypair, sf):
        p = s.p; n = s.n; HASH, PK = s.types(sf)[:2]
        R = sig[:p['R']]; ctr = sig[p['R']:p['R'] + p['C']]; cs = p['R'] + p['C']
        msg = s.digits(adrs, keypair, sf, s.h_msg(adrs, sf, R, m), ctr)
        if sum(msg) != p['SWN']: return None, msg
        tips = b''
        for i in range(p['L']):
            adrs.type_clear(HASH); adrs.keypair(keypair); adrs.chain(i)
            tips += s.chain(sig[cs + i * n: cs + (i + 1) * n], msg[i], p['W'] - 1 - msg[i], adrs)
        adrs.type_clear(PK); adrs.keypair(keypair)
        return s.Tw(adrs, tips), msg
    # 8-uxmss: treehash (iterative form of the recursion), root, auth path, pkFromSig
    def uxmss_treehash(s, level):
        hsf = s.p['HSF']; adrs = Adrs()
        node = s.wots_pk_gen(adrs, hsf + 1, True)
        for lv in range(hsf - 1, level - 1, -1):
            left = s.wots_pk_gen(adrs, lv + 1, True)
            adrs.type_clear(SF_TREE); adrs.height(hsf - lv); adrs.index(0)
            node = s.Tw(adrs, left + node)
        return node
    def uxmss_auth_path(s, q):
        hsf = s.p['HSF']; adrs = Adrs()
        assert 1 <= q <= hsf
        auth = s.wots_pk_gen(adrs, hsf + 1, True) if q == hsf else s.uxmss_treehash(q)
        for i in range(1, q): auth += s.wots_pk_gen(adrs, q - i, True)
        return auth
    def uxmss_pk_from_sig(s, wots_sig, auth, m, q):
        hsf = s.p['HSF']; n = s.n; adrs = Adrs()
        node, _ = s.wots_pk_from_sig(adrs, wots_sig, m, q, True)
        if node is None: return None
        adrs.type_clear(SF_TREE)
        if q <= hsf:
            adrs.height(hsf - (q - 1)); adrs.index(0); node = s.Tw(adrs, node + auth[0:n])
            for i in range(1, q):
                adrs.height(hsf - (q - 1 - i)); adrs.index(0)
                node = s.Tw(adrs, auth[i * n:(i + 1) * n] + node)
        else:
            for i in range(hsf):
                adrs.height(i + 1); adrs.index(0); node = s.Tw(adrs, auth[i * n:(i + 1) * n] + node)
        return node
    # 7-xmss treehash for the top stateless layer (layer d-1, tree 0)
    def xmss_treehash(s, h, start):
        adrs = Adrs(); adrs.layer(s.p['D'] - 1); adrs.tree(0)
        if h == 0: return s.wots_pk_gen(adrs, start, False)
        left = s.xmss_treehash(h - 1, start); right = s.xmss_treehash(h - 1, start + 2 ** (h - 1))
        adrs.type_clear(SL_TREE); adrs.height(h); adrs.index(start >> h)
        return s.Tw(adrs, left + right)
    def keygen(s, sl=None):                                 # 10-shrincs KeyGen steps 5-13
        s.pk_sf = s.uxmss_treehash(0)
        s.pk_sl = sl if sl is not None else s.xmss_treehash(s.hp, 0)
        adrs = Adrs(); adrs.type_clear(ROOT); s.pk_root = s.Tw(adrs, s.pk_sf + s.pk_sl)
        return s.pk_seed + s.pk_root
    def R_code(s, m):                                       # shrincs-c prf_msg, opt_rand = PK.seed
        return hashlib.sha256(s.sk_prf + s.pk_seed + s.pk_seed + m + tob(0, 4)).digest()
    def sign_stateful(s, m, q, R=None):                     # 10-shrincs SignStateful, uxmss_sign
        R = R if R is not None else s.R_code(m)
        wsig, msg = s.wots_sign(Adrs(), m, q, True, R)
        return s.pk_sl + wsig + s.uxmss_auth_path(q), msg

def verify_stateful(name, pk, m, sig):                     # 10-shrincs VerifyStateful
    p = PARAMS[name]; n = p['N']
    k = Key(name, bytes(32) + pk[:16]); k.pk_root = pk[16:32]
    sl = sig[:n]; ux = sig[n:]; wl = p['R'] + p['C'] + p['L'] * n
    al = len(ux) - wl
    if al < 0 or al % n: return False
    qr = al // n
    if qr < 1 or qr > p['HSF']: return False
    for q in ([qr] if qr < p['HSF'] else [p['HSF'], p['HSF'] + 1]):
        sf = k.uxmss_pk_from_sig(ux[:wl], ux[wl:], m, q)
        if sf is None: continue
        adrs = Adrs(); adrs.type_clear(ROOT)
        if k.Tw(adrs, sf + sl) == k.pk_root: return True
    return False

def wrap(h, ind='        '):
    return '\n'.join(ind + h[i:i + 64] for i in range(0, len(h), 64))

def read_rsp(path):
    out = []
    for r in open(path).read().split('\ncount')[1:]:
        d = {}
        for line in r.splitlines():
            mm = re.match(r'\s*([a-z_]+)\s*=\s*(.*)', line)
            if mm: d[mm.group(1)] = mm.group(2).strip()
        out.append(d)
    return out

def forge(name, pk, sl, known, m_new):
    """known: list of (digits, chain values) for one WOTS+C key at q = 1. Grind R and ctr until
    the new digest's digits are >= the smallest known digit of every chain and sum to SWN."""
    p = PARAMS[name]; n = p['N']
    k = Key(name, bytes(32) + pk[:16]); k.pk_root = pk[16:32]
    lo = [min(d[i] for d, _ in known) for i in range(p['L'])]
    src = [min(known, key=lambda dc: dc[0][i]) for i in range(p['L'])]
    tries = 0
    while True:
        R = os.urandom(32); adrs = Adrs(); digest = k.h_msg(adrs, True, R, m_new)
        for c in range(1 << 20):
            tries += 1
            ctr = tob(c, 4); e = k.digits(adrs, 1, True, digest, ctr)
            if sum(e) == p['SWN'] and all(e[i] >= lo[i] for i in range(p['L'])):
                chains = b''
                for i in range(p['L']):
                    d, cv = src[i]
                    adrs.type_clear(SF_WOTS_HASH); adrs.keypair(1); adrs.chain(i)
                    chains += k.chain(cv[i * n:(i + 1) * n], d[i], e[i] - d[i], adrs)
                return sl + R + ctr + chains, tries, lo

if __name__ == '__main__':
    rec = [d for d in read_rsp(sys.argv[1]) if 'stateful q=1' in d['label']][0]
    seed = bytes.fromhex(rec['seed']); m = bytes.fromhex(rec['msg'])
    kat_pk = bytes.fromhex(rec['pk']); kat_sig = bytes.fromhex(rec['sig'])
    kat_sl = kat_sig[:16]

    # 1. Model check against the SHRINCS-B stateful KAT.
    B = Key('B', seed)
    pkB = B.keygen(sl=kat_sl)            # PK.sl taken from the signature (a 4,096-leaf tree is slow in Python)
    print('B   public key matches KAT pk      :', pkB == kat_pk)
    sigB, dB = B.sign_stateful(m, 1)
    print('B   q=1 signature matches KAT sig  :', sigB == kat_sig, len(sigB), 'bytes')
    print('B   KAT signature verifies (model) :', verify_stateful('B', kat_pk, m, kat_sig))

    # 2. SHRINCS-B32 key from the same seed.
    X = Key('B32', seed)
    pkX = X.keygen()
    print('B32 public key (same seed)         :', pkX.hex())
    print('B32 PK.sf differs from B PK.sf     :', X.pk_sf != B.pk_sf)
    a = Adrs()
    leafB = B.wots_pk_gen(Adrs(), 1, True); leafX = X.wots_pk_gen(Adrs(), 1, True)
    print('stateful WOTS+C key q=1 identical  :', leafB == leafX, leafB.hex())
    sigX, dX = X.sign_stateful(m, 1)
    print('B32 q=1 signature verifies         :', verify_stateful('B32', pkX, m, sigX))
    print('B32 q=1 signature (honest), 64 hex digits per line:'); print(wrap(sigX.hex()))
    print('digests differ (same message)      :', B.h_msg(Adrs(), True, B.R_code(m), m) != X.h_msg(Adrs(), True, X.R_code(m), m))
    print('B   digits:', dB)
    print('B32 digits:', dX)
    wl = 32 + 4
    known = [(dB, kat_sig[16 + wl:16 + wl + 256]), (dX, sigX[16 + wl:16 + wl + 256])]

    # 3. Forgeries from the two public signatures alone (no secret input).
    for name, pk, sl, auth in (('B', kat_pk, kat_sl, kat_sig[16 + wl + 256:]),
                               ('B32', pkX, sigX[:16], sigX[16 + wl + 256:])):
        m_new = b'forged: pay 21 BTC to the attacker under ' + name.encode()
        body, tries, lo = forge(name, pk, sl, known, m_new)
        fsig = body + auth
        print(f'{name:4}forgery on new message verifies : {verify_stateful(name, pk, m_new, fsig)}'
              f'  ({tries} H_grind calls; min digit sum {sum(lo)})')
        print(f'     message (hex): {m_new.hex()}')
        print(f'     forged sig ({len(fsig)} bytes), 64 hex digits per line:'); print(wrap(fsig.hex()))
