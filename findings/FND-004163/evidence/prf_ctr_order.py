#!/usr/bin/env python3
"""Own model (written from reading the sources, nothing imported from any pin).

For each stateless record of a family B known-answer response file, find the grinding counter k for
which   SHA-256(sk_prf || pk_seed || opt_rand || enc(k) || msg || be32(0))   equals the 32-byte
randomiser stored at signature offset N..N+32, trying enc = 4-byte little-endian and 4-byte
big-endian. opt_rand = pk_seed (deterministic signing in pors_sign). N = 16.
Usage: python3 -I prf_ctr_order.py <file.rsp> [max_ctr]
"""
import hashlib, struct, sys

N = 16
def records(path):
    rec = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = [x.strip() for x in line.split("=", 1)]
        if k == "count" and rec:
            yield rec; rec = {}
        rec[k] = v
    if rec:
        yield rec

def main():
    path = sys.argv[1]
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 1 << 22
    n_sl = n_le = n_be = n_zero = n_none = 0
    for r in records(path):
        if "stateless" not in r.get("label", "") or r.get("sig", "N/A") == "N/A":
            continue
        n_sl += 1
        sk = bytes.fromhex(r["sk"]); msg = bytes.fromhex(r["msg"]); sig = bytes.fromhex(r["sig"])
        sk_prf = sk[N:2*N]; pk_seed = sk[4*N:5*N]
        R = sig[N:N+32]
        base = hashlib.sha256(sk_prf + pk_seed + pk_seed)
        tail = msg + struct.pack(">I", 0)
        hit = None
        for k in range(limit):
            for name, enc in (("LE", struct.pack("<I", k)), ("BE", struct.pack(">I", k))):
                h = base.copy(); h.update(enc); h.update(tail)
                if h.digest() == R:
                    hit = (k, name) if k else (0, "LE=BE")
                    break
            if hit:
                break
        if hit is None:
            n_none += 1; print(f"count={r['count']} {r['label']}: no counter below {limit} reproduces R")
            continue
        k, name = hit
        if k == 0: n_zero += 1
        elif name == "LE": n_le += 1
        else: n_be += 1
        other = base.copy(); other.update(struct.pack(">I" if name != "BE" else "<I", k)); other.update(tail)
        print(f"count={r['count']} {r['label']}: ctr={k} order={name} R={R.hex()[:16]}.. "
              f"other-order-R={other.hexdigest()[:16]}.. same={other.digest()==R}")
    print(f"SUMMARY {path.split('/')[-1]}: stateless records {n_sl}; ctr=0 {n_zero}; "
          f"little-endian only {n_le}; big-endian only {n_be}; not found {n_none}")

main()
