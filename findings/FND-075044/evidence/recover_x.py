#!/usr/bin/env python3
"""Recover the test secret key from residual k and the public signature."""
import hashlib
import sys

L = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885

def main(path):
    raw = {}
    for line in open(path, encoding="utf-8"):
        if "=" in line and not line.startswith(("mode=", "residue ")):
            key, value = line.strip().split("=", 1)
            if key in {"k", "sig", "pk", "x"}:
                raw[key] = bytes.fromhex(value)
    r, s = raw["sig"][:56], int.from_bytes(raw["sig"][56:], "little")
    digest = bytes([0x24]) * 32
    tag_hash = hashlib.sha256(b"decaf448/schnorr/challenge").digest()
    wide = b"".join(
        hashlib.sha256(tag_hash + tag_hash + r + raw["pk"] + digest + bytes([i])).digest()
        for i in range(4)
    )[:112]
    e = int.from_bytes(wide, "little") % L
    recovered = (s - int.from_bytes(raw["k"], "little")) * pow(e, -1, L) % L
    match = recovered == int.from_bytes(raw["x"], "little")
    print(f"challenge={e.to_bytes(56, 'little').hex()}")
    print(f"recovered_x={recovered.to_bytes(56, 'little').hex()}")
    print(f"expected_x={raw['x'].hex()}")
    print(f"MATCH={match}")
    return 0 if match else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
