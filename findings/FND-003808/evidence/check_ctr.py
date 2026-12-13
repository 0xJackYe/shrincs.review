#!/usr/bin/env python3
"""Recover the PORS+FP grinding counter, and the byte order it was hashed in, from the 32-byte R of
stateless Family B signatures. Standard library only; builds and runs no repository code.

Model of prf_msg with a counter, as written in all three implementations (deterministic signing,
opt_rand = PK.seed; R is the first and only 32-byte output block, block index 0):

    R = SHA-256(SK.prf || PK.seed || opt_rand || ctr (4 bytes) || m || 00000000)

The only thing that differs is how the 4 bytes of ctr are produced. The 48-byte seed is
SK.seed || SK.prf || PK.seed (shrincs_restore). Input: signatures.json in this directory, which holds
the R that each implementation put in its signature for the same seed and message.
"""
import hashlib, json, os

def r_of(seed, msg, ctr4):
    sk_prf, pk_seed = seed[16:32], seed[32:48]
    return hashlib.sha256(sk_prf + pk_seed + pk_seed + ctr4 + msg + bytes(4)).digest()

def find(seed, msg, r, limit=60_000_000):
    for c in range(limit):
        le, be = c.to_bytes(4, "little"), c.to_bytes(4, "big")
        if r_of(seed, msg, le) == r:
            return c, "either" if le == be else "little-endian"
        if r_of(seed, msg, be) == r:
            return c, "big-endian"
    return None, "not found"

rows = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "signatures.json")))
print("set  case  shrincs-c ctr, order     shrincs-cpp ctr, order   shrincs-rs ctr, order    same bytes: c=cpp c=rs")
tally = {}
for row in rows:
    seed, msg = bytes.fromhex(row["seed"]), bytes.fromhex(row["msg"])
    got = [find(seed, msg, bytes.fromhex(row[k])) for k in ("R_c", "R_cpp", "R_rs")]
    s = row["sig_sha256"]
    print(f'{row["set"]:<4} {row["case"]:>4}  ' + "  ".join(f"{c:>8} {o:<13}" for c, o in got)
          + f'  {s["c"] == s["cpp"]!s:<5} {s["c"] == s["rs"]!s:<5}')
    t = tally.setdefault(row["set"], [0, 0, 0, 0])
    t[0] += 1
    t[1] += s["c"] == s["cpp"]
    t[2] += s["c"] == s["rs"]
    t[3] += all(v == "1" for v in row["verify"].values())
for k, (n, a, b, v) in tally.items():
    print(f"{k}: {n} cases; shrincs-c = shrincs-cpp in {a}; shrincs-c = shrincs-rs in {b}; "
          f"all nine signer/verifier pairs accept in {v}")
