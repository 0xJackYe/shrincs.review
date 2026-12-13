"""R1 top XMSS path study. Python 3.10+. Fixed public test data only."""
from hashlib import sha256
from struct import pack
from time import perf_counter
from statistics import median
from fractions import Fraction
from itertools import combinations

H = 9
N = 1 << H
SEED = sha256(bytes(range(32,48))+bytes(48))
DUMMY = bytes(range(16))

def digest(kind, a, b, c, payload):
    ctx = SEED.copy()
    ctx.update(pack('>BQBIII',4,0,kind,a,b,c))
    ctx.update(payload)
    return ctx.digest()[:16]

def leaf(i):
    tips = []
    for k in range(35):
        value = digest(5,i,k,0,DUMMY)
        for step in range(15):
            value = digest(0,i,k,step,value)
        tips.append(value)
    return digest(1,i,0,0,b''.join(tips))

def join(h,i,left,right):
    return digest(2,0,h,i,left+right)

def tree():
    levels = [[leaf(i) for i in range(N)]]
    for h in range(1,H+1):
        lower = levels[-1]
        levels.append([join(h,i,lower[2*i],lower[2*i+1]) for i in range(len(lower)//2)])
    return levels

def walk(index, value, path):
    # value models the public leaf already recovered during verification.
    branch = [value]
    for h,sibling in enumerate(path,1):
        left,right = (sibling,value) if index&1 else (value,sibling)
        index >>= 1
        value = join(h,index,left,right)
        branch.append(value)
    return branch

def upper(old,target,path,branch):
    split = (old^target).bit_length()-1
    if split < 0:
        return path
    return [branch[split]] + path[split+1:]

def build(h,i):
    if h == 0:
        return leaf(i)
    return join(h,i,build(h-1,2*i),build(h-1,2*i+1))

def finish(target,known):
    return [build(h,(target>>h)^1) for h in range(H-len(known))] + known

def cost(r):
    return 571*((1<<r)-1)-r

def expected(m):
    return sum((570*(1<<h)+(1<<h)-1)*Fraction(N-(1<<(h+1)),N)**m
               for h in range(H))

def check_union():
    # Enumerate all nonempty histories in an eight-leaf tree.
    total = 0
    for m in range(1,9):
        for archive in combinations(range(8),m):
            known = {(h,(i>>h)^side) for h in range(3) for i in archive for side in (0,1)}
            for target in range(8):
                missing = [h for h in range(3) if (h,(target>>h)^1) not in known]
                r = max(0,min(i^target for i in archive).bit_length()-1)
                assert missing == list(range(r))
                total += 1
    print('archive checks',total)

def check():
    levels = tree()
    # Public reference outputs from TVS-000006/438.
    assert levels[0][511].hex() == "3355f4c1b30f4d20b44dbf4e57b7a1aa"
    assert levels[8][1].hex() == "f09425c0cc5f1f8b0902db878a664bb0"
    assert levels[9][0].hex() == "017bd5a63a0ec4689a6e7ab02a58182b"
    # Regenerate every sibling independently of the bottom-up oracle.
    regenerated = {(h,i): build(h,i) for h in range(H) for i in range(N>>h)}
    paths = [[levels[h][(i>>h)^1] for h in range(H)] for i in range(N)]
    work = 0
    for old in range(N):
        branch = walk(old,levels[0][old],paths[old])
        assert branch[-1] == levels[-1][0]
        for target in range(N):
            known = upper(old,target,paths[old],branch)
            r = H-len(known)
            prefix = [regenerated[h,(target>>h)^1] for h in range(r)]
            assert prefix+known == paths[target]
            work += cost(r)
    assert Fraction(work,N*N) == expected(1)
    print('all pairs',N*N,'unassisted',cost(H),'worst assisted',cost(H-1))
    for m in (1,2,4,8,16,32):
        print('history, mean work, saving',m,float(expected(m)),float(cost(H)-expected(m)))
    # Independently generate the missing subtrees for every possible split.
    branch = walk(0,levels[0][0],paths[0])
    for target in [0]+[1<<j for j in range(H)]:
        assert finish(target,upper(0,target,paths[0],branch)) == paths[target]
    # Recompute both versions without the oracle tree in the timed function.
    for target in (256,32):
        assisted = upper(0,target,paths[0],branch)
        for nodes in ([],assisted):
            times = []
            for _ in range(5):
                start = perf_counter()
                got = finish(target,nodes)
                times.append(perf_counter()-start)
                assert got == paths[target]
            print('target, bytes supplied, median seconds',target,16*len(nodes),median(times))

if __name__ == '__main__':
    check_union()
    check()
