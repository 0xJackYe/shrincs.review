#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""affine-v1 message: msg[i] = (0x9d*i + 0x3b*msg_len + 0x11) mod 256.

Exhaustive-sweep differential vectors: libshrincs C99 vs bdk_shrincs vs a spec model.

Standard library only. Two steps:
  generate.py requests OUT_DIR
      writes OUT_DIR/requests.txt (one harness request per line) and OUT_DIR/cases.json
  generate.py assemble OUT_DIR LANE=FILE [LANE=FILE ...]
      reads each lane's reply file (one line per request, same order) and writes
      OUT_DIR/vectors.jsonl and OUT_DIR/vectors-sweep-{thash,prf,f}.jsonl

The spec model follows SHRINCS.md: thash(pk_seed, adrs, m) = SHA256(pk_seed || 0^48 || adrs || m)[:16]
and H_grind = SHA256(pk_seed || 0^48 || adrs[0:10] || digest || 0^8 || counter_be16)[:16].
"""
import hashlib, json, os, sys

N = 16
SF_WOTS_C_HASH, SF_WOTS_C_PK, SF_WOTS_C_PRF, SF_WOTS_C_GRIND = 16, 17, 21, 22
M64 = (1 << 64) - 1
FMT = "shrincs-vector/1"
TVS = "TVS-000060"


def pack(h, idx, ty, w1, w2, w3):
    return bytes([h]) + idx.to_bytes(8, "big") + bytes([ty]) + w1.to_bytes(4, "big") + w2.to_bytes(4, "big") + w3.to_bytes(4, "big")


def thash(pk, adrs, m):
    return hashlib.sha256(pk + bytes(48) + adrs + m).digest()[:N]


def h_grind(pk, h, idx, dg, ctr, pad=8):
    a = pack(h, idx, SF_WOTS_C_GRIND, 0, 0, 0)
    return hashlib.sha256(pk + bytes(48) + a[:10] + dg + bytes(pad) + ctr.to_bytes(2, "big")).digest()[:N]


def prf(pk, sk, h, idx, bal, depth, chain):
    return thash(pk, pack(h, idx, SF_WOTS_C_PRF, (bal << 24) + (depth << 16), chain, 0), sk)


def f(pk, h, idx, chain, j, m):
    return thash(pk, pack(h, idx, SF_WOTS_C_HASH, 0, chain, j), m)


def map_digest(pk, h, idx, dg, ctr):
    x = h_grind(pk, h, idx, dg, ctr)
    ix = [d for b in x for d in (b >> 4, b & 15)]
    return ix if sum(ix) == 240 else None


def chain(pk, h, idx, c, node, start, stop):
    for j in range(start, stop):
        node = f(pk, h, idx, c, j, node)
    return node


def wots_keygen_sign(sk, pk, dg, h, idx, bal, depth):
    tips = b"".join(chain(pk, h, idx, i, prf(pk, sk, h, idx, bal, depth, i), 0, 15) for i in range(32))
    pub = thash(pk, pack(h, idx, SF_WOTS_C_PK, 0, 0, 0), tips)
    for ctr in range(1 << 16):
        ix = map_digest(pk, h, idx, dg, ctr)
        if ix is not None:
            break
    else:
        return pub, None
    sig = ctr.to_bytes(2, "big") + b"".join(chain(pk, h, idx, i, prf(pk, sk, h, idx, bal, depth, i), 0, ix[i]) for i in range(32))
    return pub, sig


def wots_pk_from_sig(pk, sig, dg, h, idx):
    ix = map_digest(pk, h, idx, dg, int.from_bytes(sig[:2], "big"))
    if ix is None:
        return None
    tips = b"".join(chain(pk, h, idx, i, sig[2 + 16 * i:18 + 16 * i], ix[i], 15) for i in range(32))
    return thash(pk, pack(h, idx, SF_WOTS_C_PK, 0, 0, 0), tips)


def stream(label, n):
    """Deterministic bytes: SHA-256 in counter mode over a label."""
    out = b""
    i = 0
    while len(out) < n:
        out += hashlib.sha256(label.encode() + i.to_bytes(4, "big")).digest()
        i += 1
    return out[:n]


def affine_msg(n):
    return bytes(((i * 0x9D) + (n * 0x3B) + 0x11) & 0xFF for i in range(n))


SEEDS = [bytes(16), b"\xff" * 16, b"\x80" + bytes(15), bytes(range(16))]
SEED_NAMES = ["zero", "ff", "msb", "ramp"]


def hx(b):
    return b.hex() if b else "-"


def build():
    cases = []
    # A. thash: every message length 0..SHRINCS_THASH_MAX_MSG (512).
    for n in range(513):
        s = n % 4
        adrs = pack(n % 256, (n * 0x9E3779B97F4A7C15) & M64, (n * 7) % 256, n * 0x01010101 & 0xFFFFFFFF, (n << 16) | n, M64 >> 32 if n % 2 else 0)
        m = affine_msg(n)
        cases.append(dict(file="thash", id=f"thash-len-{n:03d}", category="thash", op="thash",
                          input=dict(pk_seed=SEEDS[s].hex(), adrs=adrs.hex(), msg_len=n,
                                     msg="affine-v1"),
                          purpose=f"{(86 + n) % 64} mod 64 after the prefix, seed {SEED_NAMES[s]}",
                          req=f"T {SEEDS[s].hex()} {adrs.hex()} {hx(m)}", expect=thash(SEEDS[s], adrs, m).hex()))
    # B. PRF address: every tree_depth 0..255 under both balance flags.
    sk = stream("tvs-sk", 16)
    for bal in (0, 1):
        for d in range(256):
            h, idx, c = d ^ 0xA5, (d << 56) | (bal << 40) | d, d % 32
            pk = SEEDS[(d + bal) % 4]
            cases.append(dict(file="prf", id=f"prf-bal{bal}-depth-{d:03d}", category="adrs", op="wots_c_prf",
                              input=dict(pk_seed=pk.hex(), sk_seed=sk.hex(), node_height=h, node_index=str(idx),
                                         tree_balanced=bool(bal), tree_depth=d, chain_index=c),
                              purpose="WotsCPrf word1 sweep",
                              req=f"P {pk.hex()} {sk.hex()} {h} {idx} {bal} {d} {c}",
                              expect=prf(pk, sk, h, idx, bal, d, c).hex()))
    # C. chain-step address: every node_height 0..255, chain 0..31 and hash index 0..14 in rotation.
    for h in range(256):
        idx = M64 - h if h % 2 else h << 48
        c, j = h % 32, h % 15
        pk = SEEDS[h % 4]
        m = stream(f"tvs-f-{h}", 16)
        cases.append(dict(file="f", id=f"f-height-{h:03d}", category="adrs", op="wots_c_f",
                          input=dict(pk_seed=pk.hex(), node_height=h, node_index=str(idx), chain_index=c, hash_index=j, msg=m.hex()),
                          purpose="WotsCHash node_height sweep",
                          req=f"F {pk.hex()} {h} {idx} {c} {j} {m.hex()}", expect=f(pk, h, idx, c, j, m).hex()))
    # D. H_grind: counters across the 16-bit range and heights.
    for k, ctr in enumerate([0, 1, 2, 255, 256, 257, 4095, 4096, 32767, 32768, 32769, 65279, 65280, 65534, 65535, 0x1234]):
        h, idx = (k * 17) % 256, (k * 0x0123456789ABCDEF) & M64
        pk = SEEDS[k % 4]
        dg = stream(f"tvs-grind-{k}", 32)
        cases.append(dict(file="main", id=f"hgrind-ctr-{ctr:05d}", category="h_grind", op="h_grind",
                          input=dict(pk_seed=pk.hex(), node_height=h, node_index=str(idx), digest=dg.hex(), counter=ctr),
                          purpose=f"H_grind with counter {ctr} (SHRINCS.md layout, 8 zero bytes before the counter)",
                          req=f"G {pk.hex()} {h} {idx} {dg.hex()} {ctr}", expect=h_grind(pk, h, idx, dg, ctr).hex()))
    # E. WOTS+C keygen + sign + verify on 40 deterministic parameter sets, and a tampered-counter check.
    for k in range(40):
        r = stream(f"tvs-wots-{k}", 64)
        sk, pk, dg = r[:16], r[16:32], r[32:64]
        h = [0, 1, 7, 8, 63, 64, 127, 128, 254, 255][k % 10]
        idx = [0, 1, 0xFF, 0x100, 0xFFFFFFFF, 0x100000000, (1 << 63) - 1, 1 << 63, M64 - 1, M64][(k * 3) % 10]
        bal, depth = k % 2, [0, 1, 12, 64, 65, 128, 255, 32][k % 8]
        pub, sig = wots_keygen_sign(sk, pk, dg, h, idx, bal, depth)
        cases.append(dict(file="main", id=f"wots-c-sign-{k:02d}", category="wots_c", op="wots_c_keygen_sign",
                          input=dict(sk_seed=sk.hex(), pk_seed=pk.hex(), message_digest=dg.hex(), node_height=h,
                                     node_index=str(idx), tree_balanced=bool(bal), tree_depth=depth),
                          purpose="WOTS+C public key and deterministic signature (first counter whose digits sum to 240)",
                          req=f"S {sk.hex()} {pk.hex()} {dg.hex()} {h} {idx} {bal} {depth}",
                          expect=f"{pub.hex()} {sig.hex()}" if sig else "SIGN_FAILED"))
        if k < 20 and sig:
            ctr = int.from_bytes(sig[:2], "big")
            bad = ((ctr + 1) & 0xFFFF).to_bytes(2, "big") + sig[2:]
            res = wots_pk_from_sig(pk, bad, dg, h, idx)
            cases.append(dict(file="main", id=f"wots-c-verify-ctr-plus1-{k:02d}", category="wots_c", op="wots_c_pubkey_from_sig",
                              input=dict(pk_seed=pk.hex(), signature=bad.hex(), message_digest=dg.hex(), node_height=h, node_index=str(idx)),
                              purpose="the spec-valid signature of wots-c-sign-%02d with its counter incremented by one" % k,
                              req=f"V {pk.hex()} {bad.hex()} {dg.hex()} {h} {idx}",
                              expect=res.hex() if res else "REJECT"))
    return cases


def main():
    cmd, d = sys.argv[1], sys.argv[2]
    if cmd == "requests":
        cases = build()
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "requests.txt"), "w", newline="\n") as fh:
            fh.writelines(c["req"] + "\n" for c in cases)
        with open(os.path.join(d, "cases.json"), "w") as fh:
            json.dump(cases, fh)
        print(len(cases), "requests")
        return
    cases = json.load(open(os.path.join(d, "cases.json")))
    lanes = {}
    for a in sys.argv[3:]:
        name, path = a.split("=", 1)
        lanes[name] = [l.rstrip("\n") for l in open(path)]
        assert len(lanes[name]) == len(cases), (name, len(lanes[name]), len(cases))
    files = {"main": [], "thash": [], "prf": [], "f": []}
    for i, c in enumerate(cases):
        obs = {name: ("agree" if rows[i] == c["expect"] else "differ") for name, rows in lanes.items()}
        exp = c["expect"]
        if c["op"] == "wots_c_keygen_sign" and exp != "SIGN_FAILED":
            p, s = exp.split()
            expected = dict(public_key=p, signature=s)
        elif exp in ("REJECT", "SIGN_FAILED"):
            expected = dict(result=exp.lower())
        else:
            expected = dict(output=exp)
        row = dict(format=FMT, id=f"{TVS}/{c['id']}", category=c["category"], op=c["op"], input=c["input"],
                   expected=expected, observed=obs, purpose=c["purpose"])
        files[c["file"]].append(json.dumps(row, sort_keys=True, separators=(",", ":")))
    for key, name in (("main", "vectors.jsonl"), ("thash", "vectors-sweep-thash.jsonl"), ("prf", "vectors-sweep-prf.jsonl"), ("f", "vectors-sweep-f.jsonl")):
        with open(os.path.join(d, name), "w", newline="\n") as fh:
            fh.write("\n".join(files[key]) + "\n")
    tally = {}
    for name, rows in lanes.items():
        tally[name] = sum(1 for i, c in enumerate(cases) if rows[i] == c["expect"])
    print(len(cases), "vectors; agreement per lane:", tally)


if __name__ == "__main__":
    main()
