"""Reproduce the CSV observations and generate the positive public verification set.

Call only on the fingerprinted public CSV. Use a network-disabled container.
"""
import csv
import ctypes
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

from impl.shrincs import shrincs_keygen, shrincs_sign, shrincs_verify

FINGERPRINT = "d63891b6bbc7076b8e7b2b7e8c8e6a8ed346d45f1b2f77c2d37f49a9e21c364a"
PREFIX = "TVS-000022"


def public_fixture(label, length):
    return hashlib.shake_256(f"{PREFIX}/{label}".encode("ascii")).digest(length)


def cases(source):
    raw = Path(source).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FINGERPRINT:
        raise ValueError("unexpected signatures_valid.csv fingerprint")
    official = list(csv.DictReader(io.StringIO(raw.decode("ascii"), newline="")))
    assert len(official) == 6
    for i, row in enumerate(official, 1):
        sk, pk, msg, ctx, sig = [bytes.fromhex(row[k]) for k in
                                 ("seckey", "pubkey", "message", "ctx", "signature")]
        ctr = int(row["state_ctr"]) if row["state_ctr"] else None
        rand = bytes.fromhex(row["opt_rand"]) if row["opt_rand"] else None
        yield f"signatures_valid.csv/{i}", sk, pk, msg, ctx, rand, ctr, sig, None

    # Select one compact-tree leaf at the end and start of each index width.
    sk, pk = shrincs_keygen(public_fixture("compact-test-seed", 48), bytes([0, 65]))
    for d in (n for k in range(8, 65, 8) for n in (k, k + 1)):
        label = f"compact-depth-{d}"
        msg = public_fixture(label + "/message", 2 * d - 1)
        ctx = public_fixture(label + "/context", 255 if d == 65 else d)
        yield f"{PREFIX}/{label}", sk, pk, msg, ctx, None, d - 1, None, (d, 1)

    # Keep index width fixed and move the set bit across a byte boundary.
    sk, pk = shrincs_keygen(public_fixture("balanced-test-seed", 48), bytes([1, 9]))
    for ctr in (255, 256):
        name = f"{PREFIX}/balanced-index-{ctr}"
        yield name, sk, pk, b"index", bytes(range(255)), None, ctr, None, (9, ctr)

    rand = public_fixture("stateless-test-randomness", 16)
    yield f"{PREFIX}/stateless", sk, pk, b"", bytes(range(255)), rand, None, None, None


def position(sig):
    assert isinstance(sig, bytes)
    if sig[0] == 255:
        assert len(sig) == 5777
        return None
    d = 255 - sig[0]
    width = (min(64, d) + 7) // 8
    assert len(sig) == 531 + 16 * d + width
    return d, int.from_bytes(sig[17:17+width], "big")


def main(csv_path, node_crypto_path, wallet, bridge):
    sys.path.insert(0, node_crypto_path)
    import shrincs as node_helper
    node = ctypes.CDLL(bridge).check_shrincs_signature
    node.restype = ctypes.c_bool
    node.argtypes = [ctypes.c_char_p, ctypes.c_size_t] * 4
    observed = {"r1_verify": True, "rust_verify": True, "node_cpp_verify": True,
                "node_python_verify": True, "rust_exact": True, "r1_exact": True}
    table, records = [], []
    for name, sk, pk, msg, ctx, rand, ctr, published, target in cases(csv_path):
        reference = shrincs_sign(msg, ctx, sk, ctr, rand)
        sig = reference if published is None else published
        assert sig == reference
        assert shrincs_verify(msg, sig, ctx, pk)
        assert node_helper.shrincs_verify(msg, sig, ctx, pk)
        assert node(msg, len(msg), sig, len(sig), ctx, len(ctx), pk, len(pk))
        coord = position(sig)
        table.append("\t".join([sk.hex(), pk.hex(), msg.hex(), ctx.hex(),
                                "" if rand is None else rand.hex(),
                                "" if ctr is None else str(ctr), sig.hex()]))
        if published is not None:
            row = {"source": name, "csv_sha256": FINGERPRINT,
                   "signature_sha256": hashlib.sha256(sig).hexdigest(),
                   "expected": True, "observed": observed}
        else:
            assert coord == target
            row = {"format": "shrincs-vector/1", "id": name, "op": "verify",
                   "input": {"pubkey": pk.hex(), "message": msg.hex(),
                             "ctx": ctx.hex(), "signature": sig.hex()},
                   "expected": True, "observed": observed,
                   "reason": "The R1 signer generated this public test signature and the wallet reproduced it exactly."}
        row["bytes"] = len(sig)
        row["depth_index"] = coord
        records.append(row)
    result = subprocess.run([wallet], input="\n".join(table) + "\n",
                            text=True, stdout=subprocess.PIPE, check=True)
    lengths = [int(s) for s in result.stdout.splitlines()]
    assert lengths == [r["bytes"] for r in records]
    for row in records:
        print(json.dumps(row, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("comparison checks require assertions")
    main(*sys.argv[1:])
