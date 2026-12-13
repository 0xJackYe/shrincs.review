"""Which keygen label produced each signature row's keypair?

Pure hashlib, no reference code imported (protocol F2). It re-implements the
seed derivation of tools/gen_test_vectors.py line 40 at PIN-R1-bip-vectors,
blob 2dfbbec79496aa958a73889410961f10d1c263a5:

    derived = sha256(seed + b"1") + sha256(seed + b"2")

and compares the result against the first 48 bytes of every seckey in
SIGNATURES_VALID_TEST_VEC_INPUTS (same file, lines 71-167). The 48-byte
prefix is sk_seed || sk_prf || pk_seed, the same value the keygen CSV
publishes in its "seed" column.
"""

import hashlib

# tools/gen_test_vectors.py 26-33 (the keygen CSV's labels, in row order).
KEYGEN_LABELS = [b"bxmss-5", b"bxmss-8", b"uxmss-5", b"uxmss-6",
                 b"uxmss-8", b"uxmss-255"]

# tools/gen_test_vectors.py 71-167: the 48-byte seed prefix of each of the six
# signature rows, in row order. Rows 1, 2 and 4 are the UXMSS depth-6 keypair
# (state_ctr 0, 2, and None); row 3 is BXMSS depth 5; rows 5 and 6 are UXMSS
# depth 255.
ROW_PREFIXES = [
    "9808b8a20a3985fe718939c9346d8965d46620508f040f53774de8070795a061"
    "759a6b5e090187b5ec68cd47e03b7339",
    "9808b8a20a3985fe718939c9346d8965d46620508f040f53774de8070795a061"
    "759a6b5e090187b5ec68cd47e03b7339",
    "659f1db58b8e2d879fc3915ba778c93b62262cbc144bf4707d0705780ba2e2e8"
    "fd88bc133af444b91aa77bcd01bd27dd",
    "9808b8a20a3985fe718939c9346d8965d46620508f040f53774de8070795a061"
    "759a6b5e090187b5ec68cd47e03b7339",
    "da5224d25101b32ec768fe5d206ec439c1fd6eedad5b4f07ead77a8a36b1158b"
    "18c9d2e2458f0582e6c6b00c8730d32e",
    "da5224d25101b32ec768fe5d206ec439c1fd6eedad5b4f07ead77a8a36b1158b"
    "18c9d2e2458f0582e6c6b00c8730d32e",
]

sha256 = lambda b: hashlib.sha256(b).digest()


def derive(label: bytes) -> str:
    return (sha256(label + b"1") + sha256(label + b"2"))[:48].hex()


def main() -> None:
    for row, prefix in enumerate(ROW_PREFIXES, start=1):
        matches = [l.decode() for l in KEYGEN_LABELS if derive(l) == prefix]
        print(f"row {row}: {prefix[:16]}... -> keygen label {matches or 'NONE'}")

    print()
    # Short label search for the unmatched prefix, to show where it comes from.
    target = ROW_PREFIXES[0]
    for n in range(0, 300):
        for label in (f"uxmss-{n}", f"uxmss{n}", f"bxmss-{n}"):
            if derive(label.encode()) == target:
                print(f"row 1 prefix is the keygen derivation of label {label!r}"
                      f" (no such label is in KEYGEN_TEST_VEC_INPUTS)")

    print()
    for label in KEYGEN_LABELS:
        used = derive(label) in ROW_PREFIXES
        print(f"keygen row {label.decode():10s} is "
              f"{'used' if used else 'ORPHANED'} by the six signature rows")


if __name__ == "__main__":
    main()
