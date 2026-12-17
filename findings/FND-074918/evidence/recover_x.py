#!/usr/bin/env python3
"""Recover the test signing key from residue k1/k2 and public session data."""
import hashlib
import sys

L = (1 << 446) - 13818066809895115352007386748515426880336692474882178609894547503885

def main(path):
    raw = {}
    for line in open(path, encoding="utf-8"):
        if "=" in line and not line.startswith(("mode=", "residue ")):
            key, value = line.strip().split("=", 1)
            if key in {"k1", "k2", "psig", "b", "e", "L", "pk", "x"}:
                raw[key] = bytes.fromhex(value)
    tag = b"decaf448/musig2/keyagg-coeff"
    tag_hash = hashlib.sha256(tag).digest()
    wide = b"".join(
        hashlib.sha256(tag_hash + tag_hash + raw["L"] + raw["pk"] + bytes([i])).digest()
        for i in range(4)
    )[:112]
    a = int.from_bytes(wide, "little") % L
    values = {key: int.from_bytes(value, "little") for key, value in raw.items()}
    ea = values["e"] * a % L
    recovered = (values["psig"] - values["k1"] - values["b"] * values["k2"]) * pow(ea, -1, L) % L
    match = recovered == values["x"]
    print(f"keyagg_coeff={a.to_bytes(56, 'little').hex()}")
    print(f"recovered_x={recovered.to_bytes(56, 'little').hex()}")
    print(f"expected_x={raw['x'].hex()}")
    print(f"MATCH={match}")
    return 0 if match else 1

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
