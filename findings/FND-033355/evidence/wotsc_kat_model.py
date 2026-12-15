#!/usr/bin/env python3
# Throwaway analysis script (protocol A7). Written from scratch by Claude for lease LSE-039868.
# Standard library only, no network. It reads known-answer files as DATA (paths given as
# arguments) and imports or executes nothing from any upstream repository.
#
# A small model of the WOTS+C slice (tweakable hashes, H_grind, chains, grinding, signing,
# public-key recovery) written from the pinned specification text, with switches that plant
# one deliberate mistake at a time ("mutants") at the places that handle the 2-byte counter.
#
# usage: python3 -I wotsc_kat_model.py <label>=<kat-path>:<pad> [<label>=<kat-path>:<pad> ...]

import hashlib
import sys

N = 16
CHAIN_BITS = 4
CHAIN_COUNT = 32
CHAIN_MAX = 15
CONSTANT_SUM = 240
SF_HASH, SF_PK, SF_PRF, SF_GRIND = 16, 17, 21, 22


def be(x, n):
    return x.to_bytes(n, "big")


def pack(height, index, address_type, word1, word2, word3):
    return be(height, 1) + be(index, 8) + be(address_type, 1) + be(word1, 4) + be(word2, 4) + be(word3, 4)


def thash(pk_seed, adrs, message):
    return hashlib.sha256(pk_seed + bytes(48) + adrs + message).digest()[:N]


def base_2b(x, b, out_len):
    # General form, as in the specification text.
    out = [0] * out_len
    j = 0
    bits = 0
    total = 0
    for o in range(out_len):
        need = b - bits if b > bits else 0
        for _ in range((need + 7) // 8):
            total = (total << 8) + (x[j] if j < len(x) else 0)
            j += 1
            bits += 8
        bits -= b
        out[o] = total >> bits
        total %= 1 << bits
    return out


class Model:
    """pad: number of zero bytes between digest and counter in the H_grind preimage.
    Mutation switches (default = faithful):
      hg:      'ok' | 'hi0' (high counter byte stored as 0) | 'le' (bytes swapped)
               | 'one' (one counter byte only) | 'three' (three counter bytes, big-endian)
      sign:    'ok' | 'hi0' (signature[0] = 0) | 'le'
      recover: 'ok' | 'lo' (counter = signature[1]) | 'hi' (counter = signature[0]) | 'le'
      bound:   number of counters the grinding loop tries (65536 faithful)
      md8:     True = map_digest keeps only the low 8 bits of its counter argument
    """

    def __init__(self, pad, hg="ok", sign="ok", recover="ok", bound=65536, md8=False):
        self.pad = pad
        self.hg = hg
        self.sign_mode = sign
        self.recover = recover
        self.bound = bound
        self.md8 = md8

    def F(self, pk_seed, height, index, chain_index, hash_index, m):
        return thash(pk_seed, pack(height, index, SF_HASH, 0, chain_index, hash_index), m)

    def PRF(self, pk_seed, sk_seed, height, index, balanced, depth, chain_index):
        word1 = (int(balanced) << 24) + (depth << 16)
        return thash(pk_seed, pack(height, index, SF_PRF, word1, chain_index, 0), sk_seed)

    def T_sf(self, pk_seed, height, index, m):
        return thash(pk_seed, pack(height, index, SF_PK, 0, 0, 0), m)

    def H_grind(self, pk_seed, height, index, digest, counter):
        hi, lo = (counter >> 8) & 0xFF, counter & 0xFF
        if self.hg == "ok":
            tail = bytes([hi, lo])
        elif self.hg == "hi0":
            tail = bytes([0, lo])
        elif self.hg == "le":
            tail = bytes([lo, hi])
        elif self.hg == "one":
            tail = bytes([lo])
        elif self.hg == "three":
            tail = bytes([0, hi, lo])
        else:
            raise ValueError(self.hg)
        adrs = pack(height, index, SF_GRIND, 0, 0, 0)
        pre = pk_seed + bytes(48) + adrs[:10] + digest + bytes(self.pad) + tail
        return hashlib.sha256(pre).digest()[:N]

    def map_digest(self, pk_seed, digest, height, index, counter):
        if self.md8:
            counter &= 0xFF
        indexes = base_2b(self.H_grind(pk_seed, height, index, digest, counter), CHAIN_BITS, CHAIN_COUNT)
        return indexes if sum(indexes) == CONSTANT_SUM else None

    def grind(self, pk_seed, digest, height, index):
        for i in range(self.bound):
            indexes = self.map_digest(pk_seed, digest, height, index, i)
            if indexes is not None:
                return (i, indexes)
        return None

    def chain_iter(self, node, start, stop, pk_seed, height, index, chain_index):
        for j in range(start, stop):
            node = self.F(pk_seed, height, index, chain_index, j, node)
        return node

    def pubkey_gen(self, sk_seed, pk_seed, height, index, balanced, depth):
        tips = b""
        for i in range(CHAIN_COUNT):
            sk = self.PRF(pk_seed, sk_seed, height, index, balanced, depth, i)
            tips += self.chain_iter(sk, 0, CHAIN_MAX, pk_seed, height, index, i)
        return self.T_sf(pk_seed, height, index, tips)

    def sign(self, digest, sk_seed, pk_seed, height, index, balanced, depth):
        grinded = self.grind(pk_seed, digest, height, index)
        if grinded is None:
            return None
        counter, indexes = grinded
        hi, lo = (counter >> 8) & 0xFF, counter & 0xFF
        if self.sign_mode == "ok":
            out = bytes([hi, lo])
        elif self.sign_mode == "hi0":
            out = bytes([0, lo])
        elif self.sign_mode == "le":
            out = bytes([lo, hi])
        else:
            raise ValueError(self.sign_mode)
        for i in range(CHAIN_COUNT):
            sk = self.PRF(pk_seed, sk_seed, height, index, balanced, depth, i)
            out += self.chain_iter(sk, 0, indexes[i], pk_seed, height, index, i)
        return out

    def pubkey_from_sig(self, signature, digest, pk_seed, height, index):
        if self.recover == "ok":
            counter = (signature[0] << 8) + signature[1]
        elif self.recover == "lo":
            counter = signature[1]
        elif self.recover == "hi":
            counter = signature[0]
        elif self.recover == "le":
            counter = (signature[1] << 8) + signature[0]
        else:
            raise ValueError(self.recover)
        indexes = self.map_digest(pk_seed, digest, height, index, counter)
        if indexes is None:
            return None
        tips = b""
        for i in range(CHAIN_COUNT):
            start = signature[2 + i * N: 2 + (i + 1) * N]
            tips += self.chain_iter(start, indexes[i], CHAIN_MAX, pk_seed, height, index, i)
        return self.T_sf(pk_seed, height, index, tips)


# ---------- reading a known-answer file (data only) ----------

def read_kat(path):
    cases = []
    current = None
    with open(path, "r", encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            line = raw.rstrip("\n")
            if not line.strip():
                current = None
                continue
            if line.startswith("#"):
                continue
            name, sep, value = line.partition(" = ")
            if not sep:
                raise ValueError("line %d of %s has another shape" % (number, path))
            if current is None:
                current = {"_line": number, "_fields": []}
                cases.append(current)
            current[name] = value
            current["_fields"].append(name)
    return cases


def hx(c, name):
    return bytes.fromhex(c[name])


def show_list(values):
    return " ".join(str(v) for v in values)


def show_bytes(value):
    return "none" if value is None else value.hex()


def evaluate(m, c):
    """Return the model's output for one case, in the file's own notation."""
    f = c["function"]
    if f == "base_2b":
        return show_list(base_2b(hx(c, "x"), int(c["b"]), int(c["outlen"])))
    if f == "F":
        return m.F(hx(c, "pk_seed"), int(c["height"]), int(c["index"]), int(c["chain_index"]),
                   int(c["hash_index"]), hx(c, "M_1")).hex()
    if f == "PRF":
        return m.PRF(hx(c, "pk_seed"), hx(c, "sk_seed"), int(c["height"]), int(c["index"]),
                     int(c["tree_balanced"]), int(c["tree_depth"]), int(c["chain_index"])).hex()
    if f == "T_sf":
        return m.T_sf(hx(c, "pk_seed"), int(c["height"]), int(c["index"]), hx(c, "M_l")).hex()
    if f == "H_grind":
        return m.H_grind(hx(c, "pk_seed"), int(c["height"]), int(c["index"]), hx(c, "digest"),
                         int(c["counter"])).hex()
    if f == "wots_c_chain_iter":
        return m.chain_iter(hx(c, "node"), int(c["start"]), int(c["stop"]), hx(c, "pk_seed"),
                            int(c["node_height"]), int(c["node_index"]), int(c["chain_index"])).hex()
    if f == "wots_c_grind_to_constant_sum":
        r = m.grind(hx(c, "pk_seed"), hx(c, "message_digest"), int(c["node_height"]), int(c["node_index"]))
        return "none" if r is None else "%d : %s" % (r[0], show_list(r[1]))
    if f == "wots_c_map_digest":
        r = m.map_digest(hx(c, "pk_seed"), hx(c, "message_digest"), int(c["node_height"]),
                         int(c["node_index"]), int(c["counter"]))
        return "none" if r is None else show_list(r)
    if f == "wots_c_pubkey_gen":
        return m.pubkey_gen(hx(c, "sk_seed"), hx(c, "pk_seed"), int(c["node_height"]), int(c["node_index"]),
                            int(c["tree_balanced"]), int(c["tree_depth"])).hex()
    if f == "wots_c_sign":
        return show_bytes(m.sign(hx(c, "message_digest"), hx(c, "sk_seed"), hx(c, "pk_seed"),
                                 int(c["node_height"]), int(c["node_index"]),
                                 int(c["tree_balanced"]), int(c["tree_depth"])))
    if f == "wots_c_pubkey_from_sig":
        return show_bytes(m.pubkey_from_sig(hx(c, "signature"), hx(c, "message_digest"), hx(c, "pk_seed"),
                                            int(c["node_height"]), int(c["node_index"])))
    raise ValueError("unknown function %r at line %d" % (f, c["_line"]))


def failures(m, cases):
    bad = []
    for number, c in enumerate(cases, 1):
        if evaluate(m, c) != c["output"]:
            bad.append((number, c["_line"], c["function"]))
    return bad


def leaf_of(c):
    for key in ("height", "node_height"):
        if key in c:
            return c[key]
    return "-"


def counters_in(cases):
    """Every counter a case carries: as an argument, as a grinding result, or in a signature's first two bytes."""
    rows = []
    for number, c in enumerate(cases, 1):
        f = c["function"]
        if f in ("H_grind", "wots_c_map_digest"):
            rows.append((number, c["_line"], f, leaf_of(c), "argument", int(c["counter"]), c["output"] == "none"))
        elif f == "wots_c_grind_to_constant_sum" and c["output"] != "none":
            rows.append((number, c["_line"], f, leaf_of(c), "result", int(c["output"].split(" : ")[0]), False))
        elif f == "wots_c_sign" and c["output"] != "none":
            rows.append((number, c["_line"], f, leaf_of(c), "output[0:2]", int(c["output"][:4], 16), False))
        elif f == "wots_c_pubkey_from_sig":
            rows.append((number, c["_line"], f, leaf_of(c), "signature[0:2]", int(c["signature"][:4], 16),
                         c["output"] == "none"))
    return rows


MUTANTS = [
    ("M0 faithful model", {}),
    ("M1 H_grind stores 0 as the high counter byte", {"hg": "hi0"}),
    ("M2 H_grind stores the counter low byte first", {"hg": "le"}),
    ("M3 H_grind hashes one counter byte", {"hg": "one"}),
    ("M4 H_grind hashes three counter bytes", {"hg": "three"}),
    ("M5 sign writes 0 to signature[0]", {"sign": "hi0"}),
    ("M6 sign writes the counter low byte first", {"sign": "le"}),
    ("M7 recovery reads the counter from signature[1] only", {"recover": "lo"}),
    ("M8 recovery reads the counter from signature[0] only", {"recover": "hi"}),
    ("M9 recovery reads the counter low byte first", {"recover": "le"}),
    ("M10 grinding loop stops after 256 counters", {"bound": 256}),
    ("M11 map_digest keeps the low 8 bits of the counter", {"md8": True}),
    ("M12 M5+M7 together (one-byte counter after a zero byte)", {"sign": "hi0", "recover": "lo"}),
    ("M13 M5+M7+M10+M11 together", {"sign": "hi0", "recover": "lo", "bound": 256, "md8": True}),
]


def main(argv):
    files = []
    for arg in argv:
        label, _, rest = arg.partition("=")
        path, _, pad = rest.rpartition(":")
        files.append((label, path, int(pad), read_kat(path)))

    print("== files ==")
    for label, path, pad, cases in files:
        digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
        names = {}
        for c in cases:
            names[c["function"]] = names.get(c["function"], 0) + 1
        print("%s: %d cases, pad %d, sha256 %s" % (label, len(cases), pad, digest))
        print("   " + ", ".join("%s x%d" % kv for kv in names.items()))

    print("\n== faithful model against each file, at both paddings ==")
    for label, path, pad, cases in files:
        for p in (4, 8):
            bad = failures(Model(p), cases)
            print("%s with pad %d: %d of %d agree; disagree: %s" % (
                label, p, len(cases) - len(bad), len(cases),
                ", ".join("#%d %s (line %d)" % (n, f, ln) for n, ln, f in bad) or "none"))

    print("\n== every counter carried by a case ==")
    for label, path, pad, cases in files:
        print(label)
        for number, line, f, leaf, where, counter, rejected in counters_in(cases):
            print("   #%-2d line %-3d %-29s height %-3s %-15s counter %5d = 0x%04x  high byte %3d%s" % (
                number, line, f, leaf, where, counter, counter, counter >> 8, "  (expects none)" if rejected else ""))

    print("\n== mutants: cases of each file that catch the planted mistake ==")
    for name, switches in MUTANTS:
        print(name)
        for label, path, pad, cases in files:
            bad = failures(Model(pad, **switches), cases)
            print("   %s: %s" % (label, ("caught by %d: " % len(bad)) + ", ".join(
                "#%d %s (line %d)" % (n, f, ln) for n, ln, f in bad) if bad else "NOT caught (all %d cases pass)" % len(cases)))


if __name__ == "__main__":
    main(sys.argv[1:])
