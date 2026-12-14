"""Check consecutive BXMSS leaf indices. Python 3, standard library only."""
import argparse
import hashlib
import json
from itertools import combinations, product
from pathlib import Path


def examples():
    # Project data only. Bind to the exact two input files used in the count.
    root = Path(__file__).resolve().parents[3] / "crosstest" / "vectors"
    valid = set()
    for name, blob in [
        ("TVS-000018", "e94165808e86af148c0a7ff9f288e76c92a114c7"),
        ("TVS-000037", "02244c6373a5c9ced9c148f6ce40e5d038ce564d"),
    ]:
        raw = (root / name / "vectors.jsonl").read_bytes()
        header = f"blob {len(raw)}\0".encode()
        assert hashlib.sha1(header + raw).hexdigest() == blob
        for line in raw.splitlines():
            row = json.loads(line)
            args = row["input"]
            if args["sf_structure"] != "0140":
                continue
            values = args["state_ctr"]
            if row["op"] == "shrincs_sf_leaf_select":
                values = [values]
            else:
                assert row["op"] == "shrincs_sf_leaf_select_batch"
                for x, expected in zip(values, row["expected"]):
                    if x is not None:
                        assert expected == [x, 191]
            valid.update(int(x) for x in values if x is not None and 0 <= int(x) < 2**64)
    assert valid == {0, 2**63 - 1, 2**64 - 2, 2**64 - 1}
    return valid


def suite(d):
    last = 2**d - 1
    chosen = {0, 1, 2, 3, 4, 22, 23, 24, 25, last // 2}
    for r in range(4, d - 1):
        chosen.update([(3 << r) - 1, 3 << r])
    return chosen | {last - x for x in chosen}


def steps(values):
    return [x for x in values if x + 1 in values]


def pair(x, i, j):
    return ((x >> i) & 1) + 2 * ((x >> j) & 1)


def pattern(x, i, j):
    return 4 * pair(x, i, j) + pair(x + 1, i, j)


def possible(d, i, j):
    # Generate witnesses from the position of the first zero. Only the
    # queried bits above this position can vary the observed pair.
    for r in range(d):
        base = (1 << r) - 1
        for a, b in product((0, 1), repeat=2):
            x = base | ((a << i) if i > r else 0) | ((b << j) if j > r else 0)
            yield pattern(x, i, j)


def coverage(d, chosen):
    starts = steps(chosen)
    actual = total = 0
    for i, j in combinations(range(d), 2):
        want = set(possible(d, i, j))
        if d <= 10:
            assert want == {pattern(x, i, j) for x in range(2**d - 1)}
        seen = {pattern(x, i, j) for x in starts}
        assert seen <= want
        actual += len(seen)
        total += len(want)
    assert total == (5 * d - 7) * (d - 1)
    return actual, total


def edge_choices(r, count):
    # A rise at r consumes two consecutive inner residues. With only two
    # rises all higher bits must be complementary across their starts.
    for group in combinations(range((1 << r) - 1, 63, 2 << r), count):
        if count == 2 and sum(group) != 62:
            continue
        yield {x + offset for x in group for offset in (0, 1)}


def six_bit_bound():
    # One bit per (pair of positions, before and after pattern).
    masks = []
    goal = 0
    for x in range(63):
        mask = 0
        for k, (i, j) in enumerate(combinations(range(6), 2)):
            mask |= 1 << (16 * k + pattern(x, i, j))
        masks.append(mask)
        goal |= mask

    def covers(values):
        seen = 0
        for x in values:
            if x + 1 in values:
                seen |= masks[x]
        return seen == goal

    inside = {x for x in range(64) if x % 16 not in (0, 15)}
    free = set(range(64)) - inside
    assert len(inside & suite(6)) == 16 and covers(suite(6))
    counts = []
    for sizes in [(2, 2, 2), (3, 2, 2), (2, 3, 2), (2, 2, 3)]:
        trials = 0
        for a, b, c in product(*(edge_choices(r, k) for r, k in enumerate(sizes, 1))):
            used = a | b | c
            assert used <= inside and len(used) == 2 * sum(sizes)
            for extra in combinations(inside - used, 15 - len(used)):
                if covers(free.union(used, extra)):
                    raise AssertionError((used, extra))
                trials += 1
        counts.append(trials)
    assert counts == [847616, 188160, 37632, 5376]
    print("Six-bit trials (overlap allowed):", counts, "total", sum(counts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--additions", action="store_true", help="print only new counter, index, height rows")
    args = parser.parse_args()
    old = examples()
    full = suite(64)
    assert old <= full and len(full - old) == 252
    if args.additions:
        for x in sorted(full - old):
            print(x, x, 191)
        return
    six_bit_bound()
    assert coverage(64, old) == (2016, 19719)
    print("Original steps:", steps(old), "coverage:", coverage(64, old))
    for d in range(6, 65):
        selected = suite(d)
        assert len(selected) == 4 * d and min(selected) == 0 and max(selected) == 2**d - 1
        got, want = coverage(d, selected)
        assert got == want
    print("All depths 6..64 passed. Depth 64 inputs, steps, patterns:", len(full), len(steps(full)), got)


if __name__ == "__main__":
    main()
