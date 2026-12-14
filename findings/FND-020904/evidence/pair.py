# Own throwaway script: given two txs spending one single-key output type, show message-independently
# that both stateful signatures open the same WOTS+C one-time key at different chain positions.
import sys, itertools
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sfverify import tw, adrs, chain
from census import R, pushes
def sig_of(hexpath):
    r=R(bytes.fromhex(open(hexpath).read().strip())); r.take(4); assert r.take(2)==b'\x00\x01'
    nin=r.vi()
    for _ in range(nin): r.take(36); r.take(r.vi()); r.take(4)
    for _ in range(r.vi()): r.take(8); r.take(r.vi())
    w=[r.take(r.vi()) for _ in range(r.vi())]
    pk=pushes(w[-2])[0][-48:]
    return pk, w[0]
def split(sig):
    ind=sig[0]; depth=255-ind; isz=-(-min(depth,64)//8)
    idx=int.from_bytes(sig[17:17+isz],'big'); fs=sig[17+isz:]
    return ind, idx, depth, [fs[2+k*16:18+k*16] for k in range(32)], fs[514:514+16*depth], int.from_bytes(fs[:2],'big')
def root_from(pk_seed, ind, idx, depth, tips, auth):
    node=tw(pk_seed, adrs(ind,idx,17), b''.join(tips))
    for lvl in range(depth):
        a=idx>>lvl; sib=auth[lvl*16:(lvl+1)*16]
        node=tw(pk_seed, adrs(ind+lvl+1,a>>1,18), node+sib if a%2==0 else sib+node)
    return node
pk1,s1=sig_of(sys.argv[1]); pk2,s2=sig_of(sys.argv[2])
assert pk1==pk2
pk_seed, sf_root = pk1[:16], pk1[32:]
ind,idx,depth,v1,auth1,c1=split(s1); ind2,idx2,_,v2,auth2,c2=split(s2)
assert (ind,idx)==(ind2,idx2)
print('pubkey',pk1.hex()); print('leaf height',ind,'index',idx,'grind counters',c1,c2,'same auth path',auth1==auth2,'R differ',s1[1:17]!=s2[1:17])
pos=[]; amb=[]
for k in range(32):
    found=None
    if v1[k]!=v2[k]:
        for a in range(16):
            for b in range(a+1,16):
                if chain(v1[k],a,b,pk_seed,ind,idx,k)==v2[k]: found=(a,b)
                if chain(v2[k],a,b,pk_seed,ind,idx,k)==v1[k]: found=(b,a)
        assert found, 'chain %d: values unrelated'%k
    else: amb.append(k)
    pos.append(found)
tips=[chain(v1[k],pos[k][0],15,pk_seed,ind,idx,k) if pos[k] else None for k in range(32)]
sol=None
for combo in itertools.product(range(16), repeat=len(amb)):
    t=list(tips)
    for k,a in zip(amb,combo): t[k]=chain(v1[k],a,15,pk_seed,ind,idx,k)
    if root_from(pk_seed,ind,idx,depth,t,auth1)==sf_root:
        sol=combo; break
assert sol is not None, 'no consistent root'
for k,a in zip(amb,sol): pos[k]=(a,a)
i1=[p[0] for p in pos]; i2=[p[1] for p in pos]
print('indexes sig1',i1,'sum',sum(i1)); print('indexes sig2',i2,'sum',sum(i2))
print('root recomputed from both == sf_root in pubkey: True')
low=[min(a,b) for a,b in pos]
print('chains where the two signatures differ:',sum(a!=b for a,b in pos),'of 32; lowest revealed position per chain sums to',sum(low))
