"""Recompute the opening limit and check the C99 reference on synthetic packets."""

import ctypes as ct
import json
import os
from pathlib import Path
import random
import shlex
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
KEYS, SIZE, BASE = 32, 33, 257
LIMIT = BASE ** KEYS
OK, EXHAUSTED, INVALID = range(3)
STATUS = ("ok", "exhausted", "invalid")


def capacity_at_depth(width, labels):
    # The packet length is free, including a possible empty string.
    strings = (256 ** (width + 1) - 1) // 255
    lo, hi = 0, width + 1
    while lo + 1 < hi:
        keys = (lo + hi) // 2
        states = BASE ** keys + keys * labels * 256 * BASE ** (keys - 1)
        if states <= strings:
            lo = keys
        else:
            hi = keys
    return lo


def best(budget, labels):
    # A leaf at depth d uses a fraction 2^-d of the available paths.
    # The sum of those fractions is at most 1 for any binary tree.
    totals = [capacity_at_depth(budget - 32 * d, labels) * 2 ** d
              for d in range(budget // 32 + 1)]
    optimum = max(totals)
    return optimum, [d for d, count in enumerate(totals) if count == optimum]


def check_budget():
    assert best(896, 0) == (4_227_858_432, [26])
    assert best(897, 0) == (2 ** 32, [26, 27])
    assert best(897, 7) == (2 ** 32, [27])
    assert best(897, 8) == (4_227_858_432, [26])
    assert best(898, 8) == (2 ** 32, [26, 27])
    assert (LIMIT - 1).bit_length() == 257
    assert (BASE ** 64 - 1).bit_length() == 513
    print("Minimum bytes for 2^32 keys with 0, 7, 8 labels: 897, 897, 898")


def encode(digits):
    assert len(digits) == KEYS and all(0 <= d < BASE for d in digits)
    return sum(v * BASE ** i for i, v in enumerate(digits))


def wire(x):
    return x.to_bytes(SIZE, "big")


def oracle(packet, key):
    x = int.from_bytes(packet, "big")
    if len(packet) != SIZE or x >= LIMIT or not 0 <= key < KEYS:
        return INVALID, None, None
    d = x // (BASE ** key) % BASE
    if d == 256:
        return EXHAUSTED, None, None
    return OK, d, wire(x + BASE ** key)


def vectors():
    data = [
        ("fresh", wire(0), 0),
        ("highest position", wire(0), 31),
        ("last use", wire(255), 0),
        ("already exhausted", wire(256), 0),
        ("one left at position 17", wire(LIMIT - 1 - BASE ** 17), 17),
        ("all exhausted", wire(LIMIT - 1), 31),
        ("needs the 257th bit", wire(2 ** 256), 12),
        ("mixed", wire(encode([(51 * i + 92) % BASE for i in range(KEYS)])), 9),
        ("first unused rank", wire(LIMIT), 0),
        ("invalid before exhaustion", wire(LIMIT + 256), 0),
        ("invalid position", wire(0), 32),
        ("short", bytes(32), 0),
        ("overlong", bytes(34), 0),
    ]
    for name, packet, key in data:
        status, slot, after = oracle(packet, key)
        yield dict(case=name, packet=packet.hex(), key=key, status=STATUS[status],
                   slot=slot, successor=after.hex() if after else None)


class Update(ct.Structure):
    _fields_ = [("packet", ct.c_uint8 * SIZE), ("slot", ct.c_uint8)]


def compile_reference(directory):
    lib = Path(directory) / "packed.so"
    cc = os.environ.get("CC", "cc")
    flags = shlex.split(os.environ.get("CFLAGS", ""))
    subprocess.run([cc, "-std=c99", "-O2", "-Wall", "-Wextra", "-Wconversion",
                    "-Werror", "-pedantic", "-shared", "-fPIC", *flags,
                    "packed_state.c", "-o", str(lib)], cwd=HERE, check=True)
    library = ct.CDLL(str(lib))
    propose = library.packed_propose
    propose.argtypes = [ct.POINTER(ct.c_uint8), ct.c_size_t, ct.c_size_t,
                        ct.POINTER(Update)]
    propose.restype = ct.c_int
    return library


def check_reference(propose):
    calls = 0

    def compare(packet, key):
        nonlocal calls
        source = (ct.c_uint8 * len(packet)).from_buffer_copy(packet)
        out = Update()
        ct.memset(ct.byref(out), 0xA5, ct.sizeof(out))
        before = bytes(out)
        status = propose(source, len(packet), key, ct.byref(out))
        assert bytes(source) == packet
        expected = oracle(packet, key)
        if status == OK:
            actual = (status, out.slot, bytes(out.packet))
        else:
            assert bytes(out) == before
            actual = (status, None, None)
        assert actual == expected, (packet.hex(), key, expected, actual)
        calls += 1
        return actual

    stored = json.loads((HERE / "vectors.json").read_text())
    assert stored == list(vectors())
    for row in stored:
        compare(bytes.fromhex(row["packet"]), row["key"])

    for x in (LIMIT, LIMIT + 1, LIMIT + 256, 2 ** 264 - 1, 2 ** 256 - 1, 2 ** 256):
        for i in range(KEYS):
            compare(wire(x), i)
    compare(bytes(), 0)
    compare(wire(0), ct.c_size_t(-1).value)
    assert propose(None, SIZE, 0, ct.byref(Update())) == INVALID
    assert propose((ct.c_uint8 * SIZE)(), SIZE, 0, None) == INVALID

    rng = random.Random(257)
    for background in ([0] * KEYS, [256] * KEYS, [rng.randrange(BASE) for _ in range(KEYS)]):
        x = encode(background)
        for i in range(KEYS):
            for d in range(BASE):
                compare(wire(x + (d - background[i]) * BASE ** i), i)
    for _ in range(4096):
        compare(wire(rng.randrange(LIMIT)), rng.randrange(KEYS))

    # Treat the C result as a proposal. Before commit it can be discarded.
    # After commit, failures never restore the old packet.
    packet = wire(0)
    schedule = list(range(KEYS)) * 256
    rng.shuffle(schedule)
    consumed = set()
    counters = [0] * KEYS
    abandoned, completed = set(), set()
    for tick, i in enumerate(schedule):
        if tick % 5 == 0:  # uncommitted, no slot consumed
            compare(packet, i)
        status, slot, after = compare(packet, i)
        assert status == OK and slot == counters[i]
        packet = after
        assert (i, slot) not in consumed
        consumed.add((i, slot))
        counters[i] += 1
        assert packet == wire(encode(counters))
        if tick % 7 == 0:  # committed, then interrupted before use
            abandoned.add((i, slot))
        else:
            completed.add((i, slot))
    assert abandoned.isdisjoint(completed)
    assert abandoned | completed == consumed
    assert len(abandoned) == 1171 and len(completed) == 7021
    for i, final in enumerate(counters):
        finished = sum(key == i for key, _ in completed)
        retired = sum(key == i for key, _ in abandoned)
        assert final == finished + retired == 256
    assert packet == wire(LIMIT - 1) and len(consumed) == 8192
    for i in range(KEYS):
        assert compare(packet, i)[0] == EXHAUSTED
    print(f"{len(stored)} fixtures, {calls} comparisons plus two null checks passed")
    print(f"{len(consumed)} distinct committed slots, {len(abandoned)} abandoned, all keys exhausted")


PHASES = 7
Pointer = ct.POINTER(ct.c_uint8)


class Settlement(ct.Structure):
    _fields_ = [("packet", ct.c_uint8 * SIZE), ("old_tag", ct.c_uint8)]


def checked_call(function, packet, output, *indices):
    source = (ct.c_uint8 * len(packet)).from_buffer_copy(packet)
    ct.memset(ct.byref(output), 0xA5, ct.sizeof(output))
    before = bytes(output)
    status = function(source, len(packet), *indices, ct.byref(output))
    assert bytes(source) == packet
    if status != OK:
        assert bytes(output) == before
        return status, None, None
    value = output.slot if isinstance(output, Update) else output.old_tag
    return status, value, bytes(output.packet)


def check_mark(lib, packet, key, phase):
    status, slot, advanced = oracle(packet, key)
    if phase >= PHASES:
        status, slot, advanced = INVALID, None, None
    if status == OK:
        tag = 1 + key + KEYS * phase
        advanced = wire(int.from_bytes(advanced, "big") + tag * LIMIT)
    actual = checked_call(lib.packed_mark, packet, Update(), key, phase)
    assert actual == (status, slot, advanced)
    return actual


def check_settle(lib, packet):
    tag, x = divmod(int.from_bytes(packet, "big"), LIMIT)
    valid = len(packet) == SIZE and tag <= PHASES * KEYS
    if tag:
        key = (tag - 1) % KEYS
        valid = valid and (x // BASE ** key) % BASE > 0
    expected = (OK, tag, wire(x)) if valid else (INVALID, None, None)
    actual = checked_call(lib.packed_settle, packet, Settlement())
    assert actual == expected
    return actual


def check_limits():
    for n, phases in ((32, 7), (64, 3)):
        ranks = BASE ** n
        one_label = n * 256 * BASE ** (n - 1)
        free_length = sum(256 ** k for k in range(n + 2))
        assert (1 + n * phases) * ranks <= 256 ** (n + 1)
        assert ranks + (phases + 1) * one_label > free_length


def check_journal(lib):
    check_limits()
    lib.packed_mark.argtypes = [Pointer, ct.c_size_t, ct.c_size_t, ct.c_size_t,
                               ct.POINTER(Update)]
    lib.packed_settle.argtypes = [Pointer, ct.c_size_t, ct.POINTER(Settlement)]
    for raw in (bytes(), bytes(32), bytes(34), wire(2 ** 264 - 1), wire(225 * LIMIT)):
        assert check_settle(lib, raw)[0] == INVALID
        assert check_mark(lib, raw, 0, 0)[0] == INVALID
    for key, phase in ((KEYS, 0), (0, PHASES), (0, ct.c_size_t(-1).value)):
        assert check_mark(lib, wire(0), key, phase)[0] == INVALID

    # Largest reachable marked word, with the last digit also terminal.
    prior = LIMIT - 1 - BASE ** (KEYS - 1)
    top = wire(225 * LIMIT - 1)
    assert check_mark(lib, wire(prior), KEYS - 1, PHASES - 1) == (OK, 255, top)
    assert check_settle(lib, top) == (OK, 224, wire(LIMIT - 1))

    rng = random.Random(897)
    for key in range(KEYS):
        for phase in range(PHASES):
            tag = 1 + key + KEYS * phase
            # A marked key cannot have digit zero, even with a legal tag.
            empty = LIMIT - 1 - 256 * BASE ** key
            assert check_settle(lib, wire(tag * LIMIT + empty))[0] == INVALID
            for d in range(BASE):
                x = rng.randrange(LIMIT)
                x += (d - x // BASE ** key % BASE) * BASE ** key
                status, slot, pending = check_mark(lib, wire(x), key, phase)
                if d == 256:
                    assert status == EXHAUSTED
                    continue
                assert slot == d
                assert checked_call(lib.packed_propose, pending, Update(), key)[0] == INVALID
                assert check_mark(lib, pending, (key + 1) % KEYS, 0)[0] == INVALID
                _, old_tag, idle = check_settle(lib, pending)
                assert old_tag == tag and idle == wire(x + BASE ** key)
                assert check_settle(lib, idle) == (OK, 0, idle)
    print("Journal: 57,568 key/label/digit combinations, 57,344 settlements passed")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python with assertions enabled")
    check_budget()
    with tempfile.TemporaryDirectory() as directory:
        library = compile_reference(directory)
        check_reference(library.packed_propose)
        check_journal(library)
