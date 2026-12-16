#!/usr/bin/env python3
"""Enumerate witness stack shapes in the two P2MR vector files at PIN-R4-net-node.

Self-written throwaway analysis on public data (protocol A7). Reads only the JSON
files; no upstream code is executed. Prints, for each row, the witness stack
length, the leaf script's final opcode, the error string, and (for the hybrid
file) whether the SHRINCS fields are present.
"""
import json
import sys
from collections import Counter


def rd_varint(b, i):
    x = b[i]
    if x < 0xfd:
        return x, i + 1
    if x == 0xfd:
        return int.from_bytes(b[i + 1:i + 3], "little"), i + 3
    if x == 0xfe:
        return int.from_bytes(b[i + 1:i + 5], "little"), i + 5
    return int.from_bytes(b[i + 1:i + 9], "little"), i + 9


def first_witness_stack(txhex):
    """Return the first input's witness stack items of a segwit tx hex."""
    b = bytes.fromhex(txhex)
    i = 4
    segwit = b[i] == 0 and b[i + 1] == 1
    if segwit:
        i += 2
    nvin, i = rd_varint(b, i)
    for _ in range(nvin):
        i += 36
        slen, i = rd_varint(b, i)
        i += slen
        i += 4
    nout, i = rd_varint(b, i)
    for _ in range(nout):
        i += 8
        slen, i = rd_varint(b, i)
        i += slen
    if not segwit:
        return None
    n, i = rd_varint(b, i)
    items = []
    for _ in range(n):
        l, i = rd_varint(b, i)
        items.append(b[i:i + l])
        i += l
    return items


def main(script_json, hybrid_json):
    with open(script_json) as f:
        sv = json.load(f)
    with open(hybrid_json) as f:
        hv = json.load(f)

    print("== hybrid file rows ==")
    fields = ["shrincs_msg", "shrincs_sig", "shrincs_state_ctr"]
    for k, row in enumerate(hv["vectors"]):
        stack = first_witness_stack(row["tx"])
        present = [n for n in fields if n in row]
        print(f"row {k}: leaf_version={row['leaf_version']} stack_len={len(stack)} "
              f"items={[len(x) for x in stack]} shrincs_fields={present} error={row['error']!r}")

    print("\n== script file summary ==")
    print("rows:", len(sv))
    print("stack length distribution:", dict(Counter(len(first_witness_stack(r["tx"])) for r in sv)))
    print("error strings:", dict(Counter(str(r.get("error")) for r in sv)))
    for k, r in enumerate(sv):
        stack = first_witness_stack(r["tx"])
        if len(stack) != 3:
            leaf = stack[-2]
            print(f"row {k}: stack_len={len(stack)} leaf_len={len(leaf)} "
                  f"leaf_last_byte=0x{leaf[-1]:02x} stack0_len={len(stack[0])} "
                  f"ecc={r.get('ecc')} error={r.get('error')!r} comment={r['comment']!r}")

    bad_marks = ("CLEANSTACK", "cleanstack", "invalid stack operation",
                 "Invalid stack operation", "SCRIPT_ERR_CLEANSTACK",
                 "SCRIPT_ERR_INVALID_STACK_OPERATION")
    hits = []
    for name, rows in (("script", sv), ("hybrid", hv["vectors"])):
        for k, r in enumerate(rows):
            blob = json.dumps(r)
            for m in bad_marks:
                if m in blob:
                    hits.append((name, k, m))
    print("\nrows mentioning a clean-stack or invalid-stack-operation error:", hits)

    print("\n== rows whose witness holds a SHRINCS-length item (>=548 bytes) ==")
    for name, rows in (("script", sv), ("hybrid", hv["vectors"])):
        for k, r in enumerate(rows):
            stack = first_witness_stack(r["tx"])
            big = [len(x) for x in stack if len(x) >= 548]
            if big:
                print(f"{name} row {k}: big_items={big} ecc={r.get('ecc', r.get('leaf_version') == 196)} "
                      f"error={r.get('error')!r} comment={r['comment']!r}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
