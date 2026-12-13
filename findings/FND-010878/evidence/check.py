"""Exhaust small ordered trees and leaf permutations using formal terms only."""

from itertools import permutations


def shapes(n, path=""):
    if n == 1:
        yield (path,)
    for k in range(1, n):
        for left in shapes(k, path + "0"):
            for right in shapes(n - k, path + "1"):
                yield left + right


def reference(paths, path=""):
    if path in paths:
        return path, 1
    left, a = reference(paths, path + "0")
    right, b = reference(paths, path + "1")
    return (path, left, right), min(max(a, 1 + b), max(b, 1 + a))


def indexed(order):
    """Combine ready siblings anywhere. Count the new leaf before combining."""
    ready = {}
    peak = 0
    for path in order:
        peak = max(peak, len(ready) + 1)
        value = path
        while path:
            parent = path[:-1]
            other = parent + ("1" if path[-1] == "0" else "0")
            if other not in ready:
                break
            mate = ready.pop(other)
            if path[-1] == "0":
                value = (parent, value, mate)
            else:
                value = (parent, mate, value)
            path = parent
        ready[path] = value
    assert list(ready) == [""]
    return ready[""], peak


def one_stack(order):
    stack = []
    peak = 0
    for leaf in order:
        stack.append((leaf, leaf))
        peak = max(peak, len(stack))
        while len(stack) >= 2:
            a, x = stack[-2]
            b, y = stack[-1]
            if a[:-1] != b[:-1] or a == b:
                break
            parent = a[:-1]
            left, right = (x, y) if a < b else (y, x)
            stack[-2:] = [(parent, (parent, left, right))]
    if len(stack) == 1:
        assert stack[0][0] == ""
        return stack[0][1], peak
    return None


def pieces(paths, seen):
    """Count maximal complete subtrees directly, without simulating merges."""
    if all(p in seen for p in paths):
        return 1
    if len(paths) == 1:
        return 0
    split = 0
    while paths[0][split] == paths[-1][split]:
        split += 1
    k = sum(p[split] == "0" for p in paths)
    return pieces(paths[:k], seen) + pieces(paths[k:], seen)


def check(paths):
    n = len(paths)
    c = sum(p[-1] == "0" and p[:-1] + "1" in paths for p in paths)
    root, least = reference(paths)
    counts = {}
    for mask in range(2**n):
        seen = frozenset(paths[i] for i in range(n) if mask >> i & 1)
        counts[seen] = pieces(paths, seen)
    blocks = [{p for p in paths if p.startswith(t)}
              for t in {p[:i] for p in paths for i in range(1, len(p))}]
    peaks = set()
    stack_orders = total = 0
    for order in permutations(paths):
        total += 1
        value, peak = indexed(order)
        assert value == root
        assert peak == 1 + max(counts[frozenset(order[:k])] for k in range(n))
        peaks.add(peak)
        positions = {p: i for i, p in enumerate(order)}
        contiguous = all(max(map(positions.get, b)) - min(map(positions.get, b))
                         == len(b) - 1 for b in blocks)
        result = one_stack(order)
        assert contiguous == (result is not None)
        if contiguous:
            assert result == (root, peak)
            stack_orders += 1
    assert stack_orders == 2**(n - 1)
    assert peaks == set(range(least, n - c + 2))
    return total, stack_orders


def main():
    checks = [check(paths) for n in range(2, 8) for paths in shapes(n)]
    print("trees, orders, single-stack orders:", len(checks),
          *(sum(col) for col in zip(*checks)))

    for d in range(1, 256):
        order = ["0" * i + "1" for i in range(d)] + ["0" * d]
        root, least = reference(order)
        assert least == 2
        for seq, peak in [(order, d + 1), (order[::-1], 2)]:
            assert indexed(seq) == one_stack(seq) == (root, peak)
    print("UXMSS depths checked:", d)

    paths = [format(i, "08b") for i in range(256)]
    root, least = reference(paths)
    assert least == 9
    assert indexed(paths) == one_stack(paths) == (root, 9)
    alternative = paths[::2] + paths[1::2]
    assert indexed(alternative) == (root, 129)
    assert one_stack(alternative) is None
    print("balanced depth eight: 9 in index order, 129 with even indices first")


if __name__ == "__main__":
    main()
