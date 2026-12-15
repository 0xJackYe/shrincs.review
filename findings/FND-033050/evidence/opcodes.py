#!/usr/bin/env python3
"""Count executed opcodes in the leaf scripts of p2mr_script_vectors.json.

Usage: python3 opcodes.py /path/to/p2mr_script_vectors.json

The script reads only bytes. It decodes each transaction's witness, finds the
leaf script (the item before the control block; for the two malformed-control
rows, the second witness item), skips push data, and counts opcodes.
"""
import json
import sys
from collections import Counter

HASH_OPS = {
    0xa6: "OP_RIPEMD160",
    0xa7: "OP_SHA1",
    0xa8: "OP_SHA256",
    0xa9: "OP_HASH160",
    0xaa: "OP_HASH256",
}
BRANCH_OPS = {0x63: "OP_IF", 0x64: "OP_NOTIF"}
TIMELOCK_OPS = {0xb1: "OP_CHECKLOCKTIMEVERIFY", 0xb2: "OP_CHECKSEQUENCEVERIFY"}
NAMES = {
    0x00: "OP_0",
    0x50: "OP_SUCCESS80",
    0x51: "OP_1",
    0x52: "OP_2",
    0x75: "OP_DROP",
    0x91: "OP_NOT",
    0x9c: "OP_NUMEQUAL",
    0xac: "OP_CHECKSIG",
    0xad: "OP_CHECKSIGVERIFY",
    0xae: "OP_CHECKMULTISIG",
    0xab: "OP_CODESEPARATOR",
    0xba: "OP_CHECKSIGADD",
}
NAMES.update(HASH_OPS)
NAMES.update(BRANCH_OPS)
NAMES.update(TIMELOCK_OPS)


def read_varint(b, i):
    x = b[i]
    i += 1
    if x < 0xfd:
        return x, i
    if x == 0xfd:
        return int.from_bytes(b[i:i + 2], "little"), i + 2
    if x == 0xfe:
        return int.from_bytes(b[i:i + 4], "little"), i + 4
    return int.from_bytes(b[i:i + 8], "little"), i + 8


def witness(hex_tx):
    b = bytes.fromhex(hex_tx)
    i = 4
    segwit = b[i] == 0 and b[i + 1] == 1
    if segwit:
        i += 2
    n_in, i = read_varint(b, i)
    for _ in range(n_in):
        i += 36
        script_len, i = read_varint(b, i)
        i += script_len + 4
    n_out, i = read_varint(b, i)
    for _ in range(n_out):
        i += 8
        script_len, i = read_varint(b, i)
        i += script_len
    if not segwit:
        return []
    items = []
    for _ in range(n_in):
        n, i = read_varint(b, i)
        stack = []
        for _ in range(n):
            length, i = read_varint(b, i)
            stack.append(b[i:i + length])
            i += length
        items.append(stack)
    return items


def leaf_script(items):
    # The witness is [signatures..., script, control] and optionally an annex.
    # The annex is the last item and starts with 0x50.
    if len(items) >= 3 and items[-1][:1] == b"\x50":
        return items[-3]
    return items[-2] if len(items) >= 2 else None


def count(script):
    counts = Counter()
    i = 0
    while i < len(script):
        op = script[i]
        i += 1
        if 0x01 <= op <= 0x4b:
            i += op
        elif op == 0x4c:
            n = script[i]
            i += 1 + n
        elif op == 0x4d:
            n = int.from_bytes(script[i:i + 2], "little")
            i += 2 + n
        elif op == 0x4e:
            n = int.from_bytes(script[i:i + 4], "little")
            i += 4 + n
        else:
            counts[op] += 1
    return counts


def main(path):
    rows = json.load(open(path))
    total = Counter()
    sets = Counter()
    for row in rows:
        script = leaf_script(witness(row["tx"])[0])
        counts = count(script)
        total.update(counts)
        sets[tuple(sorted(counts.items()))] += 1
    print("rows:", len(rows))
    print("executed opcodes:")
    for op, n in sorted(total.items()):
        print(f"  0x{op:02x} {NAMES.get(op, 'unknown')}: {n}")
    print("distinct opcode multisets:", len(sets))
    for multiset, n in sorted(sets.items(), key=lambda kv: (-kv[1], kv[0])):
        text = ", ".join(f"{NAMES.get(op, f'0x{op:02x}')}={c}" for op, c in multiset)
        print(f"  {n} scripts: {text}")
    missing = []
    for op, name in {**BRANCH_OPS, **TIMELOCK_OPS, **HASH_OPS}.items():
        if not total[op]:
            missing.append(name)
    print("missing:", ", ".join(missing) if missing else "none")


if __name__ == "__main__":
    main(sys.argv[1])
