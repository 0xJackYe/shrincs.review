"""Generate and verify WOTS+C addition tests from synthetic 16-byte inputs."""

from collections import Counter
import sys


def shape_bounds():
    """Lower bounds using the root, its larger child and one grandchild."""
    results = []
    for a in range(1, 17):
        b = 32 - a
        for c in range(1, b // 2 + 1):
            d = b - c
            if d > 16:
                continue
            # Count operand pairs directly, grouped by the larger child's sum.
            splits = Counter(u + v for u in range(15*c + 1) for v in range(15*d + 1))
            fail = passing = 0
            for y, count in splits.items():
                root_fail = sum(t + y != 240 for t in range(15*a + 1))
                fail += max(count, root_fail)
                if root_fail < 15*a + 1:
                    passing += count
            # Both children of the d-index group fit in three levels.
            below = min((15*e + 1) * (15*(d-e) + 1)
                        for e in range(1, d) if max(e, d-e) <= 8)
            results.append((fail + max(passing, below), a, c, d))
    return sorted(results)


def common_failures():
    # A and B are single group totals. X = C+D and Y = B+X.
    for a in range(121):
        for y in range(361):
            t = a + y
            if t == 240:
                continue
            if t <= 120 or (t < 240 and a == 0):
                b = 0
            elif t < 240:
                b = t - 120
            else:
                b = min(120, t - 240)
            yield a, b, y - b
    for x in range(1, 120):
        yield 120, 120, x


def quarters():
    # Each record carries its expected outcome and which suites need it.
    for c in range(121):
        for d in range(121):
            yield "both", True, (120-c, 120-d, c, d)

    def complete(a, b, x):
        c = min(x, max(0, x-120, b))
        return a, b, c, x-c

    used = set()
    for a, b, x in common_failures():
        assert (a+b, x) not in used
        used.add((a+b, x))
        yield "both", False, complete(a, b, x)
    assert len(used) == 43679

    # Fill in uncovered root pairs for the five-round tree.
    for z in range(241):
        for x in range(241):
            if z + x != 240 and (z, x) not in used:
                a = min(120, z)
                yield "five", False, complete(a, z-a, x)
    # The only two extra tests needed by the six-round tree.
    yield "six", False, complete(0, 120, 0)
    yield "six", False, complete(120, 0, 240)


def generate():
    # Assign all splits for a group sum in rotation, once per occurrence.
    visits = Counter()
    for suite, passed, groups in quarters():
        values = list(groups)
        for half in (4, 2, 1):
            children = []
            for pos, s in enumerate(values):
                key = passed, half, pos, s
                low, high = max(0, s - 15*half), min(15*half, s)
                assert low <= high
                first = low + visits[key] % (high - low + 1)
                visits[key] += 1
                children.extend((first, s - first))
            values = children
        row = bytes(16*u + v for u, v in zip(values[::2], values[1::2]))
        yield suite, passed, row


def operations(layout):
    # Number inputs 0..31, then assign one output number per addition.
    ops = []
    nodes = list(range(32))
    for _ in range(3):
        start = 32 + len(ops)
        ops.extend(zip(nodes[::2], nodes[1::2]))
        nodes = list(range(start, 32 + len(ops)))
    a, b, c, d = nodes
    if layout == "five":
        ops.extend([(a, b), (c, d), (60, 61)])
    else:
        ops.extend([(c, d), (b, 60), (a, 61)])
    return ops


def coverage(layout, rows):
    # Decode the bytes afresh. For each operand pair record the final
    # outcomes seen, using bit 0 for failure and bit 1 for success.
    ops = operations(layout)
    caps, depth = [15] * 32, [0] * 32
    seen = []
    for i, j in ops:
        caps.append(caps[i] + caps[j])
        depth.append(1 + max(depth[i], depth[j]))
        seen.append(bytearray((caps[i]+1) * (caps[j]+1)))
    assert depth[-1] == (5 if layout == "five" else 6)
    for passed, row in rows:
        values = [v for byte in row for v in divmod(byte, 16)]
        bit = 2 if passed else 1
        for (i, j), marks in zip(ops, seen):
            left, right = values[i], values[j]
            marks[left * (caps[j]+1) + right] |= bit
            values.append(left + right)
        assert (values[-1] == 240) == passed

    # Build reachable sums by repeated addition, independent of the generator.
    reach = [{0}]
    for _ in range(32):
        reach.append({s + x for s in reach[-1] for x in range(16)})
    missing = []
    cases = 0
    for node, ((i, j), marks) in enumerate(zip(ops, seen), 32):
        outside = reach[32 - caps[node] // 15]
        for u in reach[caps[i] // 15]:
            for v in reach[caps[j] // 15]:
                need = 240 - u - v
                ok = need in outside
                fail = len(outside) > int(ok)
                expected = int(fail) + 2 * int(ok)
                actual = marks[u * (caps[j]+1) + v]
                cases += int(ok) + int(fail)
                if expected != actual:
                    missing.append((node, u, v, expected, actual))
    return cases, missing


def select(records, layout):
    return [(passed, row) for tag, passed, row in records
            if layout == "both" or tag in ("both", layout)]


def check(records):
    bounds = shape_bounds()
    assert len(bounds) == 79 and bounds[0] == (58322, 8, 8, 16)
    assert bounds[1][0] == 58547
    print("Top splits tested", len(bounds), "best and next bounds", bounds[:2])
    assert len(records) == len({row for _, _, row in records}) == 72483
    for layout, failing in [("five", 57840), ("six", 43681), ("both", 57842)]:
        rows = select(records, layout)
        assert sum(passed for passed, _ in rows) == 14641
        assert len(rows) == failing + 14641
        print(layout, len(rows), "inputs")
        if layout != "both":
            cases, missing = coverage(layout, rows)
            assert not missing, missing[:5]
            print("  All operand and outcome cases covered", cases)
    # Use the five-round suite on the six-round tree without the two extras.
    _, missing = coverage("six", select(records, "five"))
    assert set(missing) == {(61, 120, 0, 3, 2), (61, 0, 240, 3, 2)}, missing[:5]
    print("Missing failures without the two extras", [(u, v) for _, u, v, _, _ in missing])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O so the checks are enabled.")
    args = sys.argv[1:]
    if not args:
        check(list(generate()))
    elif len(args) == 2 and args[0] == "--emit" and args[1] in ("five", "six", "both"):
        for passed, row in select(generate(), args[1]):
            print(row.hex(), "pass" if passed else "fail")
    else:
        raise SystemExit("Usage: check.py [--emit five|six|both]")
