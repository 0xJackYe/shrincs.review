"""Whole FXMSS node values for a sliding launch window. Python 3.10+."""
import sys


def capacity(shape, depth, workers, window):
    """Count the incoming result too. Do not construct the tree."""
    if shape not in ("B", "U") or not 1 <= depth <= (64 if shape == "B" else 255):
        raise ValueError("use B with depth 1..64 or U with depth 1..255")
    if min(workers, window) < 1:
        raise ValueError("workers and window must be positive")
    if shape == "U":
        return 2 if workers == 1 else min(depth + 1, window + 1)
    n = 1 << depth
    w = min(window, n - 1)
    if workers == 1 or w == 1:
        return depth + 1
    q = min(workers - 1, w // 2)
    t = (w // q).bit_length() - 1
    c = w >> t
    r = ((n >> t) - c).bit_length() - 1
    return 1 + t + (t - 1) * q + c + r


def widest(shape, depth, workers, slots):
    """Largest useful width in 1..n, or zero when even serial order fails."""
    if capacity(shape, depth, workers, 1) > slots:
        return 0
    low, high = 1, (1 << depth) if shape == "B" else depth + 1
    while low < high:
        middle = (low + high + 1) // 2
        if capacity(shape, depth, workers, middle) <= slots:
            low = middle
        else:
            high = middle - 1
    return low


def tree(n, shape):
    """Map each child to its sibling and parent, using half-open intervals."""
    links = {}

    def visit(a, b):
        if b - a > 1:
            mid = (a + b) // 2 if shape == "B" else b - 1
            left, right = visit(a, mid), visit(mid, b)
            links[left] = right, (a, b)
            links[right] = left, (a, b)
        return a, b

    visit(0, n)
    return links


def exhaustive(n):
    # A bit of 'pending' is one until that leaf returns. Count stored
    # values by counting the child intervals complete before their parent.
    def mask(span):
        a, b = span
        return (1 << b) - (1 << a)

    def needs(shape):
        edges = [(mask(child), mask(parent))
                 for child, (_, parent) in tree(n, shape).items()]
        return [1 + sum(not (s & i) and bool(s & j) for i, j in edges)
                for s in range(1 << n)]

    bal, unbal = needs("B"), needs("U")
    for p in range(1, n + 1):
        for w in range(1, n + 1):
            # All possible next returns, merging histories at equal states.
            todo, seen = [(1 << n) - 1], {0}
            bmax = umax = 0
            while todo:
                pending = todo.pop()
                if pending in seen:
                    continue
                seen.add(pending)
                bmax = max(bmax, bal[pending])
                umax = max(umax, unbal[pending])
                first = pending & -pending
                candidates = pending & ((first << w) - 1)
                for _ in range(p):
                    if not candidates:
                        break
                    leaf = candidates & -candidates
                    candidates -= leaf
                    todo.append(pending - leaf)
            assert bmax == capacity("B", n.bit_length() - 1, p, w)
            assert umax == capacity("U", n - 1, p, w)


def order(n, shape, p, w):
    """Construct an order attaining the bound, for small explicit trees."""
    if p == 1 or w == 1 or n == 2:
        return list(range(n))
    if shape == "U":
        stop = min(w + 1, n)
        return [0, *range(2, stop), 1, *range(stop, n)]
    w = min(w, n - 1)
    q = min(p - 1, w // 2)
    length = 1 << ((w // q).bit_length() - 1)
    c = w // length
    start = (1 << ((n // length - c).bit_length() - 1)) - 1
    stop = (start + c + 1) * length - 1
    blocks = range(start, start + c)
    # Choose odd-numbered blocks first, then fill up to q.
    chosen = sorted(blocks, key=lambda x: x % 2, reverse=True)[:q]
    late = {(x + 1) * length - 1 for x in chosen}
    return [i for i in range(stop) if i not in late] + sorted(late) + list(range(stop, n))


def replay(n, links, p, w, arrivals):
    """Launch jobs explicitly. Combine completed siblings by position."""
    busy, stored = set(), set()
    launch = first = peak = 0
    for leaf in arrivals:
        while launch < min(first + w, n) and len(busy) < p:
            busy.add(launch)
            launch += 1
        assert leaf in busy
        busy.remove(leaf)
        while first < launch and first not in busy:
            first += 1
        peak = max(peak, 1 + len(stored))
        node = leaf, leaf + 1
        while node in links:
            sibling, parent = links[node]
            if sibling not in stored:
                break
            stored.remove(sibling)
            node = parent
        stored.add(node)
    assert first == n and stored == {(0, n)}
    return peak


def check():
    for n in (2, 4, 8, 16):
        exhaustive(n)
    print("All reachable states checked for 2, 4, 8 and 16 leaves")
    for shape, depth in (("B", 8), ("U", 255)):
        links = tree(256, shape)
        for p in (1, 2, 3, 4, 5, 8, 16, 31, 64, 127, 128, 255, 256):
            for w in range(1, 257):
                arrivals = order(256, shape, p, w)
                peak = replay(256, links, p, w, arrivals)
                assert peak == capacity(shape, depth, p, w), (shape, p, w, peak)
    print("6,656 orders replayed on the 256-leaf trees")
    # At full width, compare with the unrestricted result of FND-015224
    # at every depth, including large worker counts near powers of two.
    for h in range(1, 65):
        n = 1 << h
        for i in range(h + 1):
            for p in (1 << i, (1 << i) + 1):
                q = min(p, n // 2)
                full = 2 - q + sum(min(1 << d, q) for d in range(h))
                assert capacity("B", h, p, n) == full
    for h in range(1, 256):
        assert capacity("U", h, 1, h + 1) == 2
        assert capacity("U", h, 2, h + 1) == h + 1
    for shape, depth, width in (("B", 8, 9), ("U", 255, 11)):
        fits = [w for w in range(1, 257) if capacity(shape, depth, 4, w) <= 12]
        assert fits == list(range(1, width + 1))
        assert widest(shape, depth, 4, 12) == width
        for p in (1, 2, 4, 8, 256):
            peaks = [capacity(shape, depth, p, w) for w in range(1, 257)]
            assert peaks == sorted(peaks)
            for slots in range(257):
                assert widest(shape, depth, p, slots) == sum(x <= slots for x in peaks)
    print("Four workers: window, BXMSS-8, UXMSS-255")
    for w in (1, 3, 4, 8, 9, 10, 16, 32, 128, 192, 256):
        print(w, capacity("B", 8, 4, w), capacity("U", 255, 4, w))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 5:
        print(capacity(sys.argv[1], *map(int, sys.argv[2:])))
    elif len(sys.argv) == 6 and sys.argv[1] == "--slots":
        print(widest(sys.argv[2], *map(int, sys.argv[3:])))
    else:
        raise SystemExit("Run without arguments to check, with B|U depth workers window "
                         "to count slots, or with --slots B|U depth workers slots to size a window")
