# FND-004916 evidence. Python standard library only. Runs no upstream code unless --r1 is given.
#
# A stateful SHRINCS signer and verifier written from SHRINCS.md at R1 (4a01ad55), with one
# parameter: the number of zero bytes hashed between the digest and the counter in H_grind.
#   pad = 8  SHRINCS.md R1, lines 1011-1012
#   pad = 4  what the shrincs-gsr scripts hash (gsr/verifiers.py L106 and L212, gsr/stateful.gsr L98)
#
# Usage:
#   python -I grind_pad_model.py
#   python -I grind_pad_model.py --results <shrincs-gsr>/gsr/results.json   (part D, data only)
#   python -I grind_pad_model.py --r1 <shrincs-bip at 4a01ad55>/impl/shrincs.py   (part E, control)
#
# The model key is my own: chain secrets come from SHA-256 of a label, and the tree is a complete
# binary tree whose leaves all sit at one depth. A verifier sees only pk_seed, the two roots and
# the signature, so how the secrets were derived does not change what it accepts.
import hashlib
import json
import sys

CTX = b"bitcoin-tx"          # the context the shrincs-gsr stage 3 to 5 scripts fix
T_HASH, T_PK, T_TREE, T_GRIND = 16, 17, 18, 22   # stateful ADRS types (SHRINCS.md R1)


def sha(b):
    return hashlib.sha256(b).digest()


def grind_input(p73, digest, ctr, pad):
    return p73 + bytes([T_GRIND]) + digest + bytes(pad) + ctr


def digits_of(p73, digest, ctr, pad):
    g = sha(grind_input(p73, digest, ctr, pad))[:16]
    return [x for b in g for x in (b >> 4, b & 15)]


def step(p73, i, j, x):
    return sha(p73 + bytes([T_HASH]) + bytes(4) + i.to_bytes(4, "big") + j.to_bytes(4, "big") + x)[:16]


def node_hash(seed, height, index, pair):
    return sha(seed + bytes(48) + bytes([height]) + index.to_bytes(8, "big") + bytes([T_TREE]) + bytes(12) + pair)[:16]


def index_size(depth):
    return (min(depth, 64) + 7) // 8


def msg_digest(seed, sl_root, sf_root, r, a9, msg, ctx):
    bound = bytes([0, len(ctx)]) + ctx + sl_root + msg
    return sha(r + seed + sha(r + seed + sf_root + a9 + bound) + a9)


class Key:
    """Complete binary tree of WOTS+C leaves, all at `depth`."""

    def __init__(self, label, depth):
        self.depth = depth
        self.h = 255 - depth
        self.seed = sha(b"FND-004916 pk_seed " + label)[:16]
        self.sl_root = sha(b"FND-004916 sl_root " + label)[:16]
        self.label = label
        level = []
        for idx in range(1 << depth):
            p73 = self.p73(idx)
            tips = b""
            for i in range(32):
                x = self.secret(idx, i)
                for j in range(15):
                    x = step(p73, i, j, x)
                tips += x
            level.append(sha(p73 + bytes([T_PK]) + bytes(12) + tips)[:16])
        self.levels = [level]
        for k in range(depth):
            prev = self.levels[-1]
            self.levels.append([node_hash(self.seed, self.h + k + 1, n, prev[2 * n] + prev[2 * n + 1])
                                for n in range(len(prev) // 2)])
        self.sf_root = self.levels[-1][0]

    def p73(self, idx):
        return self.seed + bytes(48) + bytes([self.h]) + idx.to_bytes(8, "big")

    def secret(self, idx, i):
        return sha(b"FND-004916 sk " + self.label + idx.to_bytes(8, "big") + bytes([i]))[:16]

    def sign(self, msg, idx, pad):
        a9 = bytes([self.h]) + idx.to_bytes(8, "big")
        r = sha(b"FND-004916 R " + self.label + a9 + msg)[:16]
        digest = msg_digest(self.seed, self.sl_root, self.sf_root, r, a9, msg, CTX)
        p73 = self.p73(idx)
        for c in range(1 << 16):
            ctr = c.to_bytes(2, "big")
            d = digits_of(p73, digest, ctr, pad)
            if sum(d) == 240:
                break
        else:
            raise SystemExit("no counter found")
        chains = b""
        for i in range(32):
            x = self.secret(idx, i)
            for j in range(d[i]):
                x = step(p73, i, j, x)
            chains += x
        path = b"".join(self.levels[k][(idx >> k) ^ 1] for k in range(self.depth))
        return bytes([self.h]) + r + idx.to_bytes(index_size(self.depth), "big") + ctr + chains + path


def verify(msg, sig, seed, sl_root, sf_root, pad, ctx=CTX):
    """Stateful branch of shrincs_verify (R1), with the H_grind padding as a parameter."""
    h = sig[0]
    depth = 255 - h
    if not 1 <= depth <= 255:
        return "not-stateful"
    s = index_size(depth)
    if len(sig) != 531 + s + 16 * depth:
        return "length"
    r = sig[1:17]
    idx = int.from_bytes(sig[17:17 + s], "big")
    if idx >= 1 << min(depth, 64):
        return "index"
    a9 = bytes([h]) + idx.to_bytes(8, "big")
    digest = msg_digest(seed, sl_root, sf_root, r, a9, msg, ctx)
    p73 = seed + bytes(48) + a9
    ctr = sig[17 + s:19 + s]
    d = digits_of(p73, digest, ctr, pad)
    if sum(d) != 240:
        return "sum"
    tips = b""
    for i in range(32):
        x = sig[19 + s + 16 * i:35 + s + 16 * i]
        for j in range(d[i], 15):
            x = step(p73, i, j, x)
        tips += x
    node = sha(p73 + bytes([T_PK]) + bytes(12) + tips)[:16]
    path = sig[531 + s:]
    for k in range(depth):
        sib = path[16 * k:16 * k + 16]
        pair = sib + node if (idx >> k) & 1 else node + sib
        node = node_hash(seed, h + k + 1, idx >> (k + 1), pair)
    return "accept" if node == sf_root else "root"


def tally(results):
    out = {}
    for r in results:
        out[r] = out.get(r, 0) + 1
    return " ".join("%s=%d" % kv for kv in sorted(out.items())) or "none"


def part_a():
    print("A. What the script's counter operation hashes")
    ctr = bytes([0x12, 0x34])
    # The script takes the 2 counter bytes of the signature and applies `32 LSHIFT`. Numbers in that
    # script version are little-endian byte strings and a left shift widens the value
    # (gsr/verifiers.py L38: `0 384 LSHIFT` is 48 zero bytes).
    sh32 = (int.from_bytes(ctr, "little") << 32).to_bytes(2 + 4, "little")
    sh64 = (int.from_bytes(ctr, "little") << 64).to_bytes(2 + 8, "little")
    print("  counter bytes 1234, 32 LSHIFT ->", sh32.hex(), "(%d zero bytes, then the counter)" % 4)
    print("  counter bytes 1234, 64 LSHIFT ->", sh64.hex(), "(%d zero bytes, then the counter)" % 8)
    p73 = bytes(73)
    digest = bytes(32)
    assert grind_input(p73, digest, ctr, 4) == p73 + bytes([22]) + digest + sh32
    assert grind_input(p73, digest, ctr, 8) == p73 + bytes([22]) + digest + sh64
    print("  H_grind input length: %d bytes with 4, %d bytes with 8 (SHRINCS.md R1)" %
          (len(grind_input(p73, digest, ctr, 4)), len(grind_input(p73, digest, ctr, 8))))


def part_b():
    print("B. Chance that 32 uniform 4-bit digits sum to 240")
    dist = [1]
    for _ in range(32):
        new = [0] * (len(dist) + 15)
        for i, v in enumerate(dist):
            for k in range(16):
                new[i + k] += v
        dist = new
    print("  %d / 16**32 = %.4f%%" % (dist[240], 100 * dist[240] / 16 ** 32))


def part_c():
    print("C. Model signer and verifier, context 'bitcoin-tx', 32-byte messages")
    cases = ((1, (0, 1)), (3, tuple(range(8))), (8, (0, 1, 127, 128, 255)))
    sigs = {4: [], 8: []}
    for depth, leaves in cases:
        key = Key(b"depth %d" % depth, depth)
        for idx in leaves:
            msg = sha(b"FND-004916 msg %d %d" % (depth, idx))
            for pad in (8, 4):
                sig = key.sign(msg, idx, pad)
                sigs[pad].append((key, msg, sig))
        print("  depth %d: %d leaves signed, signature %d bytes" % (depth, len(leaves), len(sig)))
    for spad in (8, 4):
        for vpad in (8, 4):
            res = [verify(m, s, k.seed, k.sl_root, k.sf_root, vpad) for k, m, s in sigs[spad]]
            print("  signer pad %d, verifier pad %d: %d signatures: %s" % (spad, vpad, len(res), tally(res)))
    return sigs


def read_varint(b, o):
    x = b[o]
    if x < 253:
        return x, o + 1
    n = {253: 2, 254: 4, 255: 8}[x]
    return int.from_bytes(b[o + 1:o + 1 + n], "little"), o + 1 + n


def first_witness(tx_hex):
    b = bytes.fromhex(tx_hex)
    assert b[4:6] == b"\x00\x01"
    o = 6
    n_in, o = read_varint(b, o)
    for _ in range(n_in):
        o += 36
        n, o = read_varint(b, o)
        o += n + 4
    n_out, o = read_varint(b, o)
    for _ in range(n_out):
        o += 8
        n, o = read_varint(b, o)
        o += n
    count, o = read_varint(b, o)
    items = []
    for _ in range(count):
        n, o = read_varint(b, o)
        items.append(b[o:o + n])
        o += n
    return items


def part_d(path):
    print("D. shrincs-gsr's own published stage 3 transactions (gsr/results.json, read as data)")
    raw = open(path, "rb").read()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    print("  results.json git blob", blob, "(expected 649b17348e4b47f132f90b4b62552c841ea8d41f)")
    rows = json.loads(raw)["rows"]
    marker = bytes([0, len(CTX)]) + CTX
    totals = {4: [], 8: []}
    for row in rows:
        if row["stage"] != "3":
            continue
        sig, msg, script = first_witness(row["tx_hex"])[:3]
        assert len(sig) == row["signature_bytes"] and len(msg) == 32
        at = script.find(marker)
        sl_root = script[at + len(marker):at + len(marker) + 16]
        # pk_seed and sf_root are 16-byte constants pushed by the script: try every pushed 16-byte
        # string for each role and keep the pair that verifies. A wrong pair cannot verify by chance.
        pushed = sorted({script[i + 1:i + 17] for i in range(len(script) - 16) if script[i] == 16})
        found = None
        for seed in pushed:
            for sf_root in pushed:
                if verify(msg, sig, seed, sl_root, sf_root, 4) == "accept":
                    found = (seed, sf_root)
        if not found:
            print("  row %s: no key constants found that verify with pad 4" % row["id"])
            totals[4].append("no-key")
            continue
        r4 = verify(msg, sig, found[0], sl_root, found[1], 4)
        r8 = verify(msg, sig, found[0], sl_root, found[1], 8)
        totals[4].append(r4)
        totals[8].append(r8)
        print("  row %s: signature %d bytes, depth %d: pad 4 -> %s, pad 8 (R1) -> %s" %
              (row["id"], len(sig), 255 - sig[0], r4, r8))
    print("  pad 4:", tally(totals[4]), "| pad 8 (R1):", tally(totals[8]))


def part_e(path, sigs):
    print("E. Control against the R1 reference implementation (optional; imports upstream impl/shrincs.py)")
    raw = open(path, "rb").read()
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    print("  impl/shrincs.py git blob", blob)
    if blob != "414ed01cf03ab909cc4c3e1e248b890a33d9b04b":
        raise SystemExit("  not the R1 reference blob; refusing to import it")
    import importlib.util
    spec = importlib.util.spec_from_file_location("r1_shrincs", path)
    ref = importlib.util.module_from_spec(spec)
    sys.modules["r1_shrincs"] = ref
    spec.loader.exec_module(ref)
    for spad in (8, 4):
        res = ["accept" if ref.shrincs_verify(m, s, CTX, k.seed + k.sl_root + k.sf_root) else "reject"
               for k, m, s in sigs[spad]]
        print("  model signatures made with pad %d, R1 shrincs_verify: %s" % (spad, tally(res)))
    seed = sha(b"FND-004916 r1 seed a") + sha(b"FND-004916 r1 seed b")[:16]
    mine = {8: [], 4: []}
    theirs = []
    sizes = set()
    for shape, depth, ctrs in ((1, 3, range(8)), (1, 8, (0, 255)), (0, 12, range(13))):
        sk, pk = ref.shrincs_keygen(seed, bytes([shape, depth]))
        for c in ctrs:
            msg = sha(b"FND-004916 r1 msg %d %d %d" % (shape, depth, c))
            sig = ref.shrincs_sign(msg, CTX, sk, c, None)
            theirs.append("accept" if ref.shrincs_verify(msg, sig, CTX, pk) else "reject")
            sizes.add(len(sig))
            for pad in (8, 4):
                mine[pad].append(verify(msg, sig, pk[:16], pk[16:32], pk[32:48], pad))
    print("  R1 reference signatures (balanced depth 3 and 8, unbalanced depth 12): %d, sizes %d to %d bytes" %
          (len(theirs), min(sizes), max(sizes)))
    print("    R1 shrincs_verify:", tally(theirs))
    print("    model verifier pad 8:", tally(mine[8]))
    print("    model verifier pad 4:", tally(mine[4]))


def main(argv):
    opts = dict(zip(argv[0::2], argv[1::2]))
    part_a()
    part_b()
    sigs = part_c()
    if "--results" in opts:
        part_d(opts["--results"])
    if "--r1" in opts:
        part_e(opts["--r1"], sigs)


if __name__ == "__main__":
    main(sys.argv[1:])
