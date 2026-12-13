"""Independent model of shrincs-simplicity-verifier @9d3791a (shrincs/*.simf, sphincs/*.simf),
written from a reading of the source. Never runs upstream code. Usage: python3 -I simp_model.py <wit>..."""
import hashlib, json, re, sys

def sha(b): return hashlib.sha256(b).digest()
def be(x, n): return x.to_bytes(n, 'big')
def adrs(layer, t1, t2, typ, w1, w2, w3):
    return be(layer,4)+be(t1,4)+be(t2,8)+be(typ,4)+be(w1,4)+be(w2,4)+be(w3,4)

# ---- parser for simfony witness value syntax
def parse(s):
    toks = re.findall(r'0x[0-9a-fA-F]+|\d+|Left|Right|[()\[\],]', s)
    pos = 0
    def val():
        nonlocal pos
        t = toks[pos]
        if t in ('Left', 'Right'):
            pos += 1; assert toks[pos] == '('; pos += 1
            v = val(); assert toks[pos] == ')'; pos += 1
            return (t, v)
        if t in '([':
            close = ')' if t == '(' else ']'
            pos += 1; items = []
            while toks[pos] != close:
                items.append(val())
                if toks[pos] == ',': pos += 1
            pos += 1
            return tuple(items) if t == '(' else list(items)
        pos += 1
        return int(t, 16) if t.startswith('0x') else int(t)
    v = val(); assert pos == len(toks); return v

N16 = 1 << 128
def b16(x): assert 0 <= x < N16; return be(x, 16)

class Ctx:
    def __init__(s, seed): s.P = b16(seed) + bytes(48); s.seed = seed
    def tw(s, a, m): return sha(s.P + a + m)

def wots_pk_from_sig(c, digest16, sigvals, layer, t1, t2, keypair, typ_hash, typ_pk):
    digits = []
    for byte in digest16:
        digits += [(byte >> 6) & 3, (byte >> 4) & 3, (byte >> 2) & 3, byte & 3]
    total = sum(digits)
    tips = []
    for i, (d, v) in enumerate(zip(digits, sigvals)):
        x = b16(v)
        for j in range(d, 3):
            x = c.tw(adrs(layer, t1, t2, typ_hash, keypair, i, j), x)[:16]
        tips.append(x)
    pk = c.tw(adrs(layer, t1, t2, typ_pk, keypair, 0, 0), b''.join(tips))[:16]
    return total, pk

def uxmss(c, message, pk_root, sig):
    (r, ctr, chains), path, key_idx = sig
    m = sha(adrs(0,0,0,4,0,0,0) + be(r,32) + b16(c.seed) + b16(pk_root) + be(message,32))[:16]
    g = sha(adrs(0,0,0,3,key_idx,0,0) + b16(c.seed) + m + be(ctr,4))[:16]
    total, node = wots_pk_from_sig(c, g, chains, 0,0,0, key_idx, 0, 1)
    ok = (total == 140)
    right = (key_idx == 207)
    h = 1 if key_idx == 207 else (207 - key_idx) % 2**32
    for el in path:
        l, rr = (b16(el), node) if right else (node, b16(el))
        node = c.tw(adrs(0,0,0,2,0,h,0), l + rr)[:16]
        h = (h + 1) % 2**32; right = True
    return ok, node, {'key_idx': key_idx, 'path_len': len(path), 'wots_sum': total}

def bits(x, off, ln, width=256): return (x >> (width - off - ln)) & ((1 << ln) - 1)

def sphincs(c, message, pk_root, sig):
    (R, (parts4, parts1)), ht = sig
    dig = int.from_bytes(sha(adrs(0,0,0,14,0,0,0) + be(R,32) + b16(c.seed) + b16(pk_root) + be(message,32)), 'big')
    idxs = [bits(dig, 22*i, 22) for i in range(6)]
    ok = idxs[5] == 0
    ht24 = bits(dig, 132, 24)
    leaf0, tree0 = ht24 & 0xFFF, ht24 >> 12
    t2 = tree0 * 4096 + leaf0
    roots = []
    for i, (sk, path) in enumerate(list(parts4) + list(parts1)):
        node = c.tw(adrs(0,0,t2,6,i,0,idxs[i]), b16(sk))[:16]
        ti = idxs[i]
        for h, el in enumerate(path):
            left = ti % 2 == 0; ti //= 2
            node = c.tw(adrs(0,0,t2,7,i,h+1,ti), (node + b16(el)) if left else (b16(el) + node))[:16]
        roots.append(node)
    msg = c.tw(adrs(0,0,t2,8,0,0,0), b''.join(roots))[:16]
    layer_info = []
    leaf, tree = leaf0, tree0
    for layer, ((r, ctr, chains), path) in enumerate(ht):
        g = sha(adrs(layer,0,tree,13,leaf,0,0) + b16(c.seed) + msg + be(ctr,4))[:16]
        total, node = wots_pk_from_sig(c, g, chains, layer, 0, tree, leaf, 10, 11)
        ok &= total == 140
        k = leaf
        for h, el in enumerate(path):
            left = k % 2 == 0; k //= 2
            node = c.tw(adrs(layer,0,tree,12,0,h+1,k), (node + b16(el)) if left else (b16(el) + node))[:16]
        msg = node
        layer_info.append({'layer': layer, 'tree': tree, 'leaf': leaf, 'wots_sum': total})
        leaf, tree = tree & 0xFFF, tree >> 12
    return ok, msg, {'fors_idx': idxs, 'bits_110_131': bits(dig,110,22), 'bits_138_159_of_20B': bits(dig,138,22), 'ht': layer_info}

def verify(proof):
    message, (seed, pk_root), sig, root_part = proof
    c = Ctx(seed)
    if sig[0] == 'Left':
        ok, sf, info = uxmss(c, message, pk_root, sig[1]); pair = sf + b16(root_part)
    else:
        ok, sl, info = sphincs(c, message, pk_root, sig[1]); pair = b16(root_part) + sl
    root = c.tw(adrs(0,0,0,16,0,0,0), pair)[:16]
    return ok and root == b16(pk_root), info

if __name__ == '__main__':
    for f in sys.argv[1:]:
        w = json.load(open(f))
        res, info = verify(parse(w['PROOF']['value']))
        print(f.split('/')[-1], 'ACCEPT' if res else 'REJECT', info)
