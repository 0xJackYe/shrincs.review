#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Assemble TVS-000061 from the regtest results of node_sweeps.py.

    generate.py OUT_DIR RESULTS.jsonl [RESULTS.jsonl ...]

Each result row holds the sweep parameters and the node's two answers: testmempoolaccept
(policy) and generateblock with that transaction alone (consensus). The expected outcome of every
row comes from the rules of doc/p2mr-pqc.md and BIP 342, coded below. The output files are one per sweep
(the key-type sweep split by key size), so each stays below the 262,144-byte file limit.
"""
import json
import os
import sys

TVS = "TVS-000061"
FMT = "shrincs-vector/1"
NODE = "bitcoin_dev_d8b7845"
# BIP 342 OP_SUCCESSx, kept by both P2MR leaf versions (doc/p2mr-pqc.md "Spending").
OP_SUCCESS = {80, 98, *range(126, 130), *range(131, 135), 137, 138, 141, 142, *range(149, 154), *range(187, 255)}
TRUE_PUSHES = {0x4F, *range(0x51, 0x61)}  # OP_1NEGATE, OP_1..OP_16: one true element
KNOWN_KEY = {0x01: 49, 0x03: 115, 0x07: 147}
DEFINED_HASH_TYPES = {0x01, 0x02, 0x03, 0x81, 0x82, 0x83}


def expect(sweep, p):
    """(consensus_valid, standard, rule) from the written rules."""
    if sweep == "leafver":
        if p["leaf_version"] in (0xC2, 0xC4):
            return True, True, "defined-leaf-version"
        return True, False, "undefined-leaf-version"
    if sweep == "opcode":
        op = p["opcode"]
        if op in OP_SUCCESS:
            return True, False, "op-success"
        if op in TRUE_PUSHES:
            return True, True, "true-push"
        return False, False, "fails"
    if sweep == "keytype":
        t, size = p["key_type"], p["key_size"]
        if t in KNOWN_KEY:
            if KNOWN_KEY[t] == size:
                return True, True, "known-key-signed"
            return False, False, "known-key-wrong-size"
        return True, False, "unknown-key-type"
    if sweep == "hashtype":
        if p["hash_type"] in DEFINED_HASH_TYPES:
            return True, True, "defined-hash-type"
        return False, False, "undefined-hash-type"
    raise ValueError(sweep)


def norm(msg):
    """Keep the reject code and the script error; drop txids, which change from run to run."""
    if msg in ("valid", "accept"):
        return msg
    msg = msg.replace("TestBlockValidity failed: ", "")
    code = msg.split(" ", 1)[0]
    err, depth = "", 0
    for ch in msg[msg.find("(") + 1:] if "(" in msg else "":
        depth += ch == "("
        if ch == ")":
            if depth == 0:
                break
            depth -= 1
        err += ch
    return f"{code} ({err})" if err else code


def vid(sweep, p):
    if sweep == "leafver":
        return f"leafver-{p['leaf_version']:02x}"
    if sweep == "opcode":
        return f"opcode-{p['leaf_version']:02x}-{p['opcode']:02x}"
    if sweep == "keytype":
        return f"keytype-{p['key_size']}-{p['key_type']:02x}"
    return f"hashtype-{p['hash_type']:02x}"


def main():
    out_dir, paths = sys.argv[1], sys.argv[2:]
    files, tally = {}, {"rows": 0, "consensus_match": 0, "policy_match": 0}
    mismatches = []
    for path in paths:
        for line in open(path):
            r = json.loads(line)
            sweep, p = r["sweep"], r["params"]
            cv, std, rule = expect(sweep, p)
            got_cv, got_std = r["block"] == "valid", r["mempool"] == "accept"
            row = {
                "format": FMT, "id": f"{TVS}/{vid(sweep, p)}", "category": sweep, "op": "p2mr_spend_regtest",
                "input": p,
                "expected": {"consensus_valid": cv, "standard": std, "rule": rule},
                "observed": {NODE: {"block": norm(r["block"]), "mempool": norm(r["mempool"])}},
            }
            key = {"keytype": f"keytype-{p.get('key_size')}", "opcode": f"opcode-{p.get('leaf_version', 0):02x}",
                   "hashtype": f"hashtype-{p.get('hash_type', 0) // 128}"}.get(sweep, sweep)
            files.setdefault(key, []).append(json.dumps(row, sort_keys=True, separators=(",", ":")))
            tally["rows"] += 1
            tally["consensus_match"] += cv == got_cv
            tally["policy_match"] += std == got_std
            if cv != got_cv or std != got_std:
                mismatches.append((row["id"], cv, got_cv, std, got_std, r["block"][:80], r["mempool"][:80]))
    for key, rows in files.items():
        name = "vectors.jsonl" if key == "leafver" else f"vectors-{key}.jsonl"
        with open(os.path.join(out_dir, name), "w", newline="\n") as fh:
            fh.write("\n".join(rows) + "\n")
    print(json.dumps(tally))
    for m in mismatches:
        print("MISMATCH", *m)


if __name__ == "__main__":
    main()
