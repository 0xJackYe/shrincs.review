"""Does any keygen row produce the keypair that a signature row signs under?

Run from a scratch directory laid out as the upstream repository is, with the
pinned copies in place: impl/shrincs.py (blob 414ed01c) and
tools/gen_test_vectors.py (blob 2dfbbec7). Python 3.9.6, network none.

Runs the pinned generator (tools/gen_test_vectors.py, blob 2dfbbec7) against the
pinned reference (impl/shrincs.py, blob 414ed01c), then compares each signature
row's seckey with every keygen row field by field, and prints the pubkeys for
structure 0006 from both files.
"""
import csv, hashlib, os, subprocess, sys

env = dict(os.environ, PYTHONPATH=".")
subprocess.run([sys.executable, "tools/gen_test_vectors.py"], check=True, env=env)

for f in ("keygen.csv", "signatures_valid.csv"):
    got = hashlib.sha256(open(f"vectors/{f}", "rb").read()).hexdigest()
    want = open(f"vectors/{f}.fp").read().strip()
    print(f"{f}: sha256 {got} fingerprint-match={got == want}")

kg = list(csv.DictReader(open("vectors/keygen.csv")))
sg = list(csv.DictReader(open("vectors/signatures_valid.csv")))
print(f"\nkeygen rows {len(kg)}, signature rows {len(sg)}\n")

for i, r in enumerate(sg, 1):
    same = [k for k in kg if k["seckey"] == r["seckey"]]
    seed_same = [k for k in kg if k["seed"] == r["seckey"][:96]]
    print(f"row {i}: structure {r['seckey'][128:132]} | identical seckey in keygen.csv: "
          f"{len(same)} | same 48-byte seed in keygen.csv: {len(seed_same)}")

k6 = [k for k in kg if k["structure"] == "0006"]
print(f"\nkeygen 0006 pubkey: {k6[0]['pubkey'] if k6 else 'none'}")
print(f"rows 1/2/4 pubkey : {sg[0]['pubkey']}")
print(f"equal: {bool(k6) and k6[0]['pubkey'] == sg[0]['pubkey']}")
