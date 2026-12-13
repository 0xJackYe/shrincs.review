"""Graded FXMSS tree sizes. Pure integer arithmetic, with no external inputs."""

from collections import Counter, deque
from math import comb


def size(d):
    # At zero this is just a convenient starting value for the sum.
    return 531 + 16 * d + (min(d, 64) + 7) // 8


def capacity(d, slots, width):
    k = min(d, width - 1)
    return sum(comb(k, j) for j in range(min(k, slots - 2) + 1))


def bound(n, slots, width):
    leaves, total = 1, size(0)
    for d in range(255):
        available = capacity(d, slots, width)
        splits = min(available, n - leaves)
        total += splits * (2 * size(d + 1) - size(d))
        if leaves + splits == n:
            return leaves, leaves + available, d + 1, size(d + 1), total
        leaves += splits
    return (leaves,)


def build(n, slots, width):
    # Independently visit actual positions. A left subtree has the full
    # allowance. Its completed result occupies one slot during the right.
    queue = deque([(0, 0, slots)])
    internal = set()
    while queue and len(internal) < n - 1:
        d, x, free = queue.popleft()
        if d == 255 or free == 1 or 2 * x + 1 >= 1 << width:
            continue
        internal.add((d, x))
        queue.append((d + 1, 2 * x, free))
        queue.append((d + 1, 2 * x + 1, free - 1))

    depths = Counter()

    def walk(d, x):
        assert d <= 255 and x < 1 << min(d, width)
        if (d, x) not in internal:
            depths[d] += 1
            return 1
        left = walk(d + 1, 2 * x)
        right = walk(d + 1, 2 * x + 1)
        return max(left, right + 1)

    assert walk(0, 0) <= slots
    assert sum(depths.values()) == 1 + len(internal)
    peak = max(depths)
    total = sum(size(d) * count for d, count in depths.items())
    return sum(depths.values()), peak, size(peak), total


def main():
    for n, choices in [(256, range(2, 10)), (65536, range(2, 6))]:
        for width in (32, 64):
            for slots in choices:
                result = bound(n, slots, width)
                actual = build(n, slots, width)
                if len(result) == 1:
                    assert actual[0] == result[0] < n
                else:
                    assert result[0] < n <= result[1]
                    assert actual == (n, *result[2:])
                print(n, width, slots, *result)


if __name__ == "__main__":
    main()
