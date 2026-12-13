"""FND-015092, Python 3.10+. Synthetic public leaves, no keys or signatures."""
from hashlib import sha256
from itertools import product

def parent(i, left, right):
    # UXMSS-255. Cached seed block represented explicitly for the digest.
    address = bytes([255-i]) + bytes(8) + bytes([18]) + bytes(12)
    return sha256(bytes(64) + address + left + right).digest()[:16]

def tree():
    leaves = [sha256(str(i).encode()).digest()[:16] for i in range(256)]
    paths = [[] for _ in leaves]
    def build(i):
        if i == 255:
            return leaves[i]
        child = build(i+1)
        paths[i].append(child)
        for j in range(i+1,256):
            paths[j].append(leaves[i])
        return parent(i,child,leaves[i])
    root = build(0)
    return root, [(i,x,tuple(paths[i])) for i,x in enumerate(leaves)]

def serial(row, depth, combine):
    c,node,path = row
    index = int(c < depth)
    for level,sibling in enumerate(path):
        i = len(path)-1-level
        if index & 1:
            node = combine(i,sibling,node)
        else:
            node = combine(i,node,sibling)
        index >>= 1
    return node

def reuse(row, previous, depth, combine):
    """Caller supplies parsed rows of one key, previous already checked.
    Tuple slices here model byte spans. Use views to avoid copying them.
    """
    c,node,path = row
    count = 0
    if previous is not None and previous[0] < c:
        _,prev_leaf,old = previous
        count = len(path)-len(old)
        for j in range(count):
            i = len(path)-1-j
            node = (combine(i,path[j],node) if j == 0 and c < depth
                    else combine(i,node,path[j]))
        if node == old[0] and path[count] == prev_leaf and path[count+1:] == old[1:]:
            return None,count  # same root as previous
    for j in range(count,len(path)):
        i = len(path)-1-j
        node = (combine(i,path[j],node) if j == 0 and c < depth
                else combine(i,node,path[j]))
    return node,len(path)

def check_batch(rows, root):
    previous = None
    total = 0
    for row in rows:
        result,paid = reuse(row,previous,255,parent)
        assert result is None or result == root
        total += paid
        previous = row
    assert total == len(rows[-1][2])
    print(len(rows), 'rows, separate/shared path hashes', sum(len(r[2]) for r in rows),total)

def check_real():
    root,rows = tree()
    for row in rows:
        assert serial(row,255,parent) == root
    pairs = 0
    for c,row in enumerate(rows):
        for previous in rows[:c]:
            result,paid = reuse(row,previous,255,parent)
            assert result is None and paid == len(row[2])-len(previous[2])
            pairs += 1
    print('increasing pairs',pairs)
    for batch in (rows[:16],rows[-16:],rows,rows[::17]):
        check_batch(batch,root)

def check_toy():
    # Enumerate every possible one-bit parent function, including constants
    # and collisions. All leaves and sibling strings vary independently.
    cases = hits = 0
    for depth in range(1,6):
        for truth in product((0,1),repeat=4):
            def bit(i,left,right):
                return truth[2*left+right] ^ (i&1)
            rows = [(c,bits[0],bits[1:]) for c in range(depth+1)
                    for bits in product((0,1),repeat=1+min(c+1,depth))]
            roots = [serial(row,depth,bit) for row in rows]
            for previous,old_root in zip(rows,roots):
                for row,expected in zip(rows,roots):
                    result,paid = reuse(row,previous,depth,bit)
                    assert (old_root if result is None else result) == expected
                    assert paid <= len(row[2])
                    cases += 1
                    hits += result is None
    print('toy row pairs, hits',cases,hits)

if __name__ == '__main__':
    check_real()
    check_toy()
