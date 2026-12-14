"""Matched comparison. Run through verify.py with the four pinned modules."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))

import machine as original
from machine import K,U,State,relabel,replace,layout,parse
from trials import arrays
from adapter import inspect,plan,restart


def probe(p,name,a,v,j):
    g=layout(p)
    old=State.make(a,v,True,j)
    z=old.image(g)
    assert restart(g,z)==(old,None)
    data=dict(zip(a,v,strict=True))
    data[j]=data.get(j,0)+1
    out=State.make(sorted(data),[data[i] for i in sorted(data)],False,j//32)
    wanted=out.image(g)
    calls=list(plan(g,z))
    first=inspect(g,replace(g,z,calls[0]))[4]
    controls=sum(page==0 for page,_ in calls)
    assert len(calls)<=4*g[2]+g[3]+2
    record=dict(name=name,page_size=p,count=len(a),address=j,initial=sha256(z).hexdigest(),
                final=sha256(wanted).hexdigest(),writes=[])
    baseline=dict(record,present=int(j in a),writes=[])
    prior=z
    for pair in original.resolve(g,z):
        prior=replace(g,prior,pair)
        baseline['writes'].append([pair[0],parse(g,prior)[2],sha256(prior).hexdigest()])
    assert prior==wanted
    assert len(calls)<=len(baseline['writes'])
    assert controls<=sum(page==0 for page,_,_ in baseline['writes'])
    distance=sum(z[i:i+p]!=wanted[i:i+p] for i in range(0,65536,p))
    assert distance<=len(calls)
    for i,repl in enumerate(calls):
        before=z
        z=replace(g,z,repl)
        assert z!=before
        actual,pair=restart(g,z)
        assert actual==out
        assert pair==(calls[i+1] if i+1<len(calls) else None)
        record['writes'].append([repl[0],inspect(g,z)[4],sha256(z).hexdigest()])
    assert z==wanted
    if first>=1816:
        assert len(calls)<=distance+2 and controls<=3
    if name=="header-1":
        assert len(calls)==g[2]+g[3]+3 and controls==3
        assert first>=1816 and distance==65536//p==len(calls)-2
        print(p,"bytes per page,",distance,"pages differ,",len(calls),"writes,",controls,"control",flush=True)
    return record,baseline


def small(g):
    for i in range(8):
        yield ("empty-"+str(i),[],[],[0,1,31,32,U//2-1,U//2,U-2,U-1][i])
    a=[0,1,31,32,63,64,2**23,2**27,2**31,U-2,U-1]
    for i,j in enumerate(a):
        v=[256]*len(a)
        v[i]=[1,2,254,255][i%4]
        yield ("occupied-"+str(i),a,v,j)
    for i,j in enumerate([2,30,33,126,U//2-1,U//2+1,U-3]):
        yield ("gap-"+str(i),a,[256]*len(a),j)
    p,v=arrays("small")
    for k in (2,5,32,257,900,1701):
        yield ("scattered-"+str(k),p[:k],v[:k],p[k//2]+1)
    for i in range(3):
        # Equal pages cause no physical move.
        yield ("equal-"+str(i),[4,8,12],[1]*3,4*i+1)


def large(g):
    P,W,R,V,H,L=g
    a,v=arrays("full")

    for n in ((0,1,2,3) if P==4096 else (0,1)):
        j=a[201]
        positions=a[:201]+a[202:K+1-n]
        w=v[:len(positions)]
        if n==0:
            # Exercise two different updates at full occupancy.
            w[0]=255
            yield ("full-early",positions,w.copy(),positions[0])
            w[-1]=254
            yield ("full-late",positions,w.copy(),positions[-1])
        else:
            yield ("header-"+str(n),positions,w,j)
    if P!=4096:
        return
    for i in (P-1,P,2*P,3*P-1,V*P-1,V*P):
        yield ("cross-"+str(i),a[:i]+a[i+1:V*P+2],v[:V*P+1],a[i])
    # Inserting into the final all-zero byte pattern with index zero leaves
    # every data page unchanged.
    yield ("top",list(range(U-K+1,U)),[1]*(K-1),U-K)
    yield ("bottom",list(range(1,K)),[256]*(K-1),0)



def force_tests(p,k):
    g=layout(p)
    all_pos=list(range(U-k-2,U))
    v=[i%256+1 for i in range(k)]
    for a,b in ((0,1),(1,3),(2,0),(k//2,1)):
        pos=[v for i,v in enumerate(all_pos) if i not in (a,b)]
        j=all_pos[a]
        check,ref=probe(p,f"extra-{k}-{p}-{a}",pos,v,j)
        raw=check['writes']
        assert raw[0][1]<1816 and any(q[1]==7 for q in raw)
        assert len(raw)<len(ref["writes"])
        print("fallback",k,p,a,b,len(ref["writes"]),len(raw),flush=True)


def whole(p):
    g=layout(p)
    j=2**30+31
    positions=[0,j-1,j+1,U-1]
    values=[256,1,255,256]
    f=State.make(positions,values,False,19).image(g)
    count=0
    for current in range(256):
        f=replace(g,f,relabel(g,f,True,j))
        held,step=restart(g,f)
        assert held.marked and held.label==j and step is None
        wanted=State.make(positions[:2]+[j]+positions[2:],values[:2]+[current+1]+values[2:],
                          False,j//32)
        writes=list(plan(g,f))
        assert current==0 or len(writes)==3
        for i,w in enumerate(writes):
            f=replace(g,f,w)
            state,next_write=restart(g,f)
            assert state==wanted
            assert next_write==(writes+[None])[i+1]
            count+=1
        assert f==wanted.image(g)
    try:
        relabel(g,f,True,j)
    except AssertionError:
        pass
    else:
        raise AssertionError("No pending label may select value 256")
    print("positive",p,256,"increments",count,"cuts",flush=True)


def boundary():
    a=list(range(U-K,U))
    for p in (512,1024,2048,4096):
        g=layout(p)
        state=State.make(a,[1]*K,True,0)
        image=state.image(g)
        assert restart(g,image)==(state,None)
        try:
            next(plan(g,image))
        except ValueError as e:
            assert str(e)=="Successor exceeds capacity"
        else:
            raise AssertionError("Expected the capacity limit")

def run(p,full,save):
    g=layout(p)
    cases=list(small(g))
    if full:
        cases+=list(large(g))
    current,previous=zip(*(probe(p,*case) for case in cases),strict=True)
    assert len(current)==(35 if not full else 38 if p<4096 else 48)
    loc=(512,1024,2048,4096).index(p)
    print("page size",p,"files",len(current),flush=True)
    for label,values,digests in [
        ("baseline",previous,[
                "29daf2ad3bcc87ddccbd8af4681f93351eedca6d61e810a570c4a5075cfc3d1e",
                "133ff31661de0dc1a91c219d9f7b6740a853ec5c7405671499140658649b9072",
                "00158bcbd00ed7254b36ed246bd7ec2b98c46e32fe0eccbc78280767a6bad0ee",
                "ecc763f55129dc5a35f7ab79f2047336419071f81eb32b878fc1afce18f8e7fe"
            ]),
        ("new",current,[
                "cc075e37c21115ac88cedb66e28bd1bf35e987727e06f26b6a5a91107b7af996",
                "fd39fd3e2cb43e1562f093478011dea34c06717dfdbcd47ad99fa7cea907f199",
                "69fcdf4a6e653a3a2d85431e6ca1f789a009280bc7bbd76394dc2ca32ba9a5c8",
                "0590567dd0f57257769ece4fd1699bbed950e49fee436925b3e5a3cc2f8a22e7"
            ])]:
        raw=(json.dumps(values,indent=2,sort_keys=True)+"\n").encode()
        digest=sha256(raw).hexdigest()
        writes=sum(len(c['writes']) for c in values)
        controls=sum(pg==0 for c in values for pg,_,_ in c['writes'])
        print(label,writes,"writes",controls,"control",digest,flush=True)
        if full:
            assert digest==digests[loc]
        if save:
            with (save/f"{label}-{p}.json").open('xb') as file:
                file.write(raw)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('page',type=int,choices=(512,1024,2048,4096))
    parser.add_argument('--full',action='store_true')
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error("Use assertions")
    whole(args.page)
    if args.page==512:
        force_tests(512,1300)
    if args.full and args.page==4096:
        force_tests(4096,K-1)
        boundary()
    run(args.page,args.full,args.save)
