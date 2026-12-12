"""Prepare the harness table from the pinned node JSON or project JSONL."""

import hashlib
import json
import sys
from pathlib import Path


FIELDS = ("msg", "sig", "ctx", "pubkey")


def main():
    text = Path(sys.argv[1]).read_text()
    if text.lstrip().startswith("["):
        records = json.loads(text)
    else:
        records = []
        for line in text.splitlines():
            entry = json.loads(line)["input"]
            records.append({
                "msg": entry["message"],
                "sig": entry["signature"],
                "ctx": entry["ctx"],
                "pubkey": entry["pubkey"],
            })
    print("row", "inputs_sha256", *FIELDS, sep="\t")
    for row, record in enumerate(records, 1):
        data = {field: bytes.fromhex(record[field]).hex() for field in FIELDS}
        canonical = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("ascii")
        fingerprint = hashlib.sha256(canonical).hexdigest()
        print(row, fingerprint, *(data[field] for field in FIELDS), sep="\t")


if __name__ == "__main__":
    main()
