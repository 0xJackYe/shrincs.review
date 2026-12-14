"""BXMSS batch counts and independent checks. Python 3.10+, standard library."""
from argparse import ArgumentParser
from functools import cache


def peak(done, size):
    """Minimum worst peak for this many previous leaves and new jobs."""
    pairs = (size + 1 - done % 2) // 2
    return done.bit_count() + min(size, pairs + 1)


def batches(depth, workers, slots):
    """Minimum number of batches, or None if the root cannot fit."""
    if not 1 <= depth <= 64 or workers < 1:
        raise ValueError("use depth 1..64 and at least one worker")
    if slots <= depth:
        return None

    @cache
    def cross(level, ones, offset):
        # Count starts in a block of length 2**level. Carry any overshoot.
        if offset >= 1 << level:
            return 0, offset - (1 << level)
        if level == 1:
            count = 0
            while offset < 2:
                offset += min(workers, 2 * (slots - 1 - ones) - offset)
                count += 1
            return count, offset - 2
        left, middle = cross(level - 1, ones, offset)
        right, end = cross(level - 1, ones + 1, middle)
        return left + right, end

    count, _ = cross(depth, 0, 0)
    cross.cache_clear()
    return count


def forest(mask, width):
    """Count maximal complete subtrees by walking the actual tree."""
    if not mask:
        return 0
    if mask == (1 << width) - 1:
        return 1
    half = width // 2
    return forest(mask % (1 << half), half) + forest(mask >> half, half)


def check_subsets(depth):
    n = 1 << depth
    full = (1 << n) - 1
    kept = [forest(mask, n) for mask in range(full + 1)]
    edges = [[] for _ in kept]
    best = {}
    for old in range(full):
        free = full ^ old
        new = free
        while new:
            # Every proper subset can have arrived just before one more leaf.
            sub = new
            high = 0
            while sub:
                sub = (sub - 1) & new
                high = max(high, kept[old | sub] + 1)
            done, size = old.bit_count(), new.bit_count()
            edges[old].append((old | new, size, high))
            key = done, size
            best[key] = min(high, best.get(key, high))
            if old == (1 << done) - 1 and (old | new) == (1 << (done + size)) - 1:
                assert high == peak(done, size)
            new = (new - 1) & free
    assert len(best) == n * (n + 1) // 2
    assert all(value == peak(*key) for key, value in best.items())

    # Shortest paths over actual leaf sets with no assumed launch order.
    for workers in range(1, n + 1):
        for slots in range(1, n + 1):
            dist = [n + 1] * (full + 1)
            dist[0] = 0
            for old, options in enumerate(edges):
                if dist[old] <= n:
                    for end, size, high in options:
                        if size <= workers and high <= slots:
                            dist[end] = min(dist[end], dist[old] + 1)
            expected = dist[full] if dist[full] <= n else None
            assert batches(depth, workers, slots) == expected
    return sum(map(len, edges))


def check_counts():
    # Optimize over every size at each leaf count without greedy choices.
    cases = 0
    for depth in range(1, 11):
        n = 1 << depth
        for slots in range(depth + 1, depth + 11):
            for workers in (1, 2, 3, 4, 5, 7, 8, 11, 12, 15, 16, 23, 32, 64):
                cost = [0] * (n + 1)
                for done in reversed(range(n)):
                    cost[done] = 1 + min(
                        cost[done + size]
                        for size in range(1, min(n - done, workers) + 1)
                        if peak(done, size) <= slots
                    )
                assert batches(depth, workers, slots) == cost[0]
                cases += 1
    return cases


def count_sixteens(depth, slots):
    """Alternative check for 16 workers. Skip consecutive full batches."""
    n = 1 << depth
    done = total = 0
    while done < n:
        q, r = divmod(done, 16)
        stop = q
        # A full batch fits iff popcount(q) + popcount(r) + 9 <= slots.
        # Set the lowest zero bit to find the next larger popcount.
        while stop < n // 16 and stop.bit_count() + r.bit_count() + 9 <= slots:
            stop |= stop + 1
        full = min(stop - q, (n - done) // 16)
        done += 16 * full
        total += full
        if done < n:
            size = min(n - done, 15)
            while peak(done, size) > slots:
                size -= 1
            assert size >= 1
            done += size
            total += 1
    return total


def check_examples():
    for depth in range(1, 65):
        for d in range(1, min(depth, 6) + 1):
            workers = 1 << d
            slots = depth - d + 1 + workers // 2
            ideal = 1 << (depth - d)
            assert batches(depth, workers, slots) == ideal
            if d >= 3:
                assert batches(depth, workers, slots - 1) == ideal + 1
    print("depth  bytes for results  minimum batches with 16 workers")
    for depth, expected in (
        (8, (30, 24, 20, 17, 16)),
        (20, (66130, 65658, 65552, 65537, 65536)),
        (64, tuple((1 << 60) + x for x in (34342, 1772, 60, 1, 0))),
    ):
        for extra, value in enumerate(expected, 1):
            slots = depth + extra
            count = batches(depth, 16, slots)
            assert count == value == count_sixteens(depth, slots)
            print(f"{depth:5} {16 * slots:18} {count:32,}")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, nargs=3,
                        metavar=("DEPTH", "WORKERS", "SLOTS"),
                        help="count batches given the number of 16-byte slots")
    args = parser.parse_args()
    if args.count:
        result = batches(*args.count)
        print("infeasible" if result is None else result)
    else:
        if not __debug__:
            parser.error("run checks with assertions enabled")
        print("leaf set transitions:", sum(check_subsets(h) for h in (1, 2, 3)))
        print("size optimizations:", check_counts())
        check_examples()
