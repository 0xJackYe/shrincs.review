#!/usr/bin/env python3
"""Rebuild src/test/data/p521_schnorr_vectors.json of shrincsnet/bitcoin-dev (d8b78453)
from test/functional/test_framework/crypto/p521.py, taking only the messages from the file.

Usage: rebuild_p521_vectors.py <dir holding p521.py and p521_schnorr_vectors.json>
Run it in a container without network access."""
import json
import sys

sys.path.insert(0, sys.argv[1])
import p521  # noqa: E402

rows = json.load(open(sys.argv[1] + "/p521_schnorr_vectors.json"))
N, P = p521.ORDER, p521.P
ZERO, ONES = bytes(32), b"\x01" * 32


def be(n):
    return n.to_bytes(66, "big")


def field(row, name):
    return bytes.fromhex(row[name])


# Valid rows 0-5: fixed secret keys, default aux.
plan = [(be(d), ZERO) for d in (1, 1, 1, 2, N - 1, N - 2)]
# Valid rows 6-33: generate_key(bytes([i])), each message signed with aux 00..00 then 01..01.
for i in (0, 0, 0) + tuple(range(1, 12)):
    seckey = p521.generate_key(bytes([i]))[0]
    plan += [(seckey, ZERO), (seckey, ONES)]

ok = 0
for idx, (seckey, aux) in enumerate(plan):
    row = rows[idx]
    same_key = p521.compute_xonly_pubkey(seckey)[0] == field(row, "pubkey")
    same_sig = p521.sign_schnorr(seckey, field(row, "msg"), aux) == field(row, "sig")
    ok += row["valid"] and same_key and same_sig
print("valid rows rebuilt byte for byte:", ok, "of", sum(r["valid"] for r in rows))

# Invalid rows 34-63: each is a change of row 6 (key 0, 32-byte message, aux 00..00).
key0, pub0 = p521.generate_key(bytes([0]))
msg, sig = field(rows[6], "msg"), field(rows[6], "sig")
r, s = sig[:66], int.from_bytes(sig[66:], "big")


def flip(data, pos):
    return data[:pos] + bytes([data[pos] ^ 1]) + data[pos + 1:]


gen_pub = be(p521.GX)
challenge = p521.tagged_hash("P521Schnorr/challenge", r + gen_pub + msg)
expect = [(pub0, flip(msg, 0), sig), (pub0, msg + b"\x00", sig)]
expect += [(pub0, msg, flip(sig, pos)) for pos in (0, 1, 30, 65, 66, 67, 100, 131)]
expect += [
    (pub0, msg, p521.sign_schnorr(key0, msg, flip_p=True)),
    (pub0, msg, p521.sign_schnorr(key0, msg, flip_r=True)),
    (p521.generate_key(bytes([1]))[1], msg, sig),
    (pub0, msg, r + be(s + N)),
    (pub0, msg, r + be(N)),
    (pub0, msg, r + be(0)),
    (pub0, msg, be(P) + sig[66:]),
    (pub0, msg, be(2**528 - 1) + sig[66:]),
    (pub0, msg, be(0) + sig[66:]),
    (pub0, msg, sig[:131]),
    (pub0, msg, sig + b"\x01"),
    (pub0, msg, b""),
    (pub0[:65], msg, sig),
    (pub0 + b"\x00", msg, sig),
    (be(P), msg, sig),
    (be(int.from_bytes(pub0, "big") + 2**521), msg, sig),
    (be(3), msg, sig),
    (be(5), msg, sig),
    (be(7), msg, sig),
    (gen_pub, msg, r + challenge.rjust(66, b"\x00")),
]
bad = [34 + k for k, (pub, m, sg) in enumerate(expect)
       if (field(rows[34 + k], "pubkey"), field(rows[34 + k], "msg"), field(rows[34 + k], "sig")) != (pub, m, sg)]
print("invalid rows rebuilt byte for byte:", len(expect) - len(bad), "of", sum(not r["valid"] for r in rows), "mismatches:", bad)
print("distinct messages taken from the file:", len({r["msg"] for r in rows[:34]}))
