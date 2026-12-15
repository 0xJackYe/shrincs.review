#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""TVS-000047: write lane input lines, or merge lane outputs into vectors.jsonl.

  merge.py lines VECTORS OUT_LINES
  merge.py merge VECTORS LANE_DIR   (reads int128.txt portable.txt rust.txt python.txt; rewrites VECTORS)
"""
import json
import sys

LANES = {
    "node_cpp_int128": "int128.txt",
    "node_cpp_portable": "portable.txt",
    "wallet_rust_bdk_p521": "rust.txt",
    "node_python_p521_py": "python.txt",
}


def load(path):
    return [json.loads(x) for x in open(path)]


def lines(vectors, out):
    with open(out, "w") as f:
        for r in load(vectors):
            i = r["input"]
            f.write(f'{r["id"]} {i["pubkey"] or "-"} {i["sig"] or "-"} {i["msg"] or "-"}\n')


def merge(vectors, lane_dir):
    rows = load(vectors)
    got = {}
    for lane, fn in LANES.items():
        for line in open(f"{lane_dir}/{fn}"):
            f = line.split()
            obs = {"valid": f[1] == "1", "pubkey_valid": f[2] == "1"}
            if len(f) > 3 and f[3] != "-":
                obs["lifted_y_parity"] = "odd" if f[3] == "1" else "even"
            got.setdefault(f[0], {})[lane] = obs
    verdict_mismatch, parity_notes = [], []
    for r in rows:
        obs = got[r["id"]]
        assert set(obs) == set(LANES), r["id"]
        r["observed"] = obs
        exp = r["expected"]
        for lane, o in obs.items():
            if o["valid"] != exp["valid"] or o["pubkey_valid"] != exp["pubkey_valid"]:
                verdict_mismatch.append((r["id"], lane, o, exp))
            if o.get("lifted_y_parity") == "odd":
                parity_notes.append((r["id"], lane))
    with open(vectors, "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print(len(rows), "vectors x", len(LANES), "lanes")
    print("verdict mismatches:", len(verdict_mismatch))
    for m in verdict_mismatch:
        print("  MISMATCH", m)
    print("odd-y lifts (even expected):", parity_notes)


if __name__ == "__main__":
    {"lines": lines, "merge": merge}[sys.argv[1]](*sys.argv[2:])
