"""Generate the project rows and the fingerprint-only audit of public keygen.csv.

Run in an isolated container with the R1 implementation on PYTHONPATH.
Use only these public fixtures. The Rust child's output is an internal pipe.
"""
import csv
import ctypes
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys

from impl.shrincs import shrincs_keygen, shrincs_pubkey_from_seckey, shrincs_verify

FINGERPRINT = "bb95274a3fdcca72c7743fe0f4336827e62bab92f8a048320edacfc0548f672a"
CONTEXT = b"keygen-interchange"
PREFIX = "TVS-000021"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def cases(source):
    raw = Path(source).read_bytes()
    if digest(raw) != FINGERPRINT:
        raise ValueError("unexpected keygen.csv fingerprint")
    official = list(csv.DictReader(io.StringIO(raw.decode("ascii"), newline="")))
    assert len(official) == 6
    for i, row in enumerate(official, 1):
        seed, st, sk, pk = [bytes.fromhex(row[k]) for k in ("seed", "structure", "seckey", "pubkey")]
        last = (1 << st[1]) - 1 if st[0] else st[1]
        yield f"keygen.csv/{i}", seed, st, last, (sk, pk)
    # Public data only. Vary the structure while holding the seed fixed in each group.
    # Use distinct (depth, index) positions for the downstream checks within a group.
    for group, settings in [
        ("A", [(0, 1, 0), (1, 1, 0), (0, 3, 1), (1, 3, 0)]),
        ("B", [(0, 7, 6), (1, 7, 0), (0, 8, 7), (1, 8, 0), (0, 65, 64)]),
    ]:
        label = f"{PREFIX} public test seed {group}".encode("ascii")
        seed = hashlib.sha384(label).digest()
        for shape, depth, counter in settings:
            st = bytes([shape, depth])
            yield f"{PREFIX}/{group}-{st.hex()}", seed, st, counter, None


def main(csv_path, node_crypto_path, wallet, bridge):
    sys.path.insert(0, node_crypto_path)
    import shrincs as node_helper
    node = ctypes.CDLL(bridge).check_shrincs_signature
    node.restype = ctypes.c_bool
    node.argtypes = [ctypes.c_char_p, ctypes.c_size_t] * 4
    fixtures = list(cases(csv_path))
    messages = [("fixture:" + case[0]).encode("ascii") for case in fixtures]
    table = "".join(
        f"{seed.hex()}\t{st.hex()}\t{ctr}\t{m.hex()}\t{CONTEXT.hex()}\n"
        for (_, seed, st, ctr, _), m in zip(fixtures, messages, strict=True))
    output = subprocess.run([wallet], input=table, text=True, stdout=subprocess.PIPE, check=True)
    records = []
    used = set()
    for case, msg, line in zip(fixtures, messages, output.stdout.splitlines(), strict=True):
        name, seed, st, counter, published = case
        wsk, wpk, sig = [bytes.fromhex(x) for x in line.split("\t")]
        sk, pk = shrincs_keygen(seed, st)
        nsk, npk = node_helper.shrincs_keygen(seed, st)
        assert len(sk) == 82 and len(pk) == 48
        assert sk[:48] == seed and sk[64:66] == st and sk[32:64] + sk[66:] == pk
        assert shrincs_pubkey_from_seckey(sk) == pk == node_helper.shrincs_pubkey_from_seckey(nsk)
        assert sk == nsk == wsk and pk == npk == wpk
        if published is not None:
            assert (sk, pk) == published
        assert sig[0] < 255
        depth = 255 - sig[0]
        width = (min(64, depth) + 7) // 8
        index = int.from_bytes(sig[17:17+width], "big")
        pos = (seed, depth, index)
        assert pos not in used
        used.add(pos)
        assert shrincs_verify(msg, sig, CONTEXT, pk)
        assert node(msg, len(msg), sig, len(sig), CONTEXT, len(CONTEXT), pk, len(pk))
        observed = {
            "r1": "both key encodings match",
            "node_python": "both key encodings match",
            "rust_wallet": "both key encodings match",
            "wallet_verify": True, "reference_verify": True, "node_cpp_verify": True,
        }
        check = {"counter": counter, "depth": depth, "index": index, "signature_sha256": digest(sig)}
        if published is not None:
            record = {"source": name, "csv_sha256": FINGERPRINT, "expected": "both keys equal CSV",
                      "public_key_sha256": digest(pk), "observed": observed, "check": check}
        else:
            record = {
                "format": "shrincs-vector/1", "id": name, "op": "keygen",
                "input": {"seed": seed.hex(), "structure": st.hex()},
                "expected": {"pubkey": pk.hex(), "seckey_sha256": digest(sk)},
                "reason": "R1 impl/shrincs.py 1721-1730 derives both roots and serializes the structure only in the secret key.",
                "observed": observed, "check": check,
            }
        records.append(record)
    for record in records:
        print(json.dumps(record, separators=(",", ":"), sort_keys=True))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("comparison checks require assertions")
    main(*sys.argv[1:])
