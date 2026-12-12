"""Record fixed input fingerprints and verdicts from the pinned node verifier."""

import csv
import ctypes
import hashlib
import json
import sys
from pathlib import Path


def main():
    library = ctypes.CDLL(sys.argv[1])
    verify = library.check_shrincs_signature
    verify.argtypes = [ctypes.c_char_p, ctypes.c_size_t] * 4
    verify.restype = ctypes.c_bool
    with Path(sys.argv[2]).open(newline="", encoding="ascii") as source:
        for record in csv.DictReader(source, delimiter="\t"):
            raw = {name: bytes.fromhex(record[name]) for name in ("msg", "sig", "ctx", "pubkey")}
            canonical = json.dumps(
                {name: value.hex() for name, value in raw.items()},
                sort_keys=True, separators=(",", ":"),
            ).encode("ascii")
            assert hashlib.sha256(canonical).hexdigest() == record["inputs_sha256"]
            arguments = [item for value in raw.values() for item in (value, len(value))]
            print(json.dumps({
                "row": int(record["row"]),
                "inputs_sha256": record["inputs_sha256"],
                "observed": "accepted" if verify(*arguments) else "rejected",
            }))


if __name__ == "__main__":
    main()
