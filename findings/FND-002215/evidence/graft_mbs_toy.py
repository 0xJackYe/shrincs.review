"""Scaled-down demonstration of the stateless layer-graft message-binding attack.

Own code (protocol A7), written from scratch; it runs nothing from any repository. It mirrors the
structure of the SHRINCS R1 stateless verifier (SHRINCS.md at PIN-R1-bip, commit 4a01ad5:
slh_dsa_digest_message 2803-2818, fors_pubkey_from_sig 2723-2756, xmss_pubkey_from_sig 2041-2063,
hypertree_verify 2148-2166, slh_dsa_verify 2898-2924) with tiny parameters so that a full
collision of the node size is cheap:

  n = 3 bytes (24-bit nodes), lg_w = 4, len1 = 6, len2 = 2, d = 3 layers, h' = 2, FORS k = 6, a = 6.

As in SHRINCS, the digest bits that select the signature (k*a + tree + leaf = 36 + 4 + 2 = 42, of which
40 vary after the 2-bit filter) outnumber the node bits (24), so a plain digest collision is the more
expensive route; the script rejects any pair whose selected digest bits agree, so every reported pair
is a genuine node collision with different FORS indices, tree or leaf.

The key is generated honestly from seeds. The malicious signer:
  1. fixes arbitrary bytes for R, the FORS signature and the XMSS signatures of layers 0..d-2;
  2. keeps only messages whose top-layer keypair index (tree_index >> h'*(d-2)) equals 0;
  3. finds two such messages whose recomputed layer-(d-2) XMSS root collides (24 bits here,
     128 bits in SHRINCS);
  4. signs that common root once with the honest top-layer WOTS key at keypair 0.
The one signature then verifies for both messages under the honest public key.
"""
import hashlib
import os

N = 3
LGW = 4
W = 2 ** LGW
LEN1 = (8 * N) // LGW                 # 6
CSUM_MAX = LEN1 * (W - 1)             # 90
LEN2 = 2                              # 90 < 16^2
LEN = LEN1 + LEN2
D, HP = 3, 2
K, A = 6, 6
TREE_BITS = HP * (D - 1)


def sha(*parts: bytes) -> bytes:
    return hashlib.sha256(b"".join(parts)).digest()


def adrs(*fields) -> bytes:
    return b"".join(int(f).to_bytes(4, "big") for f in fields)


def th(pk_seed, a, data):                      # tweakable hash, truncated to N bytes
    return sha(pk_seed, a, data)[:N]


def prf(sk_seed, pk_seed, a):
    return sha(b"prf", sk_seed, pk_seed, a)[:N]


def digits(msg: bytes):
    v = int.from_bytes(msg, "big")
    ms = [(v >> (LGW * (LEN1 - 1 - i))) % W for i in range(LEN1)]
    c = CSUM_MAX - sum(ms)
    cs = [(c >> (LGW * (LEN2 - 1 - i))) % W for i in range(LEN2)]
    return ms + cs


def chain(x, start, steps, pk_seed, layer, tree, kp, i):
    for s in range(start, start + steps):
        x = th(pk_seed, adrs(layer, tree, 0, kp, i, s), x)
    return x


def wots_pk(sk_seed, pk_seed, layer, tree, kp):
    tips = [chain(prf(sk_seed, pk_seed, adrs(layer, tree, 1, kp, i)), 0, W - 1, pk_seed, layer, tree, kp, i)
            for i in range(LEN)]
    return th(pk_seed, adrs(layer, tree, 2, kp), b"".join(tips))


def wots_sign(msg, sk_seed, pk_seed, layer, tree, kp):
    return b"".join(chain(prf(sk_seed, pk_seed, adrs(layer, tree, 1, kp, i)), 0, d, pk_seed, layer, tree, kp, i)
                    for i, d in enumerate(digits(msg)))


def wots_pk_from_sig(sig, msg, pk_seed, layer, tree, kp):
    tips = [chain(sig[i * N:(i + 1) * N], d, W - 1 - d, pk_seed, layer, tree, kp, i)
            for i, d in enumerate(digits(msg))]
    return th(pk_seed, adrs(layer, tree, 2, kp), b"".join(tips))


def xmss_node(sk_seed, pk_seed, layer, tree, height, idx):
    if height == 0:
        return wots_pk(sk_seed, pk_seed, layer, tree, idx)
    l = xmss_node(sk_seed, pk_seed, layer, tree, height - 1, 2 * idx)
    r = xmss_node(sk_seed, pk_seed, layer, tree, height - 1, 2 * idx + 1)
    return th(pk_seed, adrs(layer, tree, 3, height, idx), l + r)


def xmss_sign(msg, sk_seed, pk_seed, layer, tree, kp):
    auth = b"".join(xmss_node(sk_seed, pk_seed, layer, tree, k, (kp >> k) ^ 1) for k in range(HP))
    return wots_sign(msg, sk_seed, pk_seed, layer, tree, kp) + auth


def xmss_pk_from_sig(kp, sig, msg, pk_seed, layer, tree):
    node = wots_pk_from_sig(sig[:LEN * N], msg, pk_seed, layer, tree, kp)
    auth = sig[LEN * N:]
    for k in range(HP):
        sib = auth[k * N:(k + 1) * N]
        a = adrs(layer, tree, 3, k + 1, kp >> (k + 1))
        node = th(pk_seed, a, sib + node) if (kp >> k) & 1 else th(pk_seed, a, node + sib)
    return node


XMSS_SIG = LEN * N + HP * N
FORS_SIG = K * (A + 1) * N


def fors_pk_from_sig(sig, fdig, pk_seed, tree, kp):
    roots = []
    for i in range(K):
        idx = (fdig >> (A * (K - 1 - i))) % 2 ** A
        off = i * (A + 1) * N
        t = i * 2 ** A + idx
        node = th(pk_seed, adrs(0, tree, 4, kp, 0, t), sig[off:off + N])
        for j in range(A):
            sib = sig[off + (j + 1) * N: off + (j + 2) * N]
            a = adrs(0, tree, 4, kp, j + 1, t >> (j + 1))
            node = th(pk_seed, a, sib + node) if (t >> j) & 1 else th(pk_seed, a, node + sib)
        roots.append(node)
    return th(pk_seed, adrs(0, tree, 5, kp), b"".join(roots))


def digest(R, pk_seed, root, M):
    v = int.from_bytes(sha(R, pk_seed, sha(R, pk_seed, root, M)), "big")
    fdig = v % 2 ** (K * A)
    tree = (v >> (K * A)) % 2 ** TREE_BITS
    leaf = (v >> (K * A + TREE_BITS)) % 2 ** HP
    return fdig, tree, leaf


def lower_root(R, fors_sig, lower_sigs, pk_seed, root, M, upto):
    """Recompute the hypertree from the FORS key up to the root of the layer-`upto` XMSS tree."""
    fdig, tree, leaf = digest(R, pk_seed, root, M)
    node = fors_pk_from_sig(fors_sig, fdig, pk_seed, tree, leaf)
    for j in range(upto + 1):
        node = xmss_pk_from_sig(leaf, lower_sigs[j], node, pk_seed, j, tree)
        leaf, tree = tree % 2 ** HP, tree >> HP
    return node, leaf, tree      # leaf/tree now address the layer-(upto+1) signer


def verify(M, sig, pk_seed, root):
    R, fors_sig = sig[:N], sig[N:N + FORS_SIG]
    ht = sig[N + FORS_SIG:]
    fdig, tree, leaf = digest(R, pk_seed, root, M)
    node = fors_pk_from_sig(fors_sig, fdig, pk_seed, tree, leaf)
    for j in range(D):
        node = xmss_pk_from_sig(leaf, ht[j * XMSS_SIG:(j + 1) * XMSS_SIG], node, pk_seed, j, tree)
        leaf, tree = tree % 2 ** HP, tree >> HP
    return node == root


def main():
    sk_seed, pk_seed = os.urandom(16), os.urandom(16)
    root = xmss_node(sk_seed, pk_seed, D - 1, 0, HP, 0)          # honest key generation
    print("honest sl_root:", root.hex())

    # Step 1: arbitrary, fixed bytes for everything below the top layer.
    R = os.urandom(N)
    fors_sig = os.urandom(FORS_SIG)
    lower = [os.urandom(XMSS_SIG) for _ in range(D - 1)]
    target_kp, graft = 0, D - 2

    seen, evals, trials, i, same_digest = {}, 0, 0, 0, 0
    while True:
        M = b"pay %d" % i
        i += 1
        trials += 1
        _, tree, _ = digest(R, pk_seed, root, M)
        if tree >> (HP * graft) != target_kp:                   # Step 2: filter on the top keypair index
            continue
        v, kp, top_tree = lower_root(R, fors_sig, lower, pk_seed, root, M, graft)
        assert kp == target_kp and top_tree == 0
        evals += 1
        sel = digest(R, pk_seed, root, M)
        if v in seen:                                           # Step 3: collision of the layer-(d-2) root
            if seen[v][1] == sel:                               # same selected digest bits: not a graft
                same_digest += 1
                continue
            M1, M2 = seen[v][0], M
            break
        seen[v] = (M, sel)
    print("collision after %d digest trials and %d root evaluations = 2^%.1f (rho mean 2^%.1f for %d-bit nodes);"
          " %d same-digest pairs skipped" % (trials, evals, __import__('math').log2(evals), 4 * N + 0.33, 8 * N, same_digest))
    print("selected digest bits M1:", digest(R, pk_seed, root, M1), " M2:", digest(R, pk_seed, root, M2))

    # Step 4: one honest top-layer signature on the common root.
    top = xmss_sign(v, sk_seed, pk_seed, D - 1, 0, target_kp)
    sig = R + fors_sig + b"".join(lower) + top
    print("M1 = %r verifies: %s" % (M1, verify(M1, sig, pk_seed, root)))
    print("M2 = %r verifies: %s" % (M2, verify(M2, sig, pk_seed, root)))
    print("control M3 = b'other' verifies: %s" % verify(b"other", sig, pk_seed, root))
    print("top-layer WOTS keypair used once:", target_kp)


if __name__ == "__main__":
    main()
