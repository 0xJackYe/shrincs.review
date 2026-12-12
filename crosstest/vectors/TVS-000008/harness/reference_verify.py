"""Run on the staged positive corpus inside the isolated test environment."""

import csv
import hashlib
import json
import sys
from pathlib import Path

from impl.shrincs import shrincs_verify


def main():
    with Path(sys.argv[1]).open(newline="", encoding="ascii") as source:
        for record in csv.DictReader(source, delimiter="	"):
            raw = {name: bytes.fromhex(record[name]) for name in ("msg", "sig", "ctx", "pubkey")}
            canonical = json.dumps(
                {name: value.hex() for name, value in raw.items()},
                sort_keys=True, separators=(",", ":"),
            ).encode("ascii")
            assert hashlib.sha256(canonical).hexdigest() == record["inputs_sha256"]
            accepted = shrincs_verify(raw["msg"], raw["sig"], raw["ctx"], raw["pubkey"])
            print(json.dumps({
                "row": int(record["row"]),
                "inputs_sha256": record["inputs_sha256"],
                "observed": "accepted" if accepted else "rejected",
            }))


if __name__ == "__main__":
    main()
