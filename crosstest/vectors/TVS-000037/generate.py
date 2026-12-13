"""R1 selector test data from tree geometry. No signing or hash operations."""
import json

MAX = (1 << 64) - 1


def unbalanced_leaves(depth):
    # Descend the left edge. Each step leaves a right sibling, then one tip.
    for level in range(1, depth + 1):
        yield ["1", 255 - level]
    yield ["0", 255 - depth]


def balanced_leaf(depth, ordinal):
    # Index within a full level, constructed as a sequence of left/right turns.
    directions = f"{ordinal:0{depth}b}"
    index = 0
    for bit in directions:
        index = 2 * index + int(bit)
    return [str(index), 255 - len(directions)]


def batch(shape, depth, counters, results, lines, ref, wallet):
    code = bytes((shape, depth)).hex()
    return {
        "format": "shrincs-vector/1",
        "id": "037-" + code,
        "op": "shrincs_sf_leaf_select_batch",
        "input": {"sf_structure": code, "state_ctr": [None if x is None else str(x) for x in counters]},
        "expected": results,
        "reason": "SHRINCS.md:" + lines,
        "observed_by_inspection": {"reference": ref, "wallet": wallet, "node": "no-selector"},
    }


def valid(shape, depth):
    leaves = list(unbalanced_leaves(depth)) if shape == 0 else None
    size = len(leaves) if leaves is not None else 2**depth
    probes = {0, (size - 1) // 2, size - 2, size - 1, size, MAX}
    counters = [None] + sorted(p for p in probes if p <= MAX)
    results = []
    for c in counters:
        if c is None or c >= size:
            results.append(None)
        elif leaves is not None:
            results.append(leaves[c])
        else:
            results.append(balanced_leaf(depth, c))
    return batch(shape, depth, counters, results, "3093-3134",
                 "matches", "matches/null-bypasses-selector")


def vectors():
    for shape, maximum in [(0, 255), (1, 64)]:
        for depth in range(1, maximum + 1):
            yield valid(shape, depth)

    # Only one violated requirement per pair. Null checks assertion precedence.
    for shape, depth, name, line, wallet in (
        (165, 7, "reserved-shape", 1767, "constructor-error"),
        (1, 65, "balanced-depth", 1768, "constructor-error"),
        (0, 0, "zero-depth", 1769, "null-bypass/none"),
        (1, 0, "zero-depth", 1769, "null-bypass/none"),
    ):
        yield batch(shape, depth, [None, MAX], [name, name], "512-518,3116-3121",
                    "assertion-" + str(line), wallet)


if __name__ == "__main__":
    for item in vectors():
        print(json.dumps(item, separators=(",", ":"), sort_keys=True))
