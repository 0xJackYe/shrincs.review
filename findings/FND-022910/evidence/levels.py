"""Offline calculator for full rows of cached digests. Python 3.10+."""
import argparse
from dataclasses import asdict, dataclass
import json


def integer(name, value, upper=None):
    if type(value) is not int or value < 0 or (upper is not None and value > upper):
        raise ValueError(f"Invalid {name}: {value!r}")


def validate(depth, count, rows=()):
    integer("depth", depth, 64)
    integer("target count", count, 1 << depth)
    if count == 0:
        raise ValueError("At least one packet, including the cursor, must be selected")
    last = 0
    for i in rows:
        integer("row", i, depth)
        if i <= last:
            raise ValueError("Row numbers must be increasing from depth 1")
        last = i


@dataclass(frozen=True)
class Result:
    rows: tuple[int, ...]
    cache_bytes: int
    packets: int
    digests: int
    read_bytes: int
    hash_calls: int

    def fits(self, read_limit, hash_limit):
        return ((read_limit is None or self.read_bytes <= read_limit)
                and (hash_limit is None or self.hash_calls <= hash_limit))


def price(depth, rows, at_depth):
    """Jump between consecutive retained levels. The Lean code takes unit steps."""
    previous, active, hashes = 0, 1, 0
    for current in rows:
        hit = at_depth(current)
        hashes += (active << (current - previous)) - hit
        previous, active = current, hit
    words = active << (depth - previous)
    return Result(rows, sum(32 << i for i in rows), words, hashes,
                  4 + 33 * words + 32 * hashes, 2 * words + hashes - 1)


def worst(depth, rows, count=2):
    rows = tuple(rows)
    validate(depth, count, rows)
    return price(depth, rows, lambda i: min(1 << i, count))


def exact(depth, rows, selected):
    rows, selected = tuple(rows), tuple(selected)
    validate(depth, len(set(selected)), rows)
    for p in selected:
        integer("packet index", p, (1 << depth)-1)
    return price(depth, rows, lambda i: len({p >> (depth-i) for p in selected}))


def candidates(depth, cache):
    """Bit i-1 is worth exactly 64 * 2**(i-1) bytes of cache."""
    validate(depth, 1)
    integer("cache", cache)
    m = min((1 << depth)-1, cache // 64)

    def rows(x):
        return tuple(i+1 for i in range(depth) if (x >> i) & 1)

    yield rows(m)
    for bit in range(depth):
        if (m >> bit) & 1:
            yield rows((m >> (bit+1) << (bit+1)) | ((1 << bit)-1))


def frontier(depth, cache, count=2):
    """Read and hash pairs at a fixed cache cap, ignoring unused slack."""
    validate(depth, count)
    pool = (worst(depth, rows, count) for rows in candidates(depth, cache))
    seen = None
    for result in sorted(pool, key=lambda r: (r.read_bytes, r.hash_calls, r.cache_bytes)):
        if seen is None or result.hash_calls < seen:
            seen = result.hash_calls
            yield result


def minimum(depth, count, read_limit=None, hash_limit=None, dense=False):
    """Return an attaining plan at minimum cache cost, or None if infeasible."""
    validate(depth, count)
    if read_limit is not None:
        integer("read limit", read_limit)
    if hash_limit is not None:
        integer("hash limit", hash_limit)

    def choose(n):
        if dense:
            plans = [worst(depth, range(1, n+1), count)]
        else:
            plans = frontier(depth, 64*n, count)
        return next((x for x in plans if x.fits(read_limit, hash_limit)), None)

    lo, hi = 0, depth if dense else (1 << depth)-1
    if choose(hi) is None:
        return None
    while lo < hi:
        mid = (lo + hi)//2
        if choose(mid) is None:
            lo = mid + 1
        else:
            hi = mid
    return choose(lo)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--depth", type=int, default=27)
    p.add_argument("--count", type=int, default=2, help="distinct positions including cursor")
    p.add_argument("--bytes", type=int, default=65536, help="maximum logical host bytes")
    p.add_argument("--hashes", type=int, help="maximum hash calls for one complete fold")
    p.add_argument("--cache", type=int, help="also print the frontier for this cache cap")
    args = p.parse_args()
    result = {}
    try:
        for dense, key in [(False, "minimum"), (True, "consecutive_from_root")]:
            r = minimum(args.depth, args.count, args.bytes, args.hashes, dense)
            result[key] = asdict(r) if r else None
        if args.cache is not None:
            result["frontier"] = [asdict(x) for x in frontier(args.depth, args.cache, args.count)]
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
