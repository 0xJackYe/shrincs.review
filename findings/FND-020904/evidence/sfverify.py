# Own throwaway verifier for the SHRINCS stateful path, written from SHRINCS.md at R1.
import hashlib, json, sys
H256 = lambda b: hashlib.sha256(b).digest()
FH, CB, CC, SUM = 255, 4, 32, 240
def adrs(h, i, t, w1=0, w2=0, w3=0):
    return bytes([h]) + i.to_bytes(8,'big') + bytes([t]) + w1.to_bytes(4,'big') + w2.to_bytes(4,'big') + w3.to_bytes(4,'big')
def tw(pk_seed, a, m): return H256(pk_seed + bytes(48) + a + m)[:16]
def base16(x, n):
    out=[]
    for b in x:
        out += [b>>4, b&15]
    return out[:n]
def map_digest(pk_seed, d, h, i, ctr, pad=8):
    hashed = H256(pk_seed + bytes(48) + adrs(h,i,22)[:10] + d + bytes(pad) + ctr.to_bytes(2,'big'))[:16]
    idx = base16(hashed, CC)
    return idx if sum(idx)==SUM else None
def chain(node, start, stop, pk_seed, h, i, c):
    for j in range(start, stop):
        node = tw(pk_seed, adrs(h,i,16,0,c,j), node)
    return node
def hmsg(R, pk_seed, sf_root, h, i, M):
    leaf = bytes([h]) + i.to_bytes(8,'big')
    return H256(R + pk_seed + H256(R + pk_seed + sf_root + leaf + M) + leaf)
def verify(msg, sig, ctx, pk, pad=8, info=None):
    if len(ctx)>255 or len(pk)!=48 or len(sig)==0: return False
    pk_seed, sl_root, sf_root = pk[:16], pk[16:32], pk[32:]
    ind = sig[0]
    if ind == FH: return None
    if not 548 <= len(sig) <= 4619: return False
    R = sig[1:17]; depth = FH - ind
    isz = -(-min(depth,64)//8)
    idx = int.from_bytes(sig[17:17+isz],'big')
    if depth < 64 and idx >= 2**depth: return False
    fs = sig[17+isz:]
    if len(fs) != 2 + 512 + depth*16: return False
    bound = b'\x00' + bytes([len(ctx)]) + ctx + sl_root + msg
    d = hmsg(R, pk_seed, sf_root, ind, idx, bound)
    ctr = int.from_bytes(fs[:2],'big')
    ix = map_digest(pk_seed, d, ind, idx, ctr, pad)
    if ix is None: return False
    if info is not None:
        info['ctr']=ctr; info['leaf']=(idx,ind)
        info['smallest']=next(c for c in range(65536) if map_digest(pk_seed,d,ind,idx,c,pad))
    tips = b''.join(chain(fs[2+k*16:18+k*16], ix[k], 15, pk_seed, ind, idx, k) for k in range(CC))
    node = tw(pk_seed, adrs(ind,idx,17), tips)
    auth = fs[514:]
    for lvl in range(depth):
        a = idx >> lvl
        par = adrs(ind+lvl+1, a>>1, 18)
        sib = auth[lvl*16:(lvl+1)*16]
        node = tw(pk_seed, par, node+sib if a%2==0 else sib+node)
    return node == sf_root
def leaf_select(shape, depth, ctr):
    if shape==0:
        if ctr==depth: return (0, FH-depth)
        if ctr<depth: return (1, FH-1-ctr)
    else:
        if depth>=64 or ctr < 2**depth: return (ctr, FH-depth)
    return None
if __name__ == '__main__':
    k = json.load(open(sys.argv[1]))
    print('commit', k.get('_commit'))
    for c in k['cases']:
        pk = bytes.fromhex(c['pubkey'])
        print('case shape',c['shape'],'depth',c['depth'],'stateful',len(c['stateful']),'stateless',len(c.get('stateless',[])), 'keys', sorted(c['stateful'][0].keys()))
        for s in c['stateful']:
            info={}
            ctx = bytes.fromhex(s.get('ctx',''))
            ok = verify(bytes.fromhex(s['msg']), bytes.fromhex(s['sig']), ctx, pk, 8, info)
            exp = leaf_select(c['shape'], c['depth'], s['ctr'])
            flag = '' if ok and info.get('leaf')==exp and info['ctr']==info['smallest'] else '  <<<<'
            if flag or s['ctr'] in (0, c['depth']):
                ok4 = verify(bytes.fromhex(s['msg']), bytes.fromhex(s['sig']), ctx, pk, 4)
                print('  ctr',s['ctr'],'ok8',ok,'ok4',ok4,'leaf',info.get('leaf'),'expected',exp,'grind',info.get('ctr'),info.get('smallest'),flag)
