"""Check the transfer from file positions to the counting model on small trees.

Four bottom pages contain four digests each. Enumerate every placement of
additional digests strictly above that mandatory row, mixing slots on the
header and three data pages. Use two separated positions even for i == j.
"""
from collections import Counter
from itertools import combinations_with_replacement

D = 2
PAGE_SLOTS = 4
BOTTOM = 1 << D


def read(saved, i, j):
    # Upper pages have positive addresses (header zero). Negative numbers
    # denote the distinct aligned pages of mandatory bottom digests.
    a = i*PAGE_SLOTS
    b = j*PAGE_SLOTS+2
    result = {0}
    todo = [(0,0)]
    while todo:
        depth,pos = todo.pop()
        if depth == D+2:
            if pos not in {a,b}:
                result.add(-1-pos//PAGE_SLOTS)
            continue
        place = saved.get((depth,pos))
        if place is not None and a>>(D+2-depth) != pos and b>>(D+2-depth) != pos:
            result.add(place//PAGE_SLOTS)
        else:
            todo.extend(((depth+1,2*pos),(depth+1,2*pos+1)))
    return result


def project(saved):
    out = {}
    # Retain the first encountered slot per bottom interval in top-down
    # order. It is an actual slot fetched on every idle entry there.
    for (d,k),slot in sorted(saved.items()):
        out.setdefault((d,k) if d<=D else (D,k>>(d-D)),slot)
    return out


def hierarchy(saved):
    # Use only the nearest recorded ancestor for each page or record.
    def nearest(d,k):
        for level in range(d,0,-1):
            if (level,k>>(d-level)) in saved:
                return saved[level,k>>(d-level)]
        return 0
    parent = {v:nearest(d-1,k//2) for (d,k),v in saved.items()}
    owner = [nearest(D,k) for k in range(BOTTOM)]
    mass = Counter(owner)
    paths = {}
    for r in [0,*parent]:
        seq = {r}
        v = r
        while v:
            v = parent[v]
            seq.add(v)
        paths[r] = seq
    for r in paths:
        count = sum(r in paths[x] for x in owner)
        assert count > 0 and count & (count-1) == 0
        if mass[r] == 3:
            assert any(y != r and r in paths[y] for y in owner)
    relevant = {r for x in owner if mass[x]>=2 for r in paths[x]}
    return owner, parent, paths, relevant


def charges(model,i,j,only_relevant=False):
    owner, parent, paths, relevant = model
    active = paths[owner[i]] | paths[owner[j]]
    pages = {0}
    pages.update(-1-k for k,r in enumerate(owner) if r in active)
    pages.update(r//PAGE_SLOTS for r,q in parent.items()
                 if r not in active and q in active and (not only_relevant or r in relevant))
    return pages


def main():
    nodes=[(d,j) for d in range(1,D+2) for j in range(1<<d)]
    cases = strict = 0
    for mask in range(1<<len(nodes)):
        flags = {node:1+(a*7)%15 for a,node in enumerate(nodes) if mask>>a&1}
        assert len(set(flags.values())) == len(flags)
        compact = project(flags)
        model = hierarchy(compact)
        for i,j in combinations_with_replacement(range(BOTTOM),2):
            direct = read(flags,i,j)
            projected = read(compact,i,j)
            actual = charges(model,i,j)
            reduced = charges(model,i,j,True)
            assert reduced <= actual == projected <= direct
            cases += 1
            strict += projected != direct
    assert cases==163840 and strict>0
    print(1<<len(nodes),"assignments,",cases,"comparisons,",strict,"strict reductions")


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run Python without optimization')
    main()
