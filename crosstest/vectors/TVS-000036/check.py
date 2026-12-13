"""Check the committed rows independently. Python 3 standard library only."""
import json
from pathlib import Path
import struct

# Total prefix lengths at maximum context, from the individual R1 call paths.
PREFIX_255 = {"PRF_msg_sf": 362, "PRF_msg_sl": 353, "H_msg_sf": 330, "H_msg_sl": 321}
MAX_BYTES = (2**64 - 1) // 8
LIMIT = ((MAX_BYTES - max(PREFIX_255.values())) // 64) * 64


def check_uint(i):
    fmt = {1: ">B", 2: ">H", 4: ">I", 8: ">Q"}[i["width_bytes"]]
    try:
        encoded = struct.pack(fmt, int(i["value"])).hex()
    except struct.error:
        encoded = None
    return {"in_range": encoded is not None, "hex": encoded}


def check_length(i):
    n, c = int(i["message_bytes"]), i["ctx_bytes"]
    out = {"context_valid": c <= 255, "message_in_range": 0 <= n <= LIMIT, "inner": None}
    if c > 255:
        out.update(sign="ContextTooLong", verify=False)
        return out
    out["inner"] = {}
    for path, prefix in PREFIX_255.items():
        bits = (prefix - (255 - c) + n) * 8
        out["inner"][path] = {
            "remaining_bytes": str(((1 << 64) - 1 - bits) // 8),
            "bit_length_be": f"{bits:016x}" if bits.bit_length() <= 64 else None,
        }
    return out


def check(rows):
    required = set()
    for w in (1, 2, 4, 8):
        for x in (-1, 0, int("0102030405060708"[:2*w], 16), 256**w - 1, 256**w):
            required.add(("uint_be", w, str(x)))
    for c in (0, 255):
        lengths = [0, LIMIT - 1, LIMIT, LIMIT + 1]
        for prefix in PREFIX_255.values():
            end = MAX_BYTES - prefix + (255 - c)
            lengths.extend([end, end + 1])
        required.update(("message_budget", c, str(n)) for n in lengths)
    required.add(("message_budget", 256, "0"))

    seen = set()
    for row in rows:
        op, i, name = row["op"], row["input"], row["id"]
        if name in seen or row["format"] != "shrincs-vector/1":
            raise ValueError(name)
        seen.add(name)
        if op == "uint_be":
            key, answer = (op, i["width_bytes"], i["value"]), check_uint(i)
        elif op == "message_budget":
            key, answer = (op, i["ctx_bytes"], i["message_bytes"]), check_length(i)
        else:
            raise ValueError(op)
        if key not in required or row["expected"] != answer:
            raise ValueError(name)
        required.remove(key)
    if required:
        raise ValueError(f"missing inputs: {required}")
    print(f"Verified {len(seen)} distinct input and expected-output pairs.")


if __name__ == "__main__":
    with Path(__file__).with_name("vectors.jsonl").open(encoding="utf-8") as stream:
        check(json.loads(line) for line in stream)
