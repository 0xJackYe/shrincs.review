"""Minimum WOTS-TW component suite. Python 3.9+, standard library only."""

from collections import Counter, defaultdict
from hashlib import sha256


def weight(b):
    return b // 16 + b % 16


def minimum(s):
    """Use the smaller of the checksum and the message digit sum."""
    assert 0 <= s <= 240
    if not s:
        return 1
    if s <= 30:
        return 8 * sum(2 * (2 * w > s) + (2 * w == s)
                       for w in map(weight, range(256)) if w <= s)
    return (61440 + s - 1) // s


def balance(rows, s):
    """Find a witness on this finite range. No assertion about general convergence."""
    high, low = [], []

    def classify(row):
        if sum(row) > s:
            high.append(row)
        elif sum(row) < s:
            low.append(row)

    for row in rows:
        classify(row)

    def transfer(x, y):
        # Exchanging u and u-1 moves exactly one unit of weight from x to y.
        for i, u in enumerate(x):
            if u and u - 1 in y:
                j = y.index(u - 1)
                x[i], y[j] = y[j], x[i]
                return True
        return False

    # Fixed tie breaking to make the stream reproducible across Python versions.
    seed = s

    def choose(pool):
        nonlocal seed
        seed = (1664525 * seed + 1013904223) % (1 << 32)
        return (seed * len(pool)) >> 32

    for _ in range(10000):
        if not high:
            assert not low and all(sum(x) == s for x in rows)
            return
        x, y = high.pop(), low.pop()
        if not transfer(x, y):
            z = rows[choose(rows)]
            if sum(z) == s:
                if not transfer(x, z):
                    transfer(z, y)
                classify(z)
            else:
                if high:
                    k = choose(high)
                    x, high[k] = high[k], x
                if low:
                    k = choose(low)
                    y, low[k] = low[k], y
        classify(x)
        classify(y)
    raise ValueError(f"unfinished weight assignment at {s}")


def weights(s):
    """An m by 16 table of weights. Byte offsets are assigned later."""
    m = minimum(s)
    if not s:
        return [[0] * 16]
    need = Counter(weight(b) for b in range(256) if weight(b) <= s)
    if s <= 30:
        pairs = []
        for u in range(s, (s - 1) // 2, -1):
            copies = need[u] * (8 if 2 * u == s else 16)
            pairs.extend([[u, s - u] + [0] * 14 for _ in range(copies)])
        return pairs

    # Sixteen copies of each byte. Split the remaining weight as evenly as possible.
    extra = 16 * (m - 256)
    q, rem = divmod(m * s - 61440, max(1, extra))
    counts = Counter({u: 16 * c for u, c in need.items()})
    counts[q] += extra - rem
    counts[q + 1] += rem
    pairs = []
    # Remove complementary pairs, including two equal weights for even totals.
    for u in range(30, (s - 1) // 2, -1):
        v = s - u
        times = counts[u] // 2 if u == v else min(counts[u], counts[v])
        counts[u] -= times
        counts[v] -= times
        counts[0] -= 14 * times
        pairs.extend([[u, v] + [0] * 14 for _ in range(times)])
    assert min(counts.values()) >= 0
    rest = sorted(counts.elements(), reverse=True)
    n = m - len(pairs)
    assert len(rest) == 16 * n
    rows = [[] for _ in range(n)]
    for j in range(16):
        for row, u in zip(sorted(rows, key=sum), rest[j * n:(j + 1) * n]):
            row.append(u)
    balance(rows, s)
    return pairs + rows

def pack(s):
    """Split a regular bipartite multigraph into 16 matchings, one per offset."""
    m = minimum(s)
    rows = weights(s)
    assert len(rows) == m and all(len(r) == 16 and sum(r) == s for r in rows)

    # Each required byte has its own right vertex with 16 incident edges.
    # Surplus cells are grouped in blocks of 16 at additional right vertices.
    buckets = defaultdict(list)
    required = [b for b in range(256) if weight(b) <= s]
    for j, b in enumerate(required):
        buckets[weight(b)].extend([(m + j, b)] * 16)
    edges = []
    spare = 0
    for i, row in enumerate(rows):
        for u in row:
            if buckets[u]:
                right, b = buckets[u].pop()
            else:
                right = m + len(required) + spare // 16
                spare += 1
                b = 16 * min(15, u) + max(0, u - 15)
            assert weight(b) == u
            edges.append((i, right, b))
    assert not any(buckets.values()) and spare == 16 * (m - len(required))
    out = [bytearray(16) for _ in rows]

    def split(ids, offset, degree):
        if degree == 1:
            assert len(ids) == m
            for edge in ids:
                i, _, b = edges[edge]
                out[i][offset] = b
            return
        adj = [[] for _ in range(2 * m)]
        for edge in ids:
            i, j, _ = edges[edge]
            adj[i].append(edge)
            adj[j].append(edge)
        assert all(len(a) == degree for a in adj)
        used = bytearray(len(edges))
        left, right = [], []
        for start in range(m):
            v = start
            while adj[v]:
                edge = adj[v].pop()
                if not used[edge]:
                    used[edge] = 1
                    i, j, _ = edges[edge]
                    # Alternating directions on each closed walk.
                    if v == i:
                        left.append(edge)
                        v = j
                    else:
                        right.append(edge)
                        v = i
            assert v == start
        split(left, offset, degree // 2)
        split(right, offset + degree // 2, degree // 2)

    split(range(len(edges)), 0, 16)
    assert len(set(map(bytes, out))) == m
    return list(map(bytes, out))


def cases():
    """Yield (16 input bytes, 35 expected indexes as bytes) in fingerprint order."""
    for s in range(241):
        rows = pack(s)
        for c in ([480 - s, s] if s < 240 else [240]):
            for raw in rows:
                msg = raw if c == 480 - s else bytes(255 - b for b in raw)
                yield msg, bytes(int(x, 16) for x in msg.hex() + f"{c:03x}")


def main():
    seen = [[set() for _ in range(16)] for _ in range(481)]
    counts = Counter()
    digest = sha256()
    for msg, expected in cases():
        # Read the packed message independently, with integer shifts.
        x = int.from_bytes(msg, "big")
        digits = [(x >> j) & 15 for j in range(124, -1, -4)]
        c = 480 - sum(digits)
        assert bytes(digits + [c >> 8, (c >> 4) & 15, c & 15]) == expected
        high, low = (c << 4).to_bytes(2, "big")
        assert expected[32:] == bytes([high // 16, high % 16, low // 16])
        counts[c] += 1
        for offset, b in enumerate(msg):
            seen[c][offset].add(b)
        digest.update(msg)
    triples = 0
    for c, columns in enumerate(seen):
        assert counts[c] == minimum(min(c, 480 - c))
        # The other 30 message digits can sum to any value from 0 to 450.
        possible = {b for b in range(256) if 0 <= 480 - c - (b >> 4) - (b & 15) <= 450}
        assert all(column == possible for column in columns)
        triples += 16 * len(possible)
    assert sum(counts.values()) == 339046 and triples == 1847296
    assert digest.hexdigest() == "16eef120f5bd8b41d8a93ea0bbba123c53189f6b4074cd3e42055f69042ec49d"
    print("Messages, covered triples:", sum(counts.values()), triples)
    print("Largest count and checksums:", max(counts.values()),
          [c for c in range(481) if counts[c] == max(counts.values())])
    print("SHA-256 of concatenated inputs:", digest.hexdigest())


if __name__ == "__main__":
    main()
