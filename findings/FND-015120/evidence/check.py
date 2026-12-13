"""Synthetic tests of the WOTS index sums. Run with python3 -I check.py."""
from argparse import ArgumentParser
from hashlib import sha256


def suite(bits):
    """Yield (16 input bytes, expected sum check, changed last unit)."""
    assert bits in (4, 8)
    n = 128 // bits
    alphabet = 1 << bits
    limit = 15 * (bits // 4)
    weight = [x // 16 + x % 16 for x in range(alphabet)]
    representative = [weight.index(w) for w in range(limit + 1)]

    def prefix(length, total, preferred):
        # Fill from right to left. Use the actual preferred unit whenever
        # possible, even if other bytes have the same weight.
        result = [0] * length
        for j in reversed(range(length)):
            low, high = max(0, total - j * limit), min(total, limit)
            w = weight[preferred]
            if low <= w <= high:
                value = preferred
            else:
                value = representative[min(high, max(low, w))]
            result[j] = value
            total -= weight[value]
        assert total == 0
        return result

    def pack(units):
        assert len(units) == n
        value = 0
        for x in units:
            value = (value << bits) | x
        return value.to_bytes(16, "big")

    for s in range((n // 2 - 1) * limit + 1):
        for x in range(alphabet):
            left = prefix(n // 2 - 1, s, x) + [x]
            right = [alphabet - 1 - u for u in reversed(left)]
            yield pack(left + right), True, False

    for s in range((n - 1) * limit + 1):
        for x in range(alphabet):
            change = s + weight[x] == 240
            last = x ^ 1 if change else x
            yield pack(prefix(n - 1, s, x) + [last]), False, change


def vectors(bits):
    """Hex input, expected WOTS+C indexes or '-', WOTS-TW checksum in hex."""
    for raw, passes, _ in suite(bits):
        checksum = sum(30 - (b >> 4) - (b & 15) for b in raw)
        yield raw.hex(), raw.hex() if passes else "-", format(checksum, "03x")


def check(bits):
    # Rebuild the cases directly from hexadecimal digits and reachable
    # suffix sums. Each slot stores bit 0 for fail and bit 1 for pass.
    width = bits // 4
    n = 32 // width
    size = 16 ** width
    digits = {c: i for i, c in enumerate("0123456789abcdef")}
    contributions = [sum(digits[c] for c in format(x, "x")) for x in range(size)]
    sums = [{0}]
    values = set(contributions)
    for _ in range(n):
        sums.append({s + x for x in values for s in sums[-1]})
    assert sums[n] == set(range(481))
    observed = [bytearray((max(sums[i]) + 1) * size) for i in range(n)]
    reduced = [bytearray(len(row)) for row in observed]
    distinct = set()
    digest = sha256()
    checksums = set()
    counts = [0, 0]
    changes = 0
    for raw, passes, changed in suite(bits):
        assert len(raw) == 16 and raw not in distinct
        distinct.add(raw)
        digest.update(raw)
        word = raw.hex()
        total = sum(digits[c] for c in word)
        assert passes == (total == 240)
        checksums.add(480 - total)
        counts[passes] += 1
        changes += changed
        s = 0
        for i in range(n):
            x = int(word[i * width:(i + 1) * width], 16)
            slot = s * size + x
            observed[i][slot] |= 1 << passes
            if not changed:
                reduced[i][slot] |= 1 << passes
            s += contributions[x]
        assert s == total
    assert checksums == sums[n]
    cases = [0, 0]
    for i, table in enumerate(observed):
        suffix = sums[n - i - 1]
        for s in sums[i]:
            for x, w in enumerate(contributions):
                possible = 240 - s - w in suffix
                can_fail = len(suffix) > int(possible)
                want = (2 if possible else 0) | int(can_fail)
                slot = s * size + x
                assert table[slot] == want, (i, s, x, want, table[slot])
                cases[0] += can_fail
                cases[1] += possible
                assert reduced[i][slot]  # the position, preceding sum and value remain
                if i == n - 1:
                    assert reduced[i][slot] == want
    # Dropping the changed rows keeps every last case, but leaves exactly
    # one missing failing case per alphabet value at the preceding step.
    if bits == 4:
        example = 210 * size + 15
        assert observed[30][example] == 3 and reduced[30][example] == 2
    assert changes == size
    assert sum(not (b & 1) for b in reduced[-2]) == size
    assert counts == {4: [7456, 3616], 8: [115456, 54016]}[bits]
    print(bits, "bits | inputs (fail, pass)", counts, "| cases (fail, pass)", cases)
    print("SHA-256 of concatenated inputs", digest.hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for the coverage checks")
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--emit", type=int, choices=(4, 8),
                        help="print the digit (4) or byte (8) suite instead")
    args = parser.parse_args()
    if args.emit:
        print("input_hex wots_c_indexes wots_tw_checksum")
        for record in vectors(args.emit):
            print(*record)
    else:
        check(4)
        check(8)
