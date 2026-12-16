#!/usr/bin/env python3
"""Clean-room verifier for MIS-001017 (GRV-036412 / GRV-032811 gap).

Unchecked SHRINCS secret-key import in SatoshiPortal/bdk-hashcover @
30a15c6995f0318682f0fbda78baf60ad2d5305c (PIN-EXT-ext-bdk-hashcover),
against the normative SHRINCS BIP requirement (SHRINCS/bips @
7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de, PIN-R4-bip, bip-XXXX.md L2961-2963):

  "A secret key used for signing MUST equal the output of `shrincs_keygen`
   for the seed `sk_seed + sk_prf + pk_seed` and the `sf_structure` it
   contains.
   Implementations MUST ensure that a secret key is not modified,
   accidentally or maliciously, between key-generation and signing.
   In particular, an implementation that imports a secret key MUST check
   that it equals the output of `shrincs_keygen` for that seed and
   `sf_structure`."

Self-contained, pure Python 3 stdlib. Line-for-line transcription of:

  crates/shrincs/src/lib.rs (blob 1a254b48903249262a0626039f0dc5ef31979941)
    Structure::from_bytes L169-175 (accepts unbalanced depth 0),
    Structure::capacity L203-212 (the crate's "max signatures"; unbalanced(0)
    -> Some(0)), Structure::leaf_count L216-222 (unbalanced(0) -> Some(1)),
    Structure::leaf_position L227-250 (depth 0 -> None),
    SecretKey::from_bytes L440-443 (validates ONLY the 2-byte structure
    encoding; doc at L436-439: "The embedded roots are trusted, not
    recomputed"), SecretKey::public_key L451-456 (pk = sk[32:64] ||
    sk[66:82]; sf_structure bytes 64..66 are NOT part of the public key),
    keygen_with_limit L506-538 (rejects depth 0 at L511-514),
    sign_with_limit L565-634 (rejects depth 0 at L582-585 on BOTH paths;
    reserve-then-sign order comes from the wallet layer), verify L640-683.
  crates/shrincs/src/hash.rs (blob 12023b83558dad81d2de04f46b3ab829cfb35bd2)
    Adrs::wots_c_prf L77-80: word1 = (balanced << 24) + (depth << 16), so
    (balanced, depth) is bound into every WOTS+C chain secret;
    Hasher::h_grind L147-154 pads with [0u8; 8] (L151); h_msg_sf L188-212;
    prf_msg_sf L255-275 (HMAC key sk_prf || 0xFF*48).
  crates/shrincs/src/wots.rs (blob 3b0d213eefd015cb38d0e433f6d4969aacf0a25b)
    WOTS+C: 32 chains, constant sum 240, grind L148-158, sig = 2 + 512 bytes.
  crates/shrincs/src/fxmss.rs (blob 70de6a3649260fe929f92c6db19471be0de6dc6c)
    fxmss_node L17-56, fxmss_sign L61-101, fxmss_pubkey_from_sig L105-129.
  crates/shrincs/src/stateless.rs (blob 54200a8982b0dfc4144072e2091a06c1ded0d79d)
    SLH-DSA SPHX set: n=5 layers, XMSS height 9, FORS 10 x 2**13.
  src/shrincs/signer.rs (blob ddd13dd77816c4d6c32c3c3f2e3673d2ff87fc94)
    ShrincsSigner::stateless L63-70, ::new L80-87 (NO keygen check on import),
    ::generate L93-102 (the only keygen caller in the wallet crate),
    ::sign_message L168-199: reserve (L184-186) BEFORE sign_with_limit
    (L190-197), then return.
  src/shrincs/state.rs (blob 783e56d97bda13495722319a70db2b6bd71c3b44)
    KeyState::after L44-49, ::usable_counter L65-70, StateStore trait
    L74-118 (register takes ONLY &PublicKey, L81), MemoryStateStore::reserve
    L197-211 (unknown key -> None; unusable counter -> persists Exhausted),
    FileStateStore::reserve L392-412, format_record L454-463 (record keyed
    solely by sha256(public_key); no sf_structure, no root verification).
  src/shrincs/mod.rs (blob e8a2f39d5970e853f9fe0af1c01571abc32d5450)
    seed_from_xprv L242-254, counter_of L262-297.
  src/p2mr/mod.rs (blob c96086275f1d1e0e6af53d17aea50c12005951c6)
    SHRINCS_CONTEXT = b"bitcoin/tapscript" L72, sign_matching_keys L264-325
    (existing signature re-checked L297-305; NEWLY generated signature is
    inserted into the PSBT at L307-320 WITHOUT calling verify),
    sign_shrincs L398-412 (leaf match is purely by 48-byte public key,
    L402-405), split_sig_and_sighash L423-439, check_signature L444-479
    (Shrincs branch verifies against the LEAF's public key, L470-477).

The normative Python reference bip-XXXX/impl/shrincs.py (blob
414ed01cf03ab909cc4c3e1e248b890a33d9b04b) is transcribed alongside; the
Rust crate and the reference agree byte-for-byte on every value exercised
here (cross-checked separately against the pinned reference file).

Run: python3 verify_unchecked_import.py
"""

import hashlib
import hmac as std_hmac
import os
import struct
import sys
import tempfile

# --------------------------------------------------------------------------------------
# Parameters (bip-XXXX/impl/shrincs.py L99-168; crates/shrincs/src/lib.rs L58-90)
# --------------------------------------------------------------------------------------

N = 16
FXMSS_HEIGHT = 255
BXMSS_MAX_DEPTH = 64
FXMSS_INDEX_BITS = 64
DEFAULT_MAX_LEAVES = 1 << 16  # lib.rs L82

WOTS_C_CHAIN_BITS = 4
WOTS_C_CHAIN_COUNT = 32
WOTS_C_CHAINS_SIZE = WOTS_C_CHAIN_COUNT * N          # 512
WOTS_C_CONSTANT_SUM = 240
WOTS_C_SIGNATURE_SIZE = 2 + WOTS_C_CHAINS_SIZE       # 514

WOTS_TW_CHAIN_BITS = 4
WOTS_TW_CHAIN_COUNT1 = 32
WOTS_TW_CHECKSUM_MAX = WOTS_TW_CHAIN_COUNT1 * 15    # 479
WOTS_TW_CHAIN_COUNT2 = 3
WOTS_TW_CHAIN_COUNT = WOTS_TW_CHAIN_COUNT1 + WOTS_TW_CHAIN_COUNT2  # 35
WOTS_TW_CHAINS_SIZE = WOTS_TW_CHAIN_COUNT * N       # 560

SPHX_LAYER_COUNT = 5
SPHX_XMSS_HEIGHT = 9
SPHX_FORS_HEIGHT = 13
SPHX_FORS_COUNT = 10
XMSS_LEAVES = 1 << SPHX_XMSS_HEIGHT                 # 512
FORS_LEAVES = 1 << SPHX_FORS_HEIGHT                 # 8192
FORS_DIGEST_SIZE = 17
FORS_SIGNATURE_SIZE = N * SPHX_FORS_COUNT * (SPHX_FORS_HEIGHT + 1)  # 2240
SPHX_TREE_INDEX_BITS = SPHX_XMSS_HEIGHT * (SPHX_LAYER_COUNT - 1)    # 36
SPHX_DIGEST_TREE_INDEX_SIZE = 5
SPHX_DIGEST_LEAF_INDEX_SIZE = 2
SPHX_XMSS_SIGNATURE_SIZE = WOTS_TW_CHAINS_SIZE + N * SPHX_XMSS_HEIGHT  # 704
HYPERTREE_SIGNATURE_SIZE = SPHX_LAYER_COUNT * SPHX_XMSS_SIGNATURE_SIZE  # 3520
SPHX_SIGNATURE_SIZE = N + FORS_SIGNATURE_SIZE + HYPERTREE_SIGNATURE_SIZE  # 5776

STATELESS_SIGNATURE_SIZE = 1 + SPHX_SIGNATURE_SIZE  # 5777
STATEFUL_SIGNATURE_SIZE_MIN = 1 + 16 + 1 + WOTS_C_SIGNATURE_SIZE + 16    # 548
STATEFUL_SIGNATURE_SIZE_MAX = 1 + 16 + 8 + WOTS_C_SIGNATURE_SIZE + 16 * FXMSS_HEIGHT  # 4619

assert (SPHX_SIGNATURE_SIZE, STATELESS_SIGNATURE_SIZE) == (5776, 5777)
assert (STATEFUL_SIGNATURE_SIZE_MIN, STATEFUL_SIGNATURE_SIZE_MAX) == (548, 4619)

# ADRS type flags (hash.rs L13-24)
SL_WOTS_TW_HASH, SL_WOTS_TW_PK, SL_XMSS_TREE = 0, 1, 2
SL_FORS_TREE, SL_FORS_ROOTS, SL_WOTS_TW_PRF, SL_FORS_PRF = 3, 4, 5, 6
SF_WOTS_C_HASH, SF_WOTS_C_PK, SF_FXMSS_TREE = 16, 17, 18
SF_WOTS_C_PRF, SF_WOTS_C_GRIND = 21, 22

FXMSS_SHAPE_UNBALANCED = 0
FXMSS_SHAPE_BALANCED = 1

SHRINCS_CONTEXT = b"bitcoin/tapscript"  # src/p2mr/mod.rs L72


class InvalidFxmssStructure(Exception):
    pass


class TreeTooLarge(Exception):
    pass


class ContextTooLong(Exception):
    pass


class WotsCGrindExhausted(Exception):
    pass


class AlreadyRegistered(Exception):
    pass


# --------------------------------------------------------------------------------------
# Helpers (bip-XXXX/impl/shrincs.py L16-96)
# --------------------------------------------------------------------------------------

def to_bytes(x, n):
    return x.to_bytes(n, "big")


def base_2b(x, b, out_len):
    out = [0] * out_len
    j = bits = total = 0
    for o in range(out_len):
        while bits < b:
            total = (total << 8) + (x[j] if j < len(x) else 0)
            j += 1
            bits += 8
        bits -= b
        out[o] = total >> bits
        total %= 2 ** bits
    return out


def sha256(m):
    return hashlib.sha256(m).digest()


def hmac_sha256(key, msg):
    return std_hmac.new(key, msg, hashlib.sha256).digest()


def pack(height, index, ty, w1, w2, w3):
    """22-byte ADRS: height(1) || index(8 BE) || type(1) || w1(4) || w2(4) || w3(4)."""
    return (bytes([height]) + to_bytes(index, 8) + bytes([ty])
            + to_bytes(w1, 4) + to_bytes(w2, 4) + to_bytes(w3, 4))


# --------------------------------------------------------------------------------------
# Tweaked hash functions (hash.rs L92-275; shrincs.py L398-606)
# --------------------------------------------------------------------------------------

class Hasher:
    """Hasher over one pk_seed. Rust caches the SHA-256 midstate of
    pk_seed || zeros(48); the byte stream is identical to the reference's
    sha256(pk_seed + zeros(48) + ADRS + M)."""

    def __init__(self, pk_seed):
        self.pk_seed = pk_seed
        self.prefix = pk_seed + b"\x00" * 48

    def th(self, adrs, m):
        # T_sl / T_sf / T_k / F
        return sha256(self.prefix + adrs + m)[:N]

    def h2(self, adrs, left, right):
        return sha256(self.prefix + adrs + left + right)[:N]

    def h_grind(self, adrs10, digest, counter):
        # hash.rs L147-154: adrs[..10] || digest || [0u8; 8] || counter(2 BE)
        return sha256(self.prefix + adrs10 + digest + b"\x00" * 8 + to_bytes(counter, 2))[:N]

    def prf(self, sk_seed, adrs):
        return self.th(adrs, sk_seed)


def h_msg_sl(r, pk_seed, sl_root, m):
    inner = sha256(r + pk_seed + sl_root + m)
    return sha256(r + pk_seed + inner + b"\x00" * 4)


def leaf_bytes(leaf_height, leaf_index):
    return bytes([leaf_height]) + to_bytes(leaf_index, 8)


def h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, m):
    leaf = leaf_bytes(leaf_height, leaf_index)
    inner = sha256(r + pk_seed + sf_root + leaf + m)
    return sha256(r + pk_seed + inner + leaf)


def prf_msg_sl(sk_prf, opt_rand, m):
    return hmac_sha256(sk_prf + b"\x00" * 48, opt_rand + m)[:N]


def prf_msg_sf(sk_prf, pk_seed, leaf_height, leaf_index, m):
    key = sk_prf + b"\xff" * 48
    return hmac_sha256(key, pk_seed + leaf_bytes(leaf_height, leaf_index) + m)[:N]


# --------------------------------------------------------------------------------------
# WOTS-TW (wots.rs L41-119; shrincs.py L611-823)
# --------------------------------------------------------------------------------------

def wots_tw_message_to_indexes(message):
    idx = base_2b(message, WOTS_TW_CHAIN_BITS, WOTS_TW_CHAIN_COUNT1)
    checksum = WOTS_TW_CHECKSUM_MAX - sum(idx)
    cidx = [0] * WOTS_TW_CHAIN_COUNT2
    for i in range(WOTS_TW_CHAIN_COUNT2):
        cidx[WOTS_TW_CHAIN_COUNT2 - 1 - i] = (checksum >> (WOTS_TW_CHAIN_BITS * i)) & 15
    return idx + cidx


def _tw_chain_iter(h, node, start, stop, adrs18):
    for j in range(start, stop):
        node = h.th(adrs18 + to_bytes(j, 4), node)
    return node


def wots_tw_pubkey_gen(h, sk_seed, layer, tree, keypair):
    tips = b""
    for i in range(WOTS_TW_CHAIN_COUNT):
        sk = h.prf(sk_seed, pack(layer, tree, SL_WOTS_TW_PRF, keypair, i, 0))
        tips += _tw_chain_iter(h, sk, 0, 15, pack(layer, tree, SL_WOTS_TW_HASH, keypair, i, 0)[:18])
    return h.th(pack(layer, tree, SL_WOTS_TW_PK, keypair, 0, 0), tips)


def wots_tw_sign(h, message, sk_seed, layer, tree, keypair):
    indexes = wots_tw_message_to_indexes(message)
    out = b""
    for i, index in enumerate(indexes):
        sk = h.prf(sk_seed, pack(layer, tree, SL_WOTS_TW_PRF, keypair, i, 0))
        out += _tw_chain_iter(h, sk, 0, index, pack(layer, tree, SL_WOTS_TW_HASH, keypair, i, 0)[:18])
    return out


def wots_tw_pubkey_from_sig(h, signature, message, layer, tree, keypair):
    indexes = wots_tw_message_to_indexes(message)
    tips = b""
    for i, index in enumerate(indexes):
        node = signature[i * N:(i + 1) * N]
        tips += _tw_chain_iter(h, node, index, 15, pack(layer, tree, SL_WOTS_TW_HASH, keypair, i, 0)[:18])
    return h.th(pack(layer, tree, SL_WOTS_TW_PK, keypair, 0, 0), tips)# --------------------------------------------------------------------------------------
# WOTS+C (wots.rs L121-245; shrincs.py L825-997)
# --------------------------------------------------------------------------------------

def wots_c_map_digest(h, message_digest, node_height, node_index, counter):
    adrs = pack(node_height, node_index, SF_WOTS_C_GRIND, 0, 0, 0)
    hashed = h.h_grind(adrs[:10], message_digest, counter)
    indexes = base_2b(hashed, WOTS_C_CHAIN_BITS, WOTS_C_CHAIN_COUNT)
    if sum(indexes) == WOTS_C_CONSTANT_SUM:
        return indexes
    return None


def wots_c_grind_to_constant_sum(h, message_digest, node_height, node_index):
    for counter in range(2 ** 16):
        indexes = wots_c_map_digest(h, message_digest, node_height, node_index, counter)
        if indexes is not None:
            return counter, indexes
    raise WotsCGrindExhausted()


def wots_c_prf_adrs(node_height, node_index, tree_shape, tree_depth, chain):
    # hash.rs L77-80 / shrincs.py L342-352: word1 = (shape << 24) + (depth << 16)
    return pack(node_height, node_index, SF_WOTS_C_PRF,
                (tree_shape << 24) + (tree_depth << 16), chain, 0)


def wots_c_chain_iter(h, node, start, stop, node_height, node_index, chain):
    adrs18 = pack(node_height, node_index, SF_WOTS_C_HASH, 0, chain, 0)[:18]
    for j in range(start, stop):
        node = h.th(adrs18 + to_bytes(j, 4), node)
    return node


def wots_c_pubkey_gen(h, sk_seed, node_height, node_index, tree_shape, tree_depth):
    tips = b""
    for i in range(WOTS_C_CHAIN_COUNT):
        sk = h.prf(sk_seed, wots_c_prf_adrs(node_height, node_index, tree_shape, tree_depth, i))
        tips += wots_c_chain_iter(h, sk, 0, 15, node_height, node_index, i)
    return h.th(pack(node_height, node_index, SF_WOTS_C_PK, 0, 0, 0), tips)


def wots_c_sign(h, message_digest, sk_seed, node_height, node_index, tree_shape, tree_depth):
    counter, indexes = wots_c_grind_to_constant_sum(h, message_digest, node_height, node_index)
    out = to_bytes(counter, 2)
    for i, index in enumerate(indexes):
        sk = h.prf(sk_seed, wots_c_prf_adrs(node_height, node_index, tree_shape, tree_depth, i))
        out += wots_c_chain_iter(h, sk, 0, index, node_height, node_index, i)
    return out


def wots_c_pubkey_from_sig(h, signature, message_digest, node_height, node_index):
    counter = int.from_bytes(signature[0:2], "big")
    indexes = wots_c_map_digest(h, message_digest, node_height, node_index, counter)
    if indexes is None:
        return None
    tips = b""
    for i, index in enumerate(indexes):
        node = signature[2 + i * N:2 + (i + 1) * N]
        tips += wots_c_chain_iter(h, node, index, 15, node_height, node_index, i)
    return h.th(pack(node_height, node_index, SF_WOTS_C_PK, 0, 0, 0), tips)


# --------------------------------------------------------------------------------------
# XMSS + hypertree + FORS (stateless.rs; shrincs.py L1000-1201, L1372-1683)
# --------------------------------------------------------------------------------------

def xmss_levels(h, sk_seed, layer, tree):
    """Full leaf layer then every Merkle level; identical nodes to
    xmss_leaves + merkle_root_and_path (stateless.rs L28-41)."""
    level = [wots_tw_pubkey_gen(h, sk_seed, layer, tree, i) for i in range(XMSS_LEAVES)]
    levels = [level]
    for height in range(SPHX_XMSS_HEIGHT):
        prev = levels[-1]
        cur = []
        for i in range(len(prev) // 2):
            adrs = pack(layer, tree, SL_XMSS_TREE, 0, height + 1, i)
            cur.append(h.h2(adrs, prev[2 * i], prev[2 * i + 1]))
        levels.append(cur)
    return levels


def xmss_root(h, sk_seed, layer, tree):
    return xmss_levels(h, sk_seed, layer, tree)[SPHX_XMSS_HEIGHT][0]


def xmss_sign(h, message, sk_seed, keypair, layer, tree):
    sig = wots_tw_sign(h, message, sk_seed, layer, tree, keypair)
    levels = xmss_levels(h, sk_seed, layer, tree)
    for j in range(SPHX_XMSS_HEIGHT):
        sibling_index = (keypair >> j) ^ 1
        sig += levels[j][sibling_index]
    return sig, levels[SPHX_XMSS_HEIGHT][0]


def xmss_pubkey_from_sig(h, keypair, signature, message, layer, tree):
    wots_sig = signature[0:WOTS_TW_CHAINS_SIZE]
    auth = signature[WOTS_TW_CHAINS_SIZE:SPHX_XMSS_SIGNATURE_SIZE]
    node = wots_tw_pubkey_from_sig(h, wots_sig, message, layer, tree, keypair)
    for k in range(SPHX_XMSS_HEIGHT):
        parent = pack(layer, tree, SL_XMSS_TREE, 0, k + 1, keypair >> (k + 1))
        sibling = auth[k * N:(k + 1) * N]
        if (keypair >> k) % 2 == 1:
            node = h.h2(parent, sibling, node)
        else:
            node = h.h2(parent, node, sibling)
    return node


def fors_sign(h, message_digest, sk_seed, layer, tree, keypair):
    index_set = base_2b(message_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    sig = b""
    roots = b""
    for i, index in enumerate(index_set):
        base = i * FORS_LEAVES
        tree_index = base + index
        preimage = h.prf(sk_seed, pack(layer, tree, SL_FORS_PRF, keypair, 0, tree_index))
        sig += preimage
        leaves = []
        for j in range(FORS_LEAVES):
            sk = h.prf(sk_seed, pack(layer, tree, SL_FORS_PRF, keypair, 0, base + j))
            leaves.append(h.th(pack(layer, tree, SL_FORS_TREE, keypair, 0, base + j), sk))
        # merkle_root_and_path over the tree's leaves (stateless.rs L141-156)
        level = leaves
        idx = index
        for height in range(SPHX_FORS_HEIGHT):
            sig += level[idx ^ 1]
            cur = []
            offset = base >> (height + 1)
            for p in range(0, len(level), 2):
                adrs = pack(layer, tree, SL_FORS_TREE, keypair, height + 1, offset + p // 2)
                cur.append(h.h2(adrs, level[p], level[p + 1]))
            level = cur
            idx >>= 1
        roots += level[0]
    return sig, h.th(pack(layer, tree, SL_FORS_ROOTS, keypair, 0, 0), roots)


def fors_pubkey_from_sig(h, signature, message_digest, layer, tree, keypair):
    index_set = base_2b(message_digest, SPHX_FORS_HEIGHT, SPHX_FORS_COUNT)
    roots = b""
    tree_sig_size = N * (SPHX_FORS_HEIGHT + 1)
    for i, index in enumerate(index_set):
        sig = signature[i * tree_sig_size:(i + 1) * tree_sig_size]
        tree_index = i * FORS_LEAVES + index
        node = h.th(pack(layer, tree, SL_FORS_TREE, keypair, 0, tree_index), sig[:N])
        for j in range(SPHX_FORS_HEIGHT):
            parent = pack(layer, tree, SL_FORS_TREE, keypair, j + 1, tree_index >> (j + 1))
            sibling = sig[N * (j + 1):N * (j + 2)]
            if (tree_index >> j) % 2 == 1:
                node = h.h2(parent, sibling, node)
            else:
                node = h.h2(parent, node, sibling)
        roots += node
    return h.th(pack(layer, tree, SL_FORS_ROOTS, keypair, 0, 0), roots)


def slh_dsa_digest_message(r, pk_seed, sl_root, m):
    digest = h_msg_sl(r, pk_seed, sl_root, m)
    fors_digest = digest[:FORS_DIGEST_SIZE]
    tree_index = int.from_bytes(digest[FORS_DIGEST_SIZE:FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE], "big") % (2 ** SPHX_TREE_INDEX_BITS)
    off = FORS_DIGEST_SIZE + SPHX_DIGEST_TREE_INDEX_SIZE
    leaf_index = int.from_bytes(digest[off:off + SPHX_DIGEST_LEAF_INDEX_SIZE], "big") % XMSS_LEAVES
    return fors_digest, tree_index, leaf_index


def slh_dsa_sign(h, message_parts, ctx, sk_seed, sk_prf, sl_root, opt_rand):
    m = b"\x00" + to_bytes(len(ctx), 1) + ctx + b"".join(message_parts)
    if opt_rand is None:
        opt_rand = h.pk_seed  # deterministic variant
    r = prf_msg_sl(sk_prf, opt_rand, m)
    fors_digest, tree_index, leaf_index = slh_dsa_digest_message(r, h.pk_seed, sl_root, m)
    out = r
    fors_signature, fors_pubkey = fors_sign(h, fors_digest, sk_seed, 0, tree_index, leaf_index)
    out += fors_signature
    # hypertree_sign (stateless.rs L89-103 / shrincs.py L1130-1164)
    message = fors_pubkey
    for layer in range(SPHX_LAYER_COUNT):
        layer_sig, message = xmss_sign(h, message, sk_seed, leaf_index, layer, tree_index)
        out += layer_sig
        leaf_index = tree_index % XMSS_LEAVES
        tree_index >>= SPHX_XMSS_HEIGHT
    return out


def hypertree_verify(h, message, signature, tree_index, leaf_index, sl_root):
    for layer in range(SPHX_LAYER_COUNT):
        layer_sig = signature[layer * SPHX_XMSS_SIGNATURE_SIZE:(layer + 1) * SPHX_XMSS_SIGNATURE_SIZE]
        message = xmss_pubkey_from_sig(h, leaf_index, layer_sig, message, layer, tree_index)
        leaf_index = tree_index % XMSS_LEAVES
        tree_index >>= SPHX_XMSS_HEIGHT
    return message == sl_root


def slh_dsa_verify(h, message_parts, signature, ctx, sl_root):
    if len(signature) != SPHX_SIGNATURE_SIZE or len(ctx) > 255:
        return False
    m = b"\x00" + to_bytes(len(ctx), 1) + ctx + b"".join(message_parts)
    r = signature[:N]
    fors_signature = signature[N:N + FORS_SIGNATURE_SIZE]
    hypertree_signature = signature[N + FORS_SIGNATURE_SIZE:]
    fors_digest, tree_index, leaf_index = slh_dsa_digest_message(r, h.pk_seed, sl_root, m)
    fors_pubkey = fors_pubkey_from_sig(h, fors_signature, fors_digest, 0, tree_index, leaf_index)
    return hypertree_verify(h, fors_pubkey, hypertree_signature, tree_index, leaf_index, sl_root)


# --------------------------------------------------------------------------------------
# FXMSS (fxmss.rs; shrincs.py L1204-1369)
# --------------------------------------------------------------------------------------

def fxmss_node(h, sk_seed, node_index, node_height, tree_shape, tree_depth):
    node_depth = FXMSS_HEIGHT - node_height
    if node_depth == tree_depth or (tree_shape == FXMSS_SHAPE_UNBALANCED and node_index == 1):
        return wots_c_pubkey_gen(h, sk_seed, node_height, node_index, tree_shape, tree_depth)
    lchild = fxmss_node(h, sk_seed, node_index << 1, node_height - 1, tree_shape, tree_depth)
    rchild = fxmss_node(h, sk_seed, (node_index << 1) + 1, node_height - 1, tree_shape, tree_depth)
    return h.h2(pack(node_height, node_index, SF_FXMSS_TREE, 0, 0, 0), lchild, rchild)


def fxmss_sign(h, message_digest, sk_seed, leaf_index, leaf_height, tree_shape, tree_depth):
    leaf_depth = FXMSS_HEIGHT - leaf_height
    sig = wots_c_sign(h, message_digest, sk_seed, leaf_height, leaf_index, tree_shape, tree_depth)
    for level in range(leaf_depth):
        sibling_index = (leaf_index >> level) ^ 1
        sibling_height = leaf_height + level
        sig += fxmss_node(h, sk_seed, sibling_index, sibling_height, tree_shape, tree_depth)
    return sig


def fxmss_pubkey_from_sig(h, leaf_index, leaf_height, signature, message_digest):
    leaf_depth = FXMSS_HEIGHT - leaf_height
    assert len(signature) == WOTS_C_SIGNATURE_SIZE + leaf_depth * N
    wots_sig = signature[0:WOTS_C_SIGNATURE_SIZE]
    auth = signature[WOTS_C_SIGNATURE_SIZE:]
    node = wots_c_pubkey_from_sig(h, wots_sig, message_digest, leaf_height, leaf_index)
    if node is None:
        return None
    for level in range(leaf_depth):
        ancestor_index = leaf_index >> level
        parent = pack(leaf_height + level + 1, ancestor_index >> 1, SF_FXMSS_TREE, 0, 0, 0)
        sibling = auth[level * N:(level + 1) * N]
        if ancestor_index % 2 == 0:
            node = h.h2(parent, node, sibling)
        else:
            node = h.h2(parent, sibling, node)
    return node# --------------------------------------------------------------------------------------
# Structure / PublicKey / SecretKey / keygen / sign / verify
# (crates/shrincs/src/lib.rs L127-683; shrincs.py L1686-1975)
# --------------------------------------------------------------------------------------

class Structure:
    """lib.rs L142-263."""

    def __init__(self, shape, depth):
        self.shape = shape
        self.depth = depth

    @staticmethod
    def unbalanced(depth):
        # lib.rs L150-155: "Every depth is valid", including 0.
        return Structure(FXMSS_SHAPE_UNBALANCED, depth)

    @staticmethod
    def balanced(depth):
        # lib.rs L158-166
        if depth > BXMSS_MAX_DEPTH:
            raise InvalidFxmssStructure()
        return Structure(FXMSS_SHAPE_BALANCED, depth)

    @staticmethod
    def from_bytes(b2):
        # lib.rs L169-175: shape byte then depth byte. Unbalanced depth 0 passes.
        if b2[0] == FXMSS_SHAPE_UNBALANCED:
            return Structure.unbalanced(b2[1])
        if b2[0] == FXMSS_SHAPE_BALANCED:
            return Structure.balanced(b2[1])
        raise InvalidFxmssStructure()

    def to_bytes(self):
        return bytes([self.shape, self.depth])

    def is_balanced(self):
        return self.shape == FXMSS_SHAPE_BALANCED

    def capacity(self):
        """lib.rs L203-212 (the crate's max-signatures count; None = unbounded)."""
        if self.depth == 0:
            return 0
        if self.shape == FXMSS_SHAPE_UNBALANCED:
            return self.depth + 1
        return None if self.depth >= FXMSS_INDEX_BITS else 1 << self.depth

    def leaf_count(self):
        """lib.rs L216-222. Note unbalanced(0) -> 1 (differs from capacity's 0)."""
        if self.shape == FXMSS_SHAPE_UNBALANCED:
            return self.depth + 1
        return None if self.depth >= FXMSS_INDEX_BITS else 1 << self.depth

    def leaf_position(self, state_ctr):
        """lib.rs L227-250 / shrincs.py L1744-1785."""
        if self.depth == 0:
            return None
        if self.shape == FXMSS_SHAPE_UNBALANCED:
            if state_ctr == self.depth:
                return (0, FXMSS_HEIGHT - self.depth)
            if state_ctr < self.depth:
                return (1, FXMSS_HEIGHT - 1 - state_ctr)
            return None
        if self.depth >= FXMSS_INDEX_BITS or state_ctr < (1 << self.depth):
            return (state_ctr, FXMSS_HEIGHT - self.depth)
        return None

    def signature_size(self, state_ctr):
        pos = self.leaf_position(state_ctr) if state_ctr is not None else None
        if pos is None:
            return STATELESS_SIGNATURE_SIZE
        return signature_len_from_indicator(pos[1])

    def __repr__(self):
        shape = "unbalanced" if self.shape == FXMSS_SHAPE_UNBALANCED else "balanced"
        return f"Structure.{shape}({self.depth})"

    def __eq__(self, other):
        return (isinstance(other, Structure) and self.shape == other.shape
                and self.depth == other.depth)


def leaf_index_size(leaf_depth):
    # lib.rs L266-273
    bits = min(leaf_depth, FXMSS_INDEX_BITS)
    return (bits + 7) // 8


def signature_len_from_indicator(indicator):
    # lib.rs L279-285
    if indicator == FXMSS_HEIGHT:
        return STATELESS_SIGNATURE_SIZE
    leaf_depth = FXMSS_HEIGHT - indicator
    return 1 + N + leaf_index_size(leaf_depth) + WOTS_C_SIGNATURE_SIZE + leaf_depth * N


def signature_kind(signature):
    # lib.rs L308-328
    if not signature:
        return None
    indicator = signature[0]
    if len(signature) != signature_len_from_indicator(indicator):
        return None
    if indicator == FXMSS_HEIGHT:
        return ("stateless",)
    leaf_depth = FXMSS_HEIGHT - indicator
    size = leaf_index_size(leaf_depth)
    leaf_index = int.from_bytes(signature[1 + N:1 + N + size], "big")
    if leaf_depth < FXMSS_INDEX_BITS and leaf_index >= (1 << leaf_depth):
        return None
    return ("stateful", indicator, leaf_index)


class SecretKey:
    """lib.rs L428-466. 82 bytes: sk_seed || sk_prf || pk_seed || sl_root ||
    sf_structure || sf_root."""

    def __init__(self, b82):
        assert len(b82) == 82
        self.b = bytes(b82)

    @staticmethod
    def from_bytes(b82):
        """lib.rs L440-443. Validates ONLY the 2-byte structure encoding.
        Doc (L436-439): "The embedded roots are trusted, not recomputed: a key
        with roots that do not match its seeds produces signatures that fail
        verification." NO shrincs_keygen re-derivation check exists."""
        Structure.from_bytes(bytes(b82[64:66]))
        return SecretKey(b82)

    def public_key(self):
        """lib.rs L451-456: pk = sk[32:64] || sk[66:82]. sf_structure
        (bytes 64..66) is NOT part of the public key."""
        return self.b[32:64] + self.b[66:82]

    def structure(self):
        return Structure.from_bytes(self.b[64:66])


def keygen(seed48, structure):
    """lib.rs L497-538 keygen_with_limit with DEFAULT_MAX_LEAVES.
    Returns (sk82, pk48). Rejects depth 0 (L511-514)."""
    if structure.depth == 0:
        raise InvalidFxmssStructure()
    lc = structure.leaf_count()
    if lc is None or lc > DEFAULT_MAX_LEAVES:
        raise TreeTooLarge()
    sk_seed, sk_prf, pk_seed = seed48[0:16], seed48[16:32], seed48[32:48]
    h = Hasher(pk_seed)
    sl_root = xmss_root(h, sk_seed, SPHX_LAYER_COUNT - 1, 0)
    sf_root = fxmss_node(h, sk_seed, 0, FXMSS_HEIGHT, structure.shape, structure.depth)
    sk = seed48 + sl_root + structure.to_bytes() + sf_root
    return sk, sk[32:64] + sk[66:82]


def sign_with_limit(message, ctx, sk, state_ctr, opt_rand, max_leaves=DEFAULT_MAX_LEAVES):
    """lib.rs L565-634, in the exact order of the source:
    ctx length -> depth-0 rejection (L582-585, BOTH paths) -> leaf selection
    -> stateless (L588-604) or tree-size check + stateful (L606-633)."""
    if len(ctx) > 255:
        raise ContextTooLong()
    sk_seed, sk_prf, pk_seed = sk.b[0:16], sk.b[16:32], sk.b[32:48]
    sl_root, sf_root = sk.b[48:64], sk.b[66:82]
    structure = sk.structure()
    if structure.depth == 0:
        raise InvalidFxmssStructure()
    h = Hasher(pk_seed)
    pos = structure.leaf_position(state_ctr) if state_ctr is not None else None
    if pos is None:
        # Stateless path; bound to the stateful keypair (sf_root + message).
        return bytes([FXMSS_HEIGHT]) + slh_dsa_sign(
            h, [sf_root, message], ctx, sk_seed, sk_prf, sl_root, opt_rand)
    leaf_index, leaf_height = pos
    lc = structure.leaf_count()
    if lc is None or lc > max_leaves:
        raise TreeTooLarge()
    bound = b"\x00" + to_bytes(len(ctx), 1) + ctx + sl_root + message
    r = prf_msg_sf(sk_prf, pk_seed, leaf_height, leaf_index, bound)
    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, bound)
    fxmss_sig = fxmss_sign(h, digest, sk_seed, leaf_index, leaf_height,
                           structure.shape, structure.depth)
    idx_size = leaf_index_size(FXMSS_HEIGHT - leaf_height)
    return bytes([leaf_height]) + r + to_bytes(leaf_index, idx_size) + fxmss_sig


def verify(message, signature, ctx, pk48):
    """lib.rs L640-683 / shrincs.py L1884-1975. Stateful verification
    recomputes the FXMSS root from the signature and compares it against
    the PUBLIC KEY's sf_root (pk[32:48]) — the tree structure of the signer
    is irrelevant; only the leaf position encoded in the signature is used."""
    if len(ctx) > 255:
        return False
    if len(pk48) != 48 or not signature:
        return False
    pk_seed, sl_root, sf_root = pk48[0:16], pk48[16:32], pk48[32:48]
    h = Hasher(pk_seed)
    indicator = signature[0]
    if indicator == FXMSS_HEIGHT:
        return slh_dsa_verify(h, [sf_root + message], signature[1:], ctx, sl_root)
    if not (STATEFUL_SIGNATURE_SIZE_MIN <= len(signature) <= STATEFUL_SIGNATURE_SIZE_MAX):
        return False
    leaf_height = indicator
    leaf_depth = FXMSS_HEIGHT - leaf_height
    idx_size = leaf_index_size(leaf_depth)
    r = signature[1:17]
    leaf_index = int.from_bytes(signature[17:17 + idx_size], "big")
    if leaf_depth < FXMSS_INDEX_BITS and leaf_index >= (1 << leaf_depth):
        return False
    fx = signature[17 + idx_size:]
    if len(fx) != WOTS_C_SIGNATURE_SIZE + leaf_depth * N:
        return False
    bound = b"\x00" + to_bytes(len(ctx), 1) + ctx + sl_root + message
    digest = h_msg_sf(r, pk_seed, sf_root, leaf_height, leaf_index, bound)
    root = fxmss_pubkey_from_sig(h, leaf_index, leaf_height, fx, digest)
    return root is not None and root == sf_root


# --------------------------------------------------------------------------------------
# State stores (src/shrincs/state.rs L33-493)
# --------------------------------------------------------------------------------------

def ks_after(counter, structure):
    """KeyState::after, state.rs L44-49."""
    nxt = counter + 1
    if structure.leaf_position(nxt) is not None:
        return ("next", nxt)
    return ("exhausted",)


def ks_usable(state, structure):
    """KeyState::usable_counter, state.rs L65-70."""
    if state[0] == "next" and structure.leaf_position(state[1]) is not None:
        return state[1]
    return None


def ks_resumed(current, structure, nxt):
    """KeyState::resumed, state.rs L52-62."""
    if current is None:
        cand = ("next", nxt)
    elif current[0] == "next":
        cand = ("next", max(current[1], nxt))
    else:
        return ("exhausted",)
    c = ks_usable(cand, structure)
    return ("next", c) if c is not None else ("exhausted",)


class MemoryStateStore:
    """state.rs L170-228. Keyed by the full 48-byte PublicKey; reserve uses
    the CALLER-SUPPLIED structure, never a stored one."""

    def __init__(self):
        self.states = {}

    def register(self, pk):
        # L185-191: takes ONLY the PublicKey. No sf_structure, no root check.
        if pk in self.states:
            raise AlreadyRegistered()
        self.states[pk] = ("next", 0)

    def state(self, pk):
        return self.states.get(pk)

    def reserve(self, pk, structure):
        # L197-211
        st = self.states.get(pk)
        if st is None:
            return None
        c = ks_usable(st, structure)
        if c is None:
            self.states[pk] = ("exhausted",)  # persists immediately
            return None
        self.states[pk] = ks_after(c, structure)
        return c

    def mark_exhausted(self, pk):
        self.states[pk] = ("exhausted",)

    def resume(self, pk, structure, nxt):
        st = ks_resumed(self.states.get(pk), structure, nxt)
        self.states[pk] = st
        return st


def sha256_hex(b):
    return hashlib.sha256(b).hexdigest()


class FileStateStore:
    """state.rs L286-493 model. One file per key named by the hex of
    sha256(public_key); format_record (L454-463) binds ONLY the key hash —
    no sf_structure, no root verification. reserve (L392-412) mirrors
    MemoryStateStore::reserve with a durable write."""

    def __init__(self, directory):
        self.dir = directory
        os.makedirs(directory, exist_ok=True)

    def _path(self, pk, ext):
        return os.path.join(self.dir, sha256_hex(pk) + "." + ext)

    def format_record(self, pk, state):
        # state.rs L454-463
        key_hex = sha256_hex(pk)
        if state[0] == "next":
            body = f"shrincs-state 1\nkey {key_hex}\nstate next {state[1]}\n"
        else:
            body = f"shrincs-state 1\nkey {key_hex}\nstate exhausted\n"
        return body + f"check {sha256_hex(body.encode())}\n"

    def _write(self, pk, state):
        tmp = self._path(pk, "tmp")
        path = self._path(pk, "state")
        with open(tmp, "w") as f:
            f.write(self.format_record(pk, state))
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)

    def _read(self, pk):
        if os.path.exists(self._path(pk, "exhausted")):
            return ("exhausted",)
        path = self._path(pk, "state")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            content = f.read()
        lines = content.split("\n")
        state_line = lines[2]
        if state_line == "state exhausted":
            state = ("exhausted",)
        else:
            state = ("next", int(state_line.removeprefix("state next ")))
        if content != self.format_record(pk, state):
            raise ValueError("corrupt state file")
        return state

    def register(self, pk):
        if self._read(pk) is not None:
            raise AlreadyRegistered()
        self._write(pk, ("next", 0))

    def state(self, pk):
        return self._read(pk)

    def reserve(self, pk, structure):
        # state.rs L392-412
        st = self._read(pk)
        if st is None:
            return None
        c = ks_usable(st, structure)
        if c is None:
            if st == ("exhausted",):
                return None
            self._write(pk, ("exhausted",))
            return None
        self._write(pk, ks_after(c, structure))
        return c

    def mark_exhausted(self, pk):
        with open(self._path(pk, "exhausted"), "w") as f:
            f.write("exhausted\n")
            f.flush()
            os.fsync(f.fileno())


# --------------------------------------------------------------------------------------
# ShrincsSigner (src/shrincs/signer.rs L50-200)
# --------------------------------------------------------------------------------------

class ShrincsSigner:
    def __init__(self, secret_key, store):
        # ShrincsSigner::new, signer.rs L80-87: NO keygen check on import.
        self.secret_key = secret_key
        self.public_key = secret_key.public_key()
        self.store = store
        self.max_leaves = DEFAULT_MAX_LEAVES

    @staticmethod
    def stateless(secret_key):
        # signer.rs L63-70
        return ShrincsSigner(secret_key, None)

    @staticmethod
    def generate(seed48, structure, store):
        # signer.rs L93-102: the ONLY keygen caller in the wallet crate.
        sk, pk = keygen(seed48, structure)
        store.register(pk)
        return ShrincsSigner(SecretKey.from_bytes(sk), store)

    def sign_message(self, message, ctx, trace=None):
        # signer.rs L168-199: reserve FIRST (L184-186), then sign_with_limit
        # (L190-197), then return. The store write is NOT rolled back if
        # signing later fails.
        structure = self.secret_key.structure()
        if self.store is not None:
            lc = structure.leaf_count()
            st = self.store.state(self.public_key)
            too_large = lc is None or lc > self.max_leaves
            if too_large and st is not None and ks_usable(st, structure) is not None:
                raise TreeTooLarge()
            counter = self.store.reserve(self.public_key, structure)
            if trace is not None:
                trace.append(("reserve", structure, self.public_key, counter,
                              self.store.state(self.public_key)))
        else:
            counter = None
        return sign_with_limit(message, ctx, self.secret_key, counter, None, self.max_leaves)


# --------------------------------------------------------------------------------------
# P2MR PSBT signing pipeline (src/p2mr/mod.rs L264-479)
# --------------------------------------------------------------------------------------

def p2mr_sighash_surrogate(input_index, leaf_hash, key, sighash_type):
    """Deterministic stand-in for p2mr_sighash (src/p2mr/mod.rs L170,
    bitcoin::TapSighash engine). The audited behaviors (leaf matching by
    public key, verify-on-retry, reserve-then-sign, insert-without-verify)
    do not depend on the sighash byte layout; only on it being a stable
    32-byte digest per (input, leaf, key, sighash_type)."""
    return sha256(b"p2mr-sighash/wl0020" + struct.pack(">I", input_index)
                  + leaf_hash + (key[1] if isinstance(key, tuple) else key)
                  + bytes([sighash_type]))


class PsbtInput:
    def __init__(self, leaves, sighash_type=0):
        # leaves: list of (leaf_hash, [mr_keys]); mr_key = ("shrincs", pk48)
        self.leaves = leaves
        self.sighash_type = sighash_type
        self.proprietary = {}  # (leaf_hash, key) -> signature element
        self.finalized = False


def split_sig_and_sighash(element, expected_len):
    """src/p2mr/mod.rs L423-439."""
    if len(element) == expected_len:
        return element, 0
    if len(element) == expected_len + 1:
        ty, sig = element[-1], element[:-1]
        if ty == 0:
            return None
        if ty not in (1, 2, 3):
            return None
        return sig, ty
    return None


def check_signature(key, element, sighash_fn):
    """src/p2mr/mod.rs L444-479, Shrincs branch L470-477."""
    kind, pk = key
    assert kind == "shrincs"
    if not element:
        return ("encoding",)
    expected_len = signature_len_from_indicator(element[0])
    split = split_sig_and_sighash(element, expected_len)
    if split is None:
        return ("encoding",)
    signature, sighash_type = split
    message = sighash_fn(sighash_type)
    if message is None:
        return ("encoding",)
    if not verify(message, signature, SHRINCS_CONTEXT, pk):
        return ("shrincs",)
    return ("ok", signature_kind(signature))


def sign_matching_keys(psbt_inputs, match_key, make_sig):
    """src/p2mr/mod.rs L264-325, modeled line-for-line."""
    signed = []
    for input_index, inp in enumerate(psbt_inputs):
        if inp.finalized or not inp.leaves:
            continue
        sighash_type = inp.sighash_type
        for leaf_hash, keys in inp.leaves:
            for key in keys:
                if match_key(key) is None:
                    continue
                message = p2mr_sighash_surrogate(input_index, leaf_hash, key, sighash_type)
                psbt_key = (leaf_hash, key)
                # Never sign the same message twice: keep a signature which is
                # already valid. (L297-305)
                if psbt_key in inp.proprietary:
                    existing = inp.proprietary[psbt_key]
                    res = check_signature(key, existing, lambda ty: message if ty == sighash_type else None)
                    if res[0] == "ok":
                        continue
                # NEWLY generated signature: inserted WITHOUT verify. (L307-320)
                signature, shrincs = make_sig(message)
                if sighash_type != 0:
                    signature = signature + bytes([sighash_type])
                signed.append({"input_index": input_index, "leaf_hash": leaf_hash,
                               "key": key, "shrincs": shrincs, "size": len(signature)})
                inp.proprietary[psbt_key] = signature
    return signed


def sign_shrincs(psbt_inputs, signer):
    """src/p2mr/mod.rs L398-412. Leaf match is purely by the signer's
    48-byte public key (L402-405): an imported key whose public_key() equals
    the honest key's matches the honest leaf and shares its StateStore entry."""
    target = ("shrincs", signer.public_key)
    return sign_matching_keys(
        psbt_inputs,
        lambda key: target if key == target else None,
        lambda message: (lambda sig: (sig, signature_kind(sig)))(
            signer.sign_message(message, SHRINCS_CONTEXT)),
    )# --------------------------------------------------------------------------------------
# Scenarios
# --------------------------------------------------------------------------------------

def hexs(b):
    return b.hex()


def sig_summary(sig):
    kind = signature_kind(sig)
    head = sig[:32].hex()
    tail = sig[-32:].hex()
    return (f"len={len(sig)} sha256={sha256(sig).hex()} kind={kind} "
            f"head32={head} tail32={tail}")


def honest_leaf(psbt_inputs, pk, count=1):
    leaf_hash = sha256(b"wl0020/p2mr-leaf/" + pk)
    psbt_inputs.append(PsbtInput([(leaf_hash, [("shrincs", pk)])]))
    return leaf_hash


def main():
    out = []

    def p(s=""):
        out.append(s)
        print(s)

    p("=" * 100)
    p("MIS-001017 / GRV-036412 / GRV-032811 — unchecked SHRINCS secret-key import")
    p("bdk-hashcover @ 30a15c6995f0318682f0fbda78baf60ad2d5305c  vs  "
      "SHRINCS/bips @ 7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de")
    p("Normative rule (bip-XXXX.md L2961-2963): an implementation that imports a secret "
      "key MUST check that it equals the output of shrincs_keygen for that seed and sf_structure.")
    p("=" * 100)
    p()

    # Deterministic fixtures.
    seed = (sha256(b"wl0020/mis-001017/seed")
            + sha256(b"wl0020/mis-001017/seed/2")[:16])
    assert len(seed) == 48
    message = sha256(b"wl0020/psbt-sighash/message")
    ctx = SHRINCS_CONTEXT
    p(f"seed (48B)            = {hexs(seed)}")
    p(f"message (32B sighash) = {hexs(message)}")
    p(f"ctx                   = {ctx!r}")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("SETUP: honest keygen, unbalanced(8) — 9 stateful slots, counters 0..8")
    p("-" * 100)
    honest_struct = Structure.unbalanced(8)
    sk_h_bytes, pk_h = keygen(seed, honest_struct)
    sk_h = SecretKey.from_bytes(sk_h_bytes)
    p(f"honest sf_structure bytes sk[64:66] = {hexs(sk_h_bytes[64:66])} (unbalanced, depth 8)")
    p(f"honest sk_seed   sk[0:16]   = {hexs(sk_h_bytes[0:16])}")
    p(f"honest sk_prf    sk[16:32]  = {hexs(sk_h_bytes[16:32])}")
    p(f"honest pk_seed   sk[32:48]  = {hexs(sk_h_bytes[32:48])}")
    p(f"honest sl_root   sk[48:64]  = {hexs(sk_h_bytes[48:64])}")
    p(f"honest sf_root   sk[66:82]  = {hexs(sk_h_bytes[66:82])}")
    p(f"honest PublicKey (48B)      = {hexs(pk_h)}")
    p(f"honest capacity = {honest_struct.capacity()} slots; leaf_position(0..8) = "
      + ", ".join(str(honest_struct.leaf_position(c)) for c in range(9)))
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("CONTROL: honest unbalanced(8), registered Next(0), sign + unchanged PSBT retry")
    p("-" * 100)
    store = MemoryStateStore()
    store.register(pk_h)
    p(f"after register: store state = {store.state(pk_h)}")
    signer = ShrincsSigner(sk_h, store)
    psbt = []
    leaf_hash = honest_leaf(psbt, pk_h)
    sighash_msg = p2mr_sighash_surrogate(0, leaf_hash, ("shrincs", pk_h), 0)
    p(f"PSBT sighash (surrogate for p2mr_sighash, input 0 / leaf / key) = {hexs(sighash_msg)}")
    signed1 = sign_shrincs(psbt, signer)
    sig0 = psbt[0].proprietary[(leaf_hash, ("shrincs", pk_h))]
    p(f"call 1: signed={len(signed1)} entry; counter burned=0; "
      f"leaf_position(0)={honest_struct.leaf_position(0)}; store state -> {store.state(pk_h)}")
    p(f"  sig: {sig_summary(sig0)}")
    p(f"  indicator={sig0[0]} (stateful, leaf_height 254, leaf_depth 1)")
    p(f"  verify(sighash_msg, sig0, ctx, pk_h) = {verify(sighash_msg, sig0, ctx, pk_h)}")
    signed2 = sign_shrincs(psbt, signer)
    p(f"call 2 (EXACT same unchanged PSBT): signed={len(signed2)} entries "
      f"(existing valid signature kept, L297-305); store state = {store.state(pk_h)}")
    p(f"  extra counters burned = 0; Next(1) retained. CONTROL PASS: "
      f"{signed2 == [] and store.state(pk_h) == ('next', 1) and verify(sighash_msg, sig0, ctx, pk_h)}")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("MODE A: honest unbalanced(8) @ Next(0); import sk with bytes 64..66 mutated")
    p("        to balanced(2) ([0x01, 0x02]); five sign_shrincs calls on the SAME PSBT")
    p("-" * 100)
    store_a = MemoryStateStore()
    store_a.register(pk_h)
    p(f"shared store after register(pk_honest) = {store_a.state(pk_h)} "
      f"(honest key has 9 slots 0..8, none used)")
    altered_a = bytearray(sk_h_bytes)
    altered_a[64:66] = bytes([FXMSS_SHAPE_BALANCED, 2])
    sk_a = SecretKey.from_bytes(bytes(altered_a))  # lib.rs L440-443: only structure encoding checked
    p(f"altered sk[64:66] = {hexs(bytes(altered_a[64:66]))} -> Structure.from_bytes = {sk_a.structure()}")
    p(f"altered public_key == honest public_key: {sk_a.public_key() == pk_h}  "
      f"(SecretKey::public_key ignores sf_structure; lib.rs L451-456)")
    signer_a = ShrincsSigner(sk_a, store_a)  # signer.rs L80-87: no keygen re-derivation check
    p(f"signer_a.public_key = {hexs(signer_a.public_key)} — matches the honest PSBT leaf, "
      f"so sign_shrincs (p2mr/mod.rs L402-405) signs it and reserve() hits the "
      f"SHARED StateStore entry for pk_h (state.rs L197-211 keys by PublicKey only).")
    psbt_a = []
    honest_leaf(psbt_a, pk_h)
    sighash_msg_a = p2mr_sighash_surrogate(0, leaf_hash, ("shrincs", pk_h), 0)
    balanced2 = Structure.balanced(2)
    sf_root_balanced2 = fxmss_node(Hasher(seed[32:48]), seed[0:16], 0, FXMSS_HEIGHT,
                                   FXMSS_SHAPE_BALANCED, 2)
    p(f"true balanced(2) FXMSS root for this sk_seed = {hexs(sf_root_balanced2)}")
    p(f"honest unbalanced(8) sf_root (pk[32:48])      = {hexs(pk_h[32:48])}")
    p(f"roots differ: {sf_root_balanced2 != pk_h[32:48]}")
    p()
    burned = []
    for call in range(1, 6):
        before = store_a.state(pk_h)
        signed = sign_shrincs(psbt_a, signer_a)
        after = store_a.state(pk_h)
        sig = psbt_a[0].proprietary[((leaf_hash), ("shrincs", pk_h))]
        ok = verify(sighash_msg_a, sig, ctx, pk_h)
        burned.append(call)
        counter_note = ""
        if before[0] == "next":
            pos = balanced2.leaf_position(before[1]) if before[1] < (1 << 2) else None
            counter_note = (f"reserve(pk_h, balanced(2)) burned counter {before[1]} "
                            f"(leaf {pos}); state {before} -> {after}")
        else:
            counter_note = (f"reserve(pk_h, balanced(2)): usable_counter(balanced(2)) on "
                            f"{before} -> None -> stateless fallback; state stays {after}")
        p(f"call {call}: {counter_note}")
        p(f"  signed entries this call = {len(signed)}; sig: {sig_summary(sig)}")
        if sig[0] != FXMSS_HEIGHT:
            lh = sig[0]
            idx = int.from_bytes(sig[17:18], "big")
            p(f"  stateful indicator {lh} (leaf_height), leaf_index {idx}, "
              f"leaf_depth {255 - lh}; WOTS+C chain secrets derived with "
              f"(balanced=true, depth=2) in wots_c_prf word1 (hash.rs L77-80)")
        p(f"  verify against honest pk (sf_root = unbalanced(8) root) = {ok}")
    p()
    p(f"MODE A RESULT: retries on the unchanged PSBT burned counters 0,1,2,3 of the "
      f"shared entry; each produced a stateful signature that FAILS verify because the "
      f"reconstructed root is the balanced(2) root {hexs(sf_root_balanced2)} while the "
      f"honest pk carries the unbalanced(8) sf_root {hexs(pk_h[32:48])} (check_signature "
      f"-> bdk_shrincs::verify, p2mr/mod.rs L470-477).")
    p(f"  After consuming counter 3, KeyState::after(3, balanced(2)) (state.rs L44-49): "
      f"leaf_position(4) for balanced(2) = {balanced2.leaf_position(4)} -> None -> "
      f"KeyState::Exhausted. Shared store state = {store_a.state(pk_h)}.")
    p(f"  The honest key had 9 slots (counters 0..8); counters 4,5,6,7,8 (5 slots) are "
      f"now PERMANENTLY dead — the store never resets (register fails, L185-191; "
      f"resume only raises).")
    p(f"  Call 5 fell back to a valid 5777-byte stateless signature: "
      f"verify = {verify(sighash_msg_a, psbt_a[0].proprietary[(leaf_hash, ('shrincs', pk_h))], ctx, pk_h)}")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("MODE B: honest unbalanced(8) legitimately signs 5 txs (Next(5), slots 5..8 left);")
    p("        ONE altered balanced(2) import call kills the remaining stateful slots")
    p("-" * 100)
    store_b = MemoryStateStore()
    store_b.register(pk_h)
    signer_b = ShrincsSigner(sk_h, store_b)
    for c in range(5):
        sig = signer_b.sign_message(sha256(f"wl0020/honest-tx-{c}".encode()), ctx)
        p(f"honest sign #{c + 1}: counter {c} burned, indicator {sig[0]} "
          f"(leaf {honest_struct.leaf_position(c)}), len {len(sig)}, "
          f"verify={verify(sha256(f'wl0020/honest-tx-{c}'.encode()), sig, ctx, pk_h)}, "
          f"store -> {store_b.state(pk_h)}")
    p(f"store state after 5 honest signatures: {store_b.state(pk_h)} "
      f"(4 stateful slots remain: counters 5,6,7,8)")
    altered_b = bytearray(sk_h_bytes)
    altered_b[64:66] = bytes([FXMSS_SHAPE_BALANCED, 2])
    sk_b = SecretKey.from_bytes(bytes(altered_b))
    signer_b_alt = ShrincsSigner(sk_b, store_b)
    p(f"usable_counter(Next(5), balanced(2)): leaf_position(5) for balanced(2) = "
      f"{balanced2.leaf_position(5)} -> None (state.rs L65-70)")
    psbt_b = []
    honest_leaf(psbt_b, pk_h)
    signed_b = sign_shrincs(psbt_b, signer_b_alt)
    sig_b = psbt_b[0].proprietary[(leaf_hash, ("shrincs", pk_h))]
    p(f"single altered call: signed={len(signed_b)}; reserve returned None and "
      f"IMMEDIATELY persisted KeyState::Exhausted (MemoryStateStore::reserve L205-208; "
      f"FileStateStore::reserve L392-412 writes the same transition durably)")
    p(f"  store state now: {store_b.state(pk_h)}")
    p(f"  fallback sig: {sig_summary(sig_b)}")
    sighash_msg_b = p2mr_sighash_surrogate(0, leaf_hash, ("shrincs", pk_h), 0)
    p(f"  indicator {sig_b[0]} = 255 -> stateless, len {len(sig_b)}, "
      f"verify={verify(sighash_msg_b, sig_b, ctx, pk_h)} "
      f"(identical deterministic stateless signature to Mode A call 5: "
      f"sha256 {sha256(sig_b).hex()[:16]}...)")
    sig_honest_after = signer_b.sign_message(sha256(b"wl0020/honest-tx-5"), ctx)
    p(f"subsequent honest sign #6: counter=None (store Exhausted) -> forced stateless, "
      f"len {len(sig_honest_after)}, verify={verify(sha256(b'wl0020/honest-tx-5'), sig_honest_after, ctx, pk_h)}")
    p(f"MODE B RESULT: one balanced(2) import call permanently killed the honest key's "
      f"4 remaining stateful slots (5,6,7,8) and forced every later signature onto the "
      f"5777-byte stateless path. No signature was ever needed from the stateful path; "
      f"the exhaustion came purely from usable_counter(Next(5), balanced(2)) = None.")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("MODE C: depth-0 unbalanced structure [0x00, 0x00] imported via SecretKey::from_bytes")
    p("-" * 100)
    struct_c = Structure.from_bytes(bytes([0, 0]))
    p(f"Structure::from_bytes([0x00, 0x00]) = {struct_c} -> ACCEPTED "
      f"(lib.rs L169-175: shape byte 0 -> unbalanced(depth) for EVERY depth; "
      f"unbalanced() itself has no depth check, L150-155)")
    p(f"capacity(unbalanced(0)) = {struct_c.capacity()} (lib.rs L203-206); "
      f"leaf_count(unbalanced(0)) = {struct_c.leaf_count()} (L216-222); "
      f"leaf_position(0) = {struct_c.leaf_position(0)} (L227-231)")
    sk_c_bytes = bytearray(sk_h_bytes)
    sk_c_bytes[64:66] = bytes([0, 0])
    sk_c = SecretKey.from_bytes(bytes(sk_c_bytes))
    p(f"SecretKey::from_bytes with sk[64:66] = 00 00 -> ACCEPTED "
      f"(only Structure::from_bytes is validated, lib.rs L440-443; roots trusted)")
    p(f"keygen(seed, unbalanced(0)) would raise InvalidFxmssStructure (lib.rs L511-514) "
      f"and shrincs_keygen rejects depth 0 (shrincs.py L1716-1717) — the import path "
      f"skips both checks.")
    store_c = MemoryStateStore()
    store_c.register(pk_h)
    p(f"shared store state before any signing: {store_c.state(pk_h)}")
    signer_c = ShrincsSigner(sk_c, store_c)
    trace = []
    try:
        sig_c = signer_c.sign_message(message, ctx, trace=trace)
        p(f"UNEXPECTED: signing succeeded: {sig_summary(sig_c)}")
    except InvalidFxmssStructure as e:
        p(f"sign_message raised InvalidFxmssStructure AFTER reserve already ran:")
        for ev in trace:
            p(f"  trace: {ev[0]}: structure={ev[1]}, key={hexs(ev[2])[:16]}..., "
              f"counter={ev[3]}, store state AFTER reserve = {ev[4]}")
        p(f"  reserve(pk_h, unbalanced(0)): usable_counter(Next(0), unbalanced(0)) -> "
          f"leaf_position(0) = None -> MemoryStateStore::reserve L205-207 persisted "
          f"KeyState::Exhausted and returned None BEFORE sign_with_limit ran.")
        p(f"  store state now: {store_c.state(pk_h)}")
        p(f"  sign_with_limit then hit lib.rs L582-585 (structure.depth == 0 -> "
          f"InvalidFxmssStructure on BOTH paths, even with state_ctr=None).")
        sig_c2 = None
        try:
            sig_c2 = signer_c.sign_message(sha256(b"wl0020/second"), ctx)
        except InvalidFxmssStructure:
            p(f"  second attempt: still InvalidFxmssStructure; store stays "
              f"{store_c.state(pk_h)}")
    # Unregistered-store variant.
    store_c2 = MemoryStateStore()
    signer_c2 = ShrincsSigner(sk_c, store_c2)
    try:
        signer_c2.sign_message(message, ctx)
    except InvalidFxmssStructure:
        p(f"  unregistered store: reserve -> None without writing (state.rs L202-204), "
          f"sign_with_limit still raises InvalidFxmssStructure (depth-0 check precedes "
          f"leaf selection). No signature is ever producible with this key.")
    p(f"MODE C RESULT: [0x00, 0x00] passes SecretKey::from_bytes; the first signing "
      f"attempt permanently marks the shared PublicKey's store entry Exhausted (when "
      f"registered) and then fails outright with InvalidFxmssStructure — the honest key "
      f"gets NO signature at all and its stateful path is destroyed.")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("BOUNDARY 1: sf_structure mutation does NOT cause WOTS+C one-time key reuse")
    p("-" * 100)
    h = Hasher(seed[32:48])
    sk_seed = seed[0:16]
    # Leaf (253, 1) exists in BOTH trees: honest unbalanced(8) counter 1 and
    # altered balanced(2) counter 1 both select it.
    honest_lp1 = honest_struct.leaf_position(1)
    balanced_lp1 = balanced2.leaf_position(1)
    p(f"honest unbalanced(8) counter 1 -> leaf {honest_lp1}")
    p(f"altered balanced(2)  counter 1 -> leaf {balanced_lp1}  (same (height, index)!)")
    nh, ni = 253, 1
    secrets_u = [h.prf(sk_seed, wots_c_prf_adrs(nh, ni, FXMSS_SHAPE_UNBALANCED, 8, i))
                 for i in range(WOTS_C_CHAIN_COUNT)]
    secrets_b = [h.prf(sk_seed, wots_c_prf_adrs(nh, ni, FXMSS_SHAPE_BALANCED, 2, i))
                 for i in range(WOTS_C_CHAIN_COUNT)]
    p(f"chain secrets at leaf (253,1), unbalanced(8) word1={(0 << 24) + (8 << 16):#010x}: "
      f"{[hexs(s) for s in secrets_u[:4]]} ...")
    p(f"chain secrets at leaf (253,1), balanced(2)   word1={(1 << 24) + (2 << 16):#010x}: "
      f"{[hexs(s) for s in secrets_b[:4]]} ...")
    all_differ = all(secrets_u[i] != secrets_b[i] for i in range(WOTS_C_CHAIN_COUNT))
    p(f"all 32 chain secrets differ: {all_differ}")
    pk_u = wots_c_pubkey_gen(h, sk_seed, nh, ni, FXMSS_SHAPE_UNBALANCED, 8)
    pk_b = wots_c_pubkey_gen(h, sk_seed, nh, ni, FXMSS_SHAPE_BALANCED, 2)
    p(f"WOTS+C pubkey at (253,1): unbalanced(8) {hexs(pk_u)} vs balanced(2) {hexs(pk_b)} "
      f"-> differ: {pk_u != pk_b}")
    p(f"Because Adrs::wots_c_prf binds (balanced, depth) into word1 (hash.rs L77-80), "
      f"the two structures derive entirely different one-time keys even at a shared "
      f"(leaf_height, leaf_index). NO leaf reuse / forgery from structure mutation. "
      f"The concrete damage is counter burn + premature Exhausted (Modes A/B), not key "
      f"reuse.")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("BOUNDARY 2: sl_root / sf_root mutation -> different PublicKey, no leaf match,")
    p("            store miss -> stateless fallback (no shared-entry damage)")
    p("-" * 100)
    sk_slflip = bytearray(sk_h_bytes)
    sk_slflip[48] ^= 0x01
    sk_sl = SecretKey.from_bytes(bytes(sk_slflip))
    pk_sl = sk_sl.public_key()
    p(f"sl_root flip sk[48] ^= 0x01: pk[16:32] {hexs(pk_h[16:32])} -> {hexs(pk_sl[16:32])}")
    p(f"public_key changed: {pk_sl != pk_h}; sf_structure bytes untouched: "
      f"{hexs(sk_sl.b[64:66])}")
    store_sl = MemoryStateStore()
    store_sl.register(pk_h)
    p(f"store.state(pk_slflip) = {store_sl.state(pk_sl)} (None: keyed by sha256/PublicKey, "
      f"state.rs L193-195) -> reserve -> None -> stateless fallback (signer.rs L46-49)")
    sig_sl = store_sl and ShrincsSigner(sk_sl, store_sl).sign_message(message, ctx)
    p(f"  fallback sig len {len(sig_sl)}, verify under pk_slflip = "
      f"{verify(message, sig_sl, ctx, pk_sl)} — FALSE BY DESIGN: the flipped sl_root is "
      f"no longer the SLH-DSA root of sk_seed, so even the flipped key's own stateless "
      f"signatures fail verification against its own public key (lib.rs L436-439: "
      f"'a key with roots that do not match its seeds produces signatures that fail "
      f"verification'). The honest store entry is untouched: {store_sl.state(pk_h)}")
    psbt_sl = []
    honest_leaf(psbt_sl, pk_h)
    signed_sl = sign_shrincs(psbt_sl, ShrincsSigner(sk_sl, store_sl))
    p(f"  sign_shrincs on the honest PSBT: target MrKey::Shrincs({hexs(pk_sl)[:16]}...) "
      f"does NOT match the honest leaf key -> signed entries = {len(signed_sl)} "
      f"(p2mr/mod.rs L402-405, L283-285)")
    sk_sfflip = bytearray(sk_h_bytes)
    sk_sfflip[66] ^= 0x01
    sk_sf = SecretKey.from_bytes(bytes(sk_sfflip))
    pk_sf = sk_sf.public_key()
    p(f"sf_root flip sk[66] ^= 0x01: pk[32:48] {hexs(pk_h[32:48])} -> {hexs(pk_sf[32:48])}")
    p(f"public_key changed: {pk_sf != pk_h}; store.state(pk_sfflip) = "
      f"{store_sl.state(pk_sf)} -> same stateless fallback; no shared-entry damage.")
    sig_sf = ShrincsSigner(sk_sf, store_sl).sign_message(message, ctx)
    p(f"  sf_root-flipped key stateless sig len {len(sig_sf)}, verify under its own "
      f"pk_sf = {verify(message, sig_sf, ctx, pk_sf)} — TRUE: on the stateless path "
      f"sf_root is only hashed into the message (slh_dsa_sign(sf_root || message), "
      f"lib.rs L588-604) and sl_root is intact, so the flipped key is self-consistent "
      f"statelessly; on the honest PSBT it matches no leaf and burns no honest state.")
    p(f"WOTS+C leaf reuse from root flips would require a caller to violate "
      f"StateStore::register's documented fresh-key contract (state.rs L78-81) or to "
      f"register the flipped key against a store entry already drained — the default "
      f"path finds no state and signs statelessly.")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("FileStateStore keying: honest and altered keys share ONE record file")
    p("-" * 100)
    with tempfile.TemporaryDirectory(prefix="wl0020-") as d:
        fs = FileStateStore(d)
        fs.register(pk_h)
        p(f"record file after register: {sha256_hex(pk_h)}.state")
        p(f"content:\n{fs.format_record(pk_h, ('next', 0))}", )
        signer_fa = ShrincsSigner(SecretKey.from_bytes(bytes(altered_a)), fs)
        c0 = fs.reserve(pk_h, Structure.balanced(2))
        p(f"altered balanced(2) reserve via FileStateStore: counter {c0}; "
          f"state file now:")
        with open(fs._path(pk_h, "state")) as f:
            p(f.read().rstrip())
        p(f"format_record (state.rs L454-463) binds ONLY sha256(public_key): "
          f"no sf_structure, no sl_root/sf_root, no keygen re-derivation. The honest "
          f"and altered keys are literally the same file.")
    p()

    # ----------------------------------------------------------------------------------
    p("-" * 100)
    p("VERDICT")
    p("-" * 100)
    p("bdk-hashcover's import path (SecretKey::from_bytes L440-443 + ShrincsSigner::new "
      "L80-87 + StateStore::register L81) performs NO shrincs_keygen re-derivation check "
      "anywhere in the crate or wallet layer (exhaustive grep: keygen is called only by "
      "ShrincsSigner::generate, signer.rs L99). A secret key whose sf_structure bytes "
      "64..66 were mutated after keygen imports cleanly, matches the honest PSBT leaf by "
      "public key, shares the honest key's StateStore entry, burns stateful counters "
      "0..3 producing signatures that fail check_signature, transitions the shared entry "
      "to KeyState::Exhausted (killing all 9 honest slots), and — when the honest key is "
      "mid-life at Next(5) — kills the remaining slots in a single call. Depth-0 "
      "[0x00, 0x00] imports too, poisons the entry, then fails every sign with "
      "InvalidFxmssStructure. This violates bip-XXXX.md L2961-2963 (normative MUST). "
      "Concrete impact: retry counter burn + premature permanent Exhausted DoS through "
      "the normal ShrincsSigner::new + sign_shrincs pipeline. NO one-time key reuse, NO "
      "forgeability (wots_c_prf binds (balanced, depth); root flips change the PublicKey).")
    p()
    p(f"ALL SCENARIOS EXECUTED. seed={hexs(seed)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())