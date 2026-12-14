"""Synthetic words and ordinary file reads. No keys or wallet needed."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from tempfile import TemporaryFile
import json
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from levels import exact, worst


def terminals(depth, rows, targets):
    """Visit binary child subtrees, depth first. Emit one record per terminal."""
    kept = frozenset(rows)
    active = {(i, x >> (depth-i)) for x in set(targets) for i in range(depth+1)}

    def visit(i, j):
        if i in kept and (i, j) not in active:
            yield "H", i, j
        elif i == depth:
            yield "W", i, j
        else:
            yield from visit(i+1, 2*j)
            yield from visit(i+1, 2*j+1)
    yield from visit(0, 0)


# Synthetic, nonzero labels with a period of 256. The two versions of
# one word represent just the inputs to two separate root computations.
def word(i, value):
    return bytes([value]) + sha256(bytes([i % 256])).digest()


def leaf(data):
    return sha256(b"L"+data).digest()


def join(l, r):
    return sha256(b"I"+l+r).digest()


@lru_cache(None)
def periodic(h, start):
    if h == 0:
        return leaf(word(start, 1))
    return join(periodic(h-1, start), periodic(h-1, (start+(1 << (h-1))) % 256))


def root_of(depth, values, i=0, j=0):
    """Reference independent of any cache or terminal selection."""
    height = depth-i
    if not any(x >> height == j for x in values):
        return periodic(height, (j << height) % 256)
    if height == 0:
        return leaf(word(j, values[j]))
    return join(root_of(depth, values, i+1, j*2), root_of(depth, values, i+1, j*2+1))


def grouped(events):
    """Combine only consecutive indices in a single row of one record type."""
    for _, group in groupby(sorted(events), lambda event: event[:2]):
        batch = []
        for event in group:
            if batch and batch[-1][2]+1 != event[2]:
                yield batch
                batch = []
            batch.append(event)
        yield batch


def read_fixture(depth, events, cursor, values):
    """Store touched records only. Offsets and process memory are uncharged."""
    runs = []
    data, lengths = {}, []
    with TemporaryFile("w+b") as f:
        f.write(cursor.to_bytes(4, "big"))
        for run in grouped(events):
            pos = f.tell()
            for kind, i, j in run:
                if kind == "H":
                    assert not any(x >> (depth-i) == j for x in values)
                    raw = root_of(depth, values, i, j)
                else:
                    raw = word(j, values.get(j, 1))
                f.write(raw)
            runs.append((pos, f.tell()-pos, run))
        f.flush()

        def fetch(n, offset):
            buf = os.pread(f.fileno(), n, offset)
            assert n == len(buf)
            lengths.append(len(buf))
            return buf
        found = int.from_bytes(fetch(4, 0), "big")
        assert found == cursor
        for pos, size, run in runs:
            buf = fetch(size, pos)
            stride = 33 if run[0][0] == "W" else 32
            assert size == stride*len(run)
            for k, event in enumerate(run):
                data[event] = buf[stride*k:stride*(k+1)]
        assert len(events) == len(data)
    return data, lengths


def fold(events, data, cursor, depth):
    """Reduce the terminal sequence bottom up. Count every label operation."""
    stack, siblings = [], []
    calls = 0
    for event in events:
        kind, i, j = event
        val = data[event]
        if kind == "W":
            val = leaf(val)
            calls += 1
        while stack and j % 2 and stack[-1][:2] == (i, j-1):
            _, _, prev = stack.pop()
            child = cursor >> (depth-i)
            if child == j-1:
                siblings.append((False, val))
            elif child == j:
                siblings.append((True, prev))
            val = join(prev, val)
            calls += 1
            i, j = i-1, j//2
        stack.append((i, j, val))
    assert len(stack) == 1 and stack[0][:2] == (0, 0)
    assert len(siblings) == depth
    return stack[0][-1], calls, siblings


def measure(depth, rows, selected):
    events = list(terminals(depth, rows, selected))
    cursor = selected[0]
    values = dict.fromkeys(selected, 2)
    data, lengths = read_fixture(depth, events, cursor, values)
    prediction = exact(depth, rows, selected)
    count = Counter(k for k, _, _ in events)
    assert count["H"] == prediction.digests and count["W"] == prediction.packets
    assert prediction.read_bytes == sum(lengths)
    roots = []
    trail = None
    for n in (2, 3):
        values[cursor] = n
        # The second value is synthetic. Both folds use the same fetched records.
        data["W", depth, cursor] = word(cursor, n)
        actual, work, siblings = fold(events, data, cursor, depth)
        if trail is None:
            trail = siblings
        else:
            assert trail == siblings
            node = leaf(word(cursor, n))
            for is_right, partner in trail:
                node = join(partner, node) if is_right else join(node, partner)
            assert node == actual
        assert actual == root_of(depth, values)
        assert work == prediction.hash_calls
        roots.append(actual.hex())
    return {"depth": depth, "rows": rows, "selected": selected, "cache_bytes": prediction.cache_bytes,
            "read_bytes": sum(lengths), "read_lengths": lengths, "hash_calls_per_fold": work,
            "two_values_reusing_siblings": work + 1 + len(trail),
            "packets": count["W"], "digests": count["H"], "roots": roots}


def fixtures():
    d = 27
    last = (1 << d)-1
    layouts = [(3, 10, 18), (2, 10, 18), (9, 18), (3, 9, 18),
               tuple(range(1, 18)), tuple(range(1, 19)), tuple(range(1, 28))]
    for rows in layouts:
        for selected in [(0,), (last, last), (1, 0), (511, 512), (0, 1 << 17),
                         (0, 1 << 23), (12345, 876543), ((1 << 24)+(51 << 17)+(66 << 9),
                          (6 << 24)+(73 << 17)+(127 << 9)), (last, 0), (0, last)]:
            info = measure(d, rows, selected)
            if len(set(selected)) == 1 or abs(selected[0]-selected[-1]) == last:
                result = worst(d, rows, len(set(selected)))
                assert info["read_bytes"] == result.read_bytes
                assert info["hash_calls_per_fold"] == result.hash_calls
            yield info
    for n in (3, 5, 8, 17):
        selected = tuple(int(f"{v:027b}"[::-1], 2) for v in range(n))
        info = measure(d, layouts[0], selected)
        expected = worst(d, layouts[0], n)
        assert (info["read_bytes"], info["hash_calls_per_fold"]) == (
            expected.read_bytes, expected.hash_calls)
        yield info


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Please enable Python assertions.")
    print(json.dumps(list(fixtures()), separators=(",", ":")))
