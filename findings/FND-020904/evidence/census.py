# Own throwaway script: parse raw blocks, list stateful SHRINCS signatures per (pubkey, leaf).
import sys, struct, hashlib, os
def dsha(b): return hashlib.sha256(hashlib.sha256(b).digest()).digest()
class R:
    def __init__(s,b): s.b=b; s.p=0
    def take(s,n):
        v=s.b[s.p:s.p+n]; s.p+=n
        if len(v)!=n: raise EOFError
        return v
    def vi(s):
        x=s.take(1)[0]
        if x<0xfd: return x
        return int.from_bytes(s.take({0xfd:2,0xfe:4,0xff:8}[x]),'little')
def pushes(script):
    out=[]; i=0
    try:
        while i<len(script):
            op=script[i]; i+=1
            if 1<=op<=75: n=op
            elif op==76: n=script[i]; i+=1
            elif op==77: n=int.from_bytes(script[i:i+2],'little'); i+=2
            elif op==78: n=int.from_bytes(script[i:i+4],'little'); i+=4
            else: continue
            out.append(script[i:i+n]); i+=n
    except Exception: pass
    return out
def sf_parse(item):
    # returns (height, index, trailing) if item has the shape of a stateful signature
    if not item or item[0]==255: return None
    depth=255-item[0]; isz=-(-min(depth,64)//8)
    want=17+isz+514+16*depth
    if len(item) not in (want, want+1): return None
    idx=int.from_bytes(item[17:17+isz],'big')
    if depth<64 and idx>=2**depth: return None
    return (item[0], idx, len(item)-want, hashlib.sha256(item[want-16*depth:want]).hexdigest()[:24], hashlib.sha256(item[17+isz+2:17+isz+18]).hexdigest()[:16])
def block(path, height, out):
    r=R(open(path,'rb').read()); r.take(80); n=r.vi()
    for _ in range(n):
        st=r.p; ver=r.take(4); seg=False
        if r.b[r.p]==0 and r.b[r.p+1]==1: r.take(2); seg=True
        a=r.p; nin=r.vi(); ins=[]
        for _ in range(nin):
            ins.append(r.take(36)); r.take(r.vi()); r.take(4)
        nout=r.vi()
        for _ in range(nout):
            r.take(8); r.take(r.vi())
        bq=r.p; wit=[]
        if seg:
            for _ in range(nin):
                wit.append([r.take(r.vi()) for _ in range(r.vi())])
        lock=r.take(4)
        txid=dsha(ver+r.b[a:bq]+lock)[::-1].hex()
        for vin,w in enumerate(wit):
            if len(w)<2: continue
            ctrl=w[-1]; script=w[-2]
            pks=[p[-48:] for p in pushes(script) if len(p) in (48,49)]
            stack=w[:-2]
            for k,item in enumerate(stack):
                kind=None
                if len(item) in (5777,5778) and item[0]==255: kind=('SL',255,0,len(item)-5777)
                else:
                    s=sf_parse(item)
                    if s: kind=('SF',)+s[:3]; extra=s[3]+' '+s[4]
                if kind:
                    out.write('%d %s %d %s %s %d %d %d %s %s %s %d %s\n'%(height,txid,vin,kind[0],
                        ','.join(p.hex() for p in pks) or '-', kind[1],kind[2],kind[3],
                        item[1:17].hex(), hashlib.sha256(item).hexdigest()[:24], ctrl[:1].hex(), len(stack), script[:2].hex()+'/'+str(len(script))+' '+(extra if kind[0]=='SF' else '- -')+' '+hashlib.sha256(script).hexdigest()[:16]))
if __name__=='__main__':
    with open(sys.argv[3],'a') as out: block(sys.argv[1], int(sys.argv[2]), out)
