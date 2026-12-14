"""Replay a fresh restart at every durable cut, with no external progress."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hashlib import sha256,shake_256
from argparse import ArgumentParser
import json
from machine import K,U,layout,SIZE,State,replace,resolve,restart,relabel,parse


def arrays(name):
    data = shake_256(name.encode()).digest(6*(K+1))
    pos = sorted(set(int.from_bytes(data[i:i+4],'big')
                     for i in range(0,5*(K+1),4)))[:K+1]
    assert len(pos)==K+1
    return pos,[c+1 for c in data[-K:]]


def sha(b):
    return sha256(b).hexdigest()


def one(g,name,positions,v,j,peak=False):
    P,W,R,V,H,L=g
    limit=2*(2*R+V)+1
    d=dict(zip(positions,v,strict=True))
    present=int(j in d)
    stable = State.make(positions,v,False,U//32-1)
    pending = State.make(positions,v,True,j)
    x=stable.image(g)
    assert len(x)==SIZE and restart(g,x)==(stable,None)
    x=replace(g,x,relabel(g,x,True,j))
    assert x==pending.image(g) and restart(g,x)==(pending,None)
    assert replace(g,x,relabel(g,x,False,U//32-1))==stable.image(g)
    plan=list(resolve(g,x))
    assert len(plan)<=(3 if present else limit)
    if peak:
        assert len(plan)==limit
    d[j]=d.get(j,0)+1
    expected=State.make(sorted(d),[d[t] for t in sorted(d)],False,j//32)
    trace=[]
    for idx,(page,body) in enumerate(plan):
        assert page==0 if idx%2==0 else page!=0
        prev=x
        x=replace(g,x,(page,body))
        assert prev!=x
        # The only persistent input to this computation is the file x.
        state,more=restart(g,x)
        assert state==expected
        assert more==(plan[idx+1] if idx+1<len(plan) else None)
        trace.append([page,parse(g,x)[2],sha(x)])
    assert x==expected.image(g)
    assert expected.positions()==sorted(d)
    assert dict(zip(expected.positions(),[x+1 for x in expected.values],strict=True))==d
    print(name,len(d)-1+present,j,len(plan),sha(x)[:12],flush=True)
    return dict(page_size=P,name=name,count=len(positions),address=j,present=present,
                initial=sha(pending.image(g)),final=sha(x),writes=trace)


def stop(g,a,v):
    stable=State.make(a,v,False,13)
    j=U-1 if a[-1]!=U-1 else a[0]-1
    assert j not in a
    pending=State.make(a,v,True,j)
    x=replace(g,stable.image(g),relabel(g,stable.image(g),True,j))
    assert restart(g,x)==(pending,None)
    try:
        next(resolve(g,x))
    except ValueError as exc:
        assert str(exc)=="Successor exceeds capacity"
    else:
        raise AssertionError("capacity")
    assert replace(g,x,relabel(g,x,False,13))==stable.image(g)


def small(g):
    for i in range(8):
        yield one(g,"empty-"+str(i),[],[],[0,1,31,32,U//2-1,U//2,U-2,U-1][i])
    a=[0,1,31,32,63,64,2**23,2**27,2**31,U-2,U-1]
    for i,j in enumerate(a):
        v=[256]*len(a)
        v[i]=[1,2,254,255][i%4]
        yield one(g,"occupied-"+str(i),a,v,j)
    for i,j in enumerate([2,30,33,126,U//2-1,U//2+1,U-3]):
        yield one(g,"gap-"+str(i),a,[256]*len(a),j)
    p,v=arrays("small")
    for k in (2,5,32,257,900,1701):
        yield one(g,"scattered-"+str(k),p[:k],v[:k],p[k//2]+1)
    for i in range(3):
        # Equal pages cause no physical move.
        yield one(g,"equal-"+str(i),[4,8,12],[1]*3,4*i+1)


def large(g):
    P,W,R,V,H,L=g
    a,v=arrays("full")
    stop(g,a[:K],v)
    for n in ((0,1,2,3) if P==4096 else (0,1)):
        j=a[201]
        positions=a[:201]+a[202:K+1-n]
        w=v[:len(positions)]
        if n==0:
            # Fill the last active slot and then count 255 as 256 elsewhere.
            w[0]=255
            yield one(g,"full-early",positions,w,positions[0])
            w[-1]=254
            yield one(g,"full-late",positions,w,positions[-1])
        else:
            yield one(g,"header-"+str(n),positions,w,j,n==1)
    if P!=4096:
        return
    for i in (P-1,P,2*P,3*P-1,V*P-1,V*P):
        yield one(g,"cross-"+str(i),a[:i]+a[i+1:V*P+2],v[:V*P+1],a[i])
    # Inserting into the final all-zero byte pattern with index zero leaves
    # every data page unchanged.
    yield one(g,"top",list(range(U-K+1,U)),[1]*(K-1),U-K)
    yield one(g,"bottom",list(range(1,K)),[256]*(K-1),0)


def run(full,p):
    g=layout(p)
    P,W,R,V,H,L=g
    stats=list(small(g))
    if full:
        stats+=list(large(g))
    reads=[r for s in stats for r in s['writes']]
    modes=sorted(set(r[1] for r in reads))
    print(len(stats),"files,",len(reads),"cut checks,",max(len(s["writes"]) for s in stats),
          "max writes. Modes after writes",modes,flush=True)
    if full:
        assert modes==[0]+list(range(2,4+V+2*R))
    return (json.dumps(stats,sort_keys=True,indent=2)+"\n").encode()


if __name__=="__main__":
    p=ArgumentParser()
    p.add_argument("--full",action="store_true")
    p.add_argument("--save",type=Path)
    p.add_argument("--page",type=int,default=4096,choices=[512,1024,2048,4096])
    args=p.parse_args()
    data=run(args.full,args.page)
    print(sha(data))
    if args.save:
        with args.save.open("xb") as f:
            f.write(data)
