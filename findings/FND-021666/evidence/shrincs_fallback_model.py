#!/usr/bin/env python3
# Provenance: written by claude-fable-5-2 (the finder) from the pinned Go source; read line by line
# against that source and re-run in a no-network python:3.12-slim container by claude-opus-5-5.
# No repository code is imported or executed.
"""Own clean model (standard library only) of hashsig's SHRINCS stateless path:
deriveMaterial, unbalanced-XMSS root, SPHINCS+ (W+C P+FP: PRFmsgR/Hmsg grinding,
HashToSubset, left-filled PORS+FP tree, OctopusMixed, balanced XMSS hypertree
with WOTS+C) and the composite-root check.  Written from reading the Go sources
at commit da711b11; no repository code is imported or executed.

Step 1  byte-exact check against the repository KATs, read as data from
        <pin checkout>/test-vectors/shrincs.json (path is the only argument;
        nothing from that file is copied here or printed):
        shrincs_pk (seed 0x42*32) and shrincs_stateless_roundtrip (4052 B body).
Step 2  rebuild what go/shrincs/fallback_test.go TestStatelessFallbackTransition
        tampers: the fallback signature of seed 0xFB*32 over "exhaust-test-233",
        flip Body[len/2], and verify it against (a) the message the test passes,
        "exhaust-test-0", and (b) the message that was actually signed.
"""
import hashlib
import json
import struct
import sys

sha256 = hashlib.sha256
N = 16
J4 = [struct.pack(">I", j) for j in range(256)]
T_WOTS_HASH, T_WOTS_PK, T_TREE, T_FORS_TREE, T_WOTS_PRF, T_FORS_PRF, T_WOTSC_MSG = 0, 1, 2, 3, 5, 6, 7


def adrs(layer, tree, typ, f1=0, f2=0, f3=0):
    return bytes([layer & 0xFF]) + struct.pack(">Q", tree) + bytes([typ & 0xFF]) + struct.pack(">III", f1, f2, f3)


def th(pk_seed, a, *parts):
    h = sha256(pk_seed + a)
    for p in parts:
        h.update(p)
    return h.digest()[:N]


# ---------------------------------------------------------------- WOTS+C
class WotsC:
    def __init__(self, m, w, s, r_bits=32):
        self.m, self.w, self.s = m, w, s
        self.logw = w.bit_length() - 1
        self.len1 = -(-(m * 8) // self.logw)
        self.ell = self.len1  # z = 0 in every shipped set
        self.ctr_bytes = (r_bits + 7) // 8
        self.sig_size = self.ell * N + self.ctr_bytes

    def _chain(self, pk_seed, layer, tree, kp, i, x, start, steps):
        pre = pk_seed + adrs(layer, tree, T_WOTS_HASH, kp, i, 0)[:18]
        for j in range(start, start + steps):
            x = sha256(pre + J4[j] + x).digest()[:N]
        return x

    def _secret(self, pk_seed, sk_seed, layer, tree, kp, i):
        return th(pk_seed, adrs(layer, tree, T_WOTS_PRF, kp, i, 0), sk_seed)

    def gen_pk(self, pk_seed, sk_seed, layer, tree, kp):
        ends = [self._chain(pk_seed, layer, tree, kp, i, self._secret(pk_seed, sk_seed, layer, tree, kp, i), 0, self.w - 1)
                for i in range(self.ell)]
        return th(pk_seed, adrs(layer, tree, T_WOTS_PK, kp), *ends)

    def digits(self, pk_seed, layer, tree, kp, msg, counter):
        nbytes = (self.len1 * self.logw + 7) // 8
        d = th(pk_seed, adrs(layer, tree, T_WOTSC_MSG, kp), msg, counter.to_bytes(self.ctr_bytes, "big"))[:nbytes]
        out, total, bits_left, pos = [], 0, 0, 0
        for _ in range(self.len1):
            if bits_left == 0:
                total, pos, bits_left = d[pos], pos + 1, 8
            bits_left -= self.logw
            out.append((total >> bits_left) & (self.w - 1))
        return out

    def sign(self, pk_seed, sk_seed, layer, tree, kp, msg):
        c = 0
        while True:
            dg = self.digits(pk_seed, layer, tree, kp, msg, c)
            if sum(dg) == self.s:
                break
            c += 1
        body = b"".join(self._chain(pk_seed, layer, tree, kp, i, self._secret(pk_seed, sk_seed, layer, tree, kp, i), 0, dg[i])
                        for i in range(self.ell))
        return body + c.to_bytes(self.ctr_bytes, "big")

    def pk_from_sig(self, pk_seed, layer, tree, kp, msg, sig):
        c = int.from_bytes(sig[self.ell * N:], "big")
        dg = self.digits(pk_seed, layer, tree, kp, msg, c)
        if sum(dg) != self.s:
            return None
        ends = [self._chain(pk_seed, layer, tree, kp, i, sig[i * N:(i + 1) * N], dg[i], self.w - 1 - dg[i])
                for i in range(self.ell)]
        return th(pk_seed, adrs(layer, tree, T_WOTS_PK, kp), *ends)


# ---------------------------------------------------------------- balanced XMSS + hypertree
class XMSS:
    def __init__(self, height, wots):
        self.h, self.wots = height, wots
        self.sig_size = wots.sig_size + height * N
        self._cache = {}

    def levels(self, pk_seed, sk_seed, layer, tree):
        key = (pk_seed, sk_seed, layer, tree)
        if key not in self._cache:
            lv = [[self.wots.gen_pk(pk_seed, sk_seed, layer, tree, i) for i in range(1 << self.h)]]
            for hh in range(1, self.h + 1):
                prev = lv[-1]
                lv.append([th(pk_seed, adrs(layer, tree, T_TREE, 0, hh, j), prev[2 * j], prev[2 * j + 1])
                           for j in range(len(prev) // 2)])
            self._cache[key] = lv
        return self._cache[key]

    def root(self, pk_seed, sk_seed, layer, tree):
        return self.levels(pk_seed, sk_seed, layer, tree)[-1][0]

    def sign(self, pk_seed, sk_seed, layer, tree, idx, msg):
        lv = self.levels(pk_seed, sk_seed, layer, tree)
        auth, cur = b"", idx
        for hh in range(self.h):
            auth += lv[hh][cur ^ 1]
            cur >>= 1
        return self.wots.sign(pk_seed, sk_seed, layer, tree, idx, msg) + auth

    def pk_from_sig(self, pk_seed, layer, tree, idx, msg, sig):
        wl = self.wots.sig_size
        node = self.wots.pk_from_sig(pk_seed, layer, tree, idx, msg, sig[:wl])
        if node is None:
            return None
        auth, cur = sig[wl:], idx
        for hh in range(self.h):
            sib = auth[hh * N:(hh + 1) * N]
            a = adrs(layer, tree, T_TREE, 0, hh + 1, cur >> 1)
            node = th(pk_seed, a, node, sib) if cur & 1 == 0 else th(pk_seed, a, sib, node)
            cur >>= 1
        return node


class Hypertree:
    def __init__(self, total_h, d, wots):
        self.lh, self.d = total_h // d, d
        self.x = XMSS(self.lh, wots)
        self.sig_size = d * self.x.sig_size

    def gen_pk(self, pk_seed, sk_seed):
        return self.x.root(pk_seed, sk_seed, self.d - 1, 0)

    def sign(self, pk_seed, sk_seed, msg, idx):
        mask = (1 << self.lh) - 1
        tree, leaf, cur, out = idx >> self.lh, idx & mask, msg, b""
        for layer in range(self.d):
            out += self.x.sign(pk_seed, sk_seed, layer, tree, leaf, cur)
            if layer == self.d - 1:
                break
            cur = self.x.root(pk_seed, sk_seed, layer, tree)
            leaf, tree = tree & mask, tree >> self.lh
        return out

    def pk_from_sig(self, pk_seed, msg, idx, sig):
        mask = (1 << self.lh) - 1
        tree, leaf, cur, per = idx >> self.lh, idx & mask, msg, self.x.sig_size
        for layer in range(self.d):
            cur = self.x.pk_from_sig(pk_seed, layer, tree, leaf, cur, sig[layer * per:(layer + 1) * per])
            if cur is None:
                return None
            leaf, tree = tree & mask, tree >> self.lh
        return cur


# ---------------------------------------------------------------- Octopus + PORS+FP
def octopus_mixed(leaves, h):
    cur = sorted(set(leaves), key=lambda n: (-n[0], n[1]))
    auth = []
    for level in range(h, 0, -1):
        at = [n for n in cur if n[0] == level]
        above = [n for n in cur if n[0] != level]
        parents, i = [], 0
        while i < len(at):
            pos = at[i][1]
            if i + 1 < len(at) and at[i + 1][1] == pos ^ 1:
                i += 2
            else:
                auth.append((level, pos ^ 1))
                i += 1
            parents.append((level - 1, pos // 2))
        cur = sorted(set(above + parents), key=lambda n: (-n[0], n[1]))
    return auth


class PORS:
    def __init__(self, k, a_log2, m_max):
        self.k, self.m_max = k, m_max
        self.t = k << a_log2
        self.h = (self.t - 1).bit_length()
        self.p = 1 << (self.h - 1)
        self.L = self.t - self.p
        self.x = 2 * self.L
        self.emb_size = (k + m_max) * N

    def coords(self, i):
        return (self.h, i) if i < self.x else (self.h - 1, i - self.L)

    def sk_leaf(self, pk_seed, sk_seed, tau, i):
        level, pos = self.coords(i)
        return th(pk_seed, adrs(0, tau, T_FORS_PRF, 0, self.h - level, pos), sk_seed)

    def _leaf_value(self, pk_seed, sk_seed, tau, i):
        level, pos = self.coords(i)
        return th(pk_seed, adrs(0, tau, T_FORS_TREE, 0, self.h - level, pos), self.sk_leaf(pk_seed, sk_seed, tau, i))

    def build(self, pk_seed, sk_seed, tau):
        h = self.h
        nodes = {h: [self._leaf_value(pk_seed, sk_seed, tau, i) for i in range(self.x)]}
        row = [th(pk_seed, adrs(0, tau, T_FORS_TREE, 0, 1, j), nodes[h][2 * j], nodes[h][2 * j + 1]) for j in range(self.L)]
        row += [self._leaf_value(pk_seed, sk_seed, tau, self.L + j) for j in range(self.L, self.p)]
        nodes[h - 1] = row
        for level in range(h - 2, -1, -1):
            below = nodes[level + 1]
            nodes[level] = [th(pk_seed, adrs(0, tau, T_FORS_TREE, 0, h - level, j), below[2 * j], below[2 * j + 1])
                            for j in range(1 << level)]
        return nodes

    def sign_embedded(self, pk_seed, sk_seed, tau, indices, auth):
        nodes = self.build(pk_seed, sk_seed, tau)
        out = b"".join(self.sk_leaf(pk_seed, sk_seed, tau, i) for i in indices)
        out += b"".join(nodes[lv][pos] for lv, pos in auth)
        return out + bytes(self.emb_size - len(out))

    def pk_from_sig_embedded(self, pk_seed, tau, indices, sig):
        h = self.h
        sk_vals = [sig[i * N:(i + 1) * N] for i in range(self.k)]
        auth_vals = [sig[(self.k + i) * N:(self.k + i + 1) * N] for i in range(self.m_max)]
        auth = octopus_mixed([self.coords(i) for i in indices], h)
        if len(auth) > self.m_max:
            return None
        known = [dict() for _ in range(h + 1)]
        for i, idx in enumerate(indices):
            level, pos = self.coords(idx)
            known[level][pos] = th(pk_seed, adrs(0, tau, T_FORS_TREE, 0, h - level, pos), sk_vals[i])
        for i, (lv, pos) in enumerate(auth):  # only the first len(auth) slots are ever read
            known[lv][pos] = auth_vals[i]
        for level in range(h, 0, -1):
            for pos in list(known[level]):
                if pos & 1 or (pos + 1) not in known[level]:
                    continue
                known[level - 1][pos // 2] = th(pk_seed, adrs(0, tau, T_FORS_TREE, 0, h - (level - 1), pos // 2),
                                                known[level][pos], known[level][pos + 1])
        return known[0].get(0)


def hash_to_subset(digest, tau_bits, k, index_bits, t):
    total = len(digest) * 8
    val = int.from_bytes(digest, "big")
    tau = val >> (total - tau_bits)
    out, pos = [], tau_bits
    while pos + index_bits <= total and len(out) < k:
        v = (val >> (total - pos - index_bits)) & ((1 << index_bits) - 1)
        pos += index_bits
        if v >= t or v in out:
            continue
        out.append(v)
    if len(out) < k:
        return None
    return tau, sorted(out)


# ---------------------------------------------------------------- SPHINCS+ (W+C P+FP), paper fallback set
class Sphincs:
    def __init__(self):
        self.H, self.D = 40, 5
        self.pors = PORS(11, 14, 118)
        self.ht = Hypertree(40, 5, WotsC(16, 256, 2040))
        self.sig_size = 2 * N + self.pors.emb_size + self.ht.sig_size

    def subset(self, pk_seed, r, hmsg_pk, msg):
        digest = hashlib.sha512(r + pk_seed + hmsg_pk + msg).digest()
        return hash_to_subset(digest, self.H, self.pors.k, self.pors.h, self.pors.t)

    def sign(self, pk_seed, sk_seed, sk_prf, opt, msg, hmsg_pk):
        counter = 0
        while True:
            r = sha256(sk_prf + opt + msg + struct.pack(">Q", counter)).digest()[:2 * N]
            hs = self.subset(pk_seed, r, hmsg_pk, msg)
            if hs is not None:
                tau, indices = hs
                auth = octopus_mixed([self.pors.coords(i) for i in indices], self.pors.h)
                if len(auth) <= self.pors.m_max:
                    break
            counter += 1
        body = self.pors.sign_embedded(pk_seed, sk_seed, tau, indices, auth)
        pors_root = self.pors.pk_from_sig_embedded(pk_seed, tau, indices, body)
        return r + body + self.ht.sign(pk_seed, sk_seed, pors_root, tau), counter, len(auth)

    def pk_from_sig(self, pk_seed, msg, sig, hmsg_pk):
        if len(sig) != self.sig_size:
            return None
        r, body, ht_sig = sig[:2 * N], sig[2 * N:2 * N + self.pors.emb_size], sig[2 * N + self.pors.emb_size:]
        hs = self.subset(pk_seed, r, hmsg_pk, msg)
        if hs is None:
            return None
        tau, indices = hs
        pors_root = self.pors.pk_from_sig_embedded(pk_seed, tau, indices, body)
        if pors_root is None:
            return None
        return self.ht.pk_from_sig(pk_seed, pors_root, tau, ht_sig)


# ---------------------------------------------------------------- SHRINCS wrapper (stateless path only)
def sig_hash_n(data, n):
    return sha256(data).digest()[:n]


def combined_root(a, b):
    return sha256(sha256(a + b).digest()).digest()[:N]


class Shrincs:
    def __init__(self, seed):
        self.sp = Sphincs()
        self.pk_seed = sig_hash_n(seed + b"hashsig-shrincs-pkseed", N)
        sk_stf = sig_hash_n(seed + b"hashsig-shrincs-stateful-seed", N)
        self.sk_stl = sig_hash_n(seed + b"hashsig-shrincs-stateless-seed", N)
        self.sk_prf = sig_hash_n(seed + b"hashsig-shrincs-stateless-prf", N)
        ux = WotsC(9, 16, 135)
        n = 256
        leaves = [ux.gen_pk(self.pk_seed, sk_stf, 0, 0, i) for i in range(n)]
        node = th(self.pk_seed, adrs(0, 0, T_TREE, 0, n - 1 - (n - 2), 0), leaves[n - 2], leaves[n - 1])
        for i in range(n - 3, -1, -1):
            node = th(self.pk_seed, adrs(0, 0, T_TREE, 0, n - 1 - i, 0), leaves[i], node)
        self.stf_root = node
        self.stl_root = self.sp.ht.gen_pk(self.pk_seed, self.sk_stl)
        self.root = combined_root(self.stf_root, self.stl_root)
        self.public_key = self.pk_seed + self.root

    def sign_stateless(self, msg):
        spsig, counter, m = self.sp.sign(self.pk_seed, self.sk_stl, self.sk_prf, b"", msg, self.root)
        return spsig + self.stf_root, counter, m


def verify(public_key, msg, body):
    """shrincs.go verifyWithParams -> verifyStateless (the 4052-byte arm)."""
    sp = Sphincs()
    if len(public_key) != 2 * N or len(body) != sp.sig_size + N:
        return False
    pk_seed, root = public_key[:N], public_key[N:]
    cand = sp.pk_from_sig(pk_seed, msg, body[:-N], root)
    return cand is not None and combined_root(body[-N:], cand) == root


def main(pin_dir):
    with open(pin_dir.rstrip("/") + "/test-vectors/shrincs.json") as f:
        cases = json.load(f)["cases"]
    kats = {c["kind"]: c for c in cases if c["kind"] in ("shrincs_pk", "shrincs_stateless_roundtrip")}
    assert sum(c["kind"] == "shrincs_stateless_roundtrip" for c in cases) == 1
    k = Shrincs(bytes.fromhex(kats["shrincs_pk"]["seed_hex"]))
    print("STEP 1  model vs repository KATs (seed 0x42*32)")
    ok_pk = k.public_key.hex() == kats["shrincs_pk"]["expected_pk_hex"]
    print("  public key matches shrincs_pk.expected_pk_hex           :", ok_pk)
    kat_msg = bytes.fromhex(kats["shrincs_stateless_roundtrip"]["msg_hex"])
    kat_body = bytes.fromhex(kats["shrincs_stateless_roundtrip"]["expected_body_hex"])
    body, ctr, m = k.sign_stateless(kat_msg)
    ok_body = body == kat_body
    print("  4052-byte stateless body matches expected_body_hex      :", ok_body, "(len %d, R counter %d, auth nodes %d)" % (len(body), ctr, m))
    print("  model verifier accepts the KAT body                     :", verify(k.public_key, kat_msg, kat_body))

    k = Shrincs(bytes([0xFB]) * 32)  # fallback_test.go L22: testSeed(0xFB)
    signed_msg = b"exhaust-test-233"  # i = 233 is the first Sign that falls back (q = 0..232 are stateful)
    test_msg = b"exhaust-test-0"      # fallback_test.go L93
    body, ctr, m = k.sign_stateless(signed_msg)
    off = len(body) // 2              # fallback_test.go L91: bad[len(bad)/2] ^= 0x01
    bad = bytearray(body)
    bad[off] ^= 0x01
    bad = bytes(bad)
    auth_start = 2 * N + 11 * N
    slot = (off - auth_start) // N
    print("STEP 2  TestStatelessFallbackTransition tamper check (seed 0xFB*32)")
    print("  fallback body length %d, flipped offset %d = PORS+FP auth slot %d of 118 (slots 0..%d are used, %d are padding)"
          % (len(body), off, slot, m - 1, 118 - m))
    print("  untampered sig, signed message   'exhaust-test-233' :", verify(k.public_key, signed_msg, body))
    print("  untampered sig, test's message   'exhaust-test-0'   :", verify(k.public_key, test_msg, body))
    print("  TAMPERED   sig, test's message   'exhaust-test-0'   :", verify(k.public_key, test_msg, bad), " <- what the test asserts is false")
    print("  TAMPERED   sig, signed message   'exhaust-test-233' :", verify(k.public_key, signed_msg, bad), " <- what the comment says it checks")
    print("RESULT model-matches-KATs=%s" % (ok_pk and ok_body))


if __name__ == "__main__":
    main(sys.argv[1])
