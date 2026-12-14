"""One-bit checks for the context length byte. Python 3.10+, no input files."""

from collections import defaultdict
from itertools import combinations
import sys


def step_for(root):
    if len(root) != 16:
        raise ValueError("the opposite root must have 16 bytes")
    return next(d for d in (1, 2, 4, 8, 16) if root[:d] * (16 // d) == root)


def possible(root):
    # Place two copies directly and check their overlap, independently of step_for.
    pairs = set()
    for bit in range(8):
        d = 1 << bit
        if d < 16 and root[d:] != root[:-d]:
            continue
        pairs.update((i, i + d) for i in range(256) if not i & d)
    return pairs


def groups(step, cap):
    """Sets of quotients that can share the bytes after the two-byte header."""
    n = 128 // step
    if cap < 128:
        raise ValueError("the change from 0 to 128 requires 128 message bytes")
    if cap >= 256 - step:
        yield range(2 * n)
    elif cap >= 256 - 2 * step:
        last = 2 * n - 1
        yield range(last)
        yield [last] + [last ^ (1 << b) for b in range(last.bit_length())]
    elif step == 16 and cap >= 192:
        yield [i for i in range(16) if i.bit_count() <= 2]
        yield [i for i in range(16) if i.bit_count() >= 2]
    else:
        k = (cap - 128) // step + 1
        if step < 16 and k & (k - 1):
            raise ValueError("use a supported message limit from the report")
        yield range(n + k)
        yield range(n - k, 2 * n)
        for i in range(k, n - k):
            yield (i, i + n)


def vectors(root, cap):
    step = step_for(root)
    for group in groups(step, cap):
        for r in range(step):
            tail = b"\xa5" * r + root[:step] * (max(group) + 16 // step)
            for i in group:
                c = r + i * step
                assert tail[c:c + 16] == root
                yield tail[:c], tail[c + 16:]


def verify(root, cap, size):
    by_tail = defaultdict(list)
    cases = list(vectors(root, cap))
    assert len(set(cases)) == len(cases) == size
    for context, message in cases:
        assert len(context) <= 255 and len(message) <= cap
        encoded = bytes([0, len(context)]) + context + root + message
        by_tail[encoded[2:]].append(encoded[1])
    actual = {(a, b) for lengths in by_tail.values()
              for a, b in combinations(sorted(lengths), 2) if (a ^ b).bit_count() == 1}
    assert actual == possible(root)
    assert len(actual) == 128 * (9 - step_for(root).bit_length())


def maximum_singles():
    # A bit in a subset denotes a quotient occurring in exactly one input.
    # Within each connected part, every neighbor must fit in the same tail.
    adjacent = [sum(1 << (i ^ bit) for bit in (1, 2, 4, 8)) for i in range(16)]
    best = [0] * 16
    for subset in range(1 << 16):
        left = subset
        required = 0
        while left:
            todo = left & -left
            closed = 0
            while todo:
                vertex = todo & -todo
                left ^= vertex
                closed |= vertex | adjacent[vertex.bit_length() - 1]
                todo = closed & left
            span = closed.bit_length() - (closed & -closed).bit_length()
            required = max(required, span)
        best[required] = max(best[required], subset.bit_count())
    return [max(best[:width + 1]) for width in range(8, 16)]


def check():
    best = maximum_singles()
    assert best == [2, 4, 6, 8, 10, 10, 12, 16]
    for width, singles in enumerate(best, 8):
        size = 16 * (32 - singles)
        for cap in range(16 * width, 16 * (width + 1)):
            for root in (bytes(range(16)), bytes(i % 3 for i in range(16))):
                assert step_for(root) == 16
                verify(root, cap, size)
        print(f"cap {16 * width}-{16 * width + 15}: {singles} singles, {size} inputs")

    for step in (1, 2, 4, 8, 16):
        root = bytes(range(step)) * (16 // step)
        assert step_for(root) == step
        bits = 9 - step.bit_length()
        for cap in range(256 - 2 * step, 256 - step):
            verify(root, cap, 256 + step * bits)
        t = step
        while t <= 128:
            for cap in range(128 + t - step, 128 + t):
                verify(root, cap, 512 - 2 * t)
            t *= 2
        print(f"step {step}: {len(possible(root))} comparisons, cap 128 needs {512 - 2*step}")

    for word in range(1 << 16):
        root = bytes((word >> i) & 1 for i in range(16))
        step = step_for(root)
        for d in (1, 2, 4, 8):
            assert (root[d:] == root[:-d]) == (d >= step)


def main():
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    if len(sys.argv) == 1:
        check()
    elif len(sys.argv) == 3:
        try:
            root = bytes.fromhex(sys.argv[1])
            cases = list(vectors(root, int(sys.argv[2])))
        except ValueError as exc:
            raise SystemExit(str(exc)) from exc
        print("context_hex,message_hex,expected_hex")
        for context, message in cases:
            encoded = bytes([0, len(context)]) + context + root + message
            print(context.hex(), message.hex(), encoded.hex(), sep=",")
    else:
        raise SystemExit("usage: check.py [root_hex max_message_bytes]")


if __name__ == "__main__":
    main()
