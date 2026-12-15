# SPDX-License-Identifier: MIT
"""TVS-000047 Python lane: PIN-R4-net-node test/functional/test_framework/crypto/p521.py.
Usage: lane_node_py.py <dir containing p521.py> < lines. Prints "id verify pubkey_valid lifted_y_parity"."""
import sys
sys.path.insert(0, sys.argv[1])
import p521  # noqa: E402

for line in sys.stdin:
    vid, pk, sig, msg = line.split()
    pkb, sigb, m = bytes.fromhex(pk), bytes.fromhex(sig), b"" if msg == "-" else bytes.fromhex(msg)
    pt = p521.lift_x(int.from_bytes(pkb, "big")) if len(pkb) == p521.PUBKEY_SIZE else None
    print(vid, int(p521.verify_schnorr(pkb, sigb, m)), int(pt is not None), "-" if pt is None else pt[1] % 2)
