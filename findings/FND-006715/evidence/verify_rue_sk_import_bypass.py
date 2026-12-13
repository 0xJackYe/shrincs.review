#!/usr/bin/env python3
"""Clean-room SHRINCS R1 verification of Rigidity/rue-shrincs SecretKey::from_bytes
keygen-check omission and StatefulSigner StoreKeyMismatch bypass (FND-006715).

Implements the exact SHA-256 primitives of SHRINCS.md (PIN-R1-bip @ 4a01ad55) and
the secret-key import, counter-store key check, and signing/verification flow of
Rigidity/rue-shrincs (PIN-R1-impl-rue @ fd732341, driver/src/{keys,counter,file_store,lib,stateful}.rs)
using only the Python 3 standard library.
"""

from __future__ import annotations

import hashlib
import hmac

FXMSS_HEIGHT = 255
MAX_BALANCED_DEPTH = 20
SECRET_KEY_SIZE = 82
PUBLIC_KEY_SIZE = 48

SF_WOTS_C_HASH = 16
SF_WOTS_C_PK = 17
SF_FXMSS_TREE = 18
SF_WOTS_C_PRF = 21
SF_WOTS_C_GRIND = 22

WOTS_C_CHAIN_COUNT = 32
CHAIN_MAX = 15
WOTS_C_CONSTANT_SUM = 240
MAGIC = "shrincs-counter-v1"


def adrs(height: int, index: int, atype: int, w1: int, w2: int, w3: int) -> bytes:
    # driver/src/hash.rs L26-35: 22-byte compressed Address.pack
    out = bytearray(22)
    out[0] = height & 0xFF
    out[1:9] = index.to_bytes(8, "big")
    out[9] = atype & 0xFF
    out[10:14] = w1.to_bytes(4, "big")
    out[14:18] = w2.to_bytes(4, "big")
    out[18:22] = w3.to_bytes(4, "big")
    return bytes(out)


def block_pad_pk_seed(pk_seed: bytes) -> bytes:
    return pk_seed + b"\x00" * 48


def thash(pk_seed: bytes, adrs_bytes: bytes, chunks: list[bytes]) -> bytes:
    h = hashlib.sha256(block_pad_pk_seed(pk_seed))
    h.update(adrs_bytes)
    for c in chunks:
        h.update(c)
    return h.digest()[:16]


def prf(pk_seed: bytes, sk_seed: bytes, adrs_bytes: bytes) -> bytes:
    return thash(pk_seed, adrs_bytes, [sk_seed])


def h_grind(pk_seed: bytes, height: int, index: int, digest32: bytes, counter16: int) -> bytes:
    # driver/src/hash.rs L118-126: sha256(pk_seed || 0^48 || adrs[..10] || digest || 0^4 || counter)[:16]
    a = adrs(height, index, SF_WOTS_C_GRIND, 0, 0, 0)
    h = hashlib.sha256(block_pad_pk_seed(pk_seed))
    h.update(a[:10])
    h.update(digest32)
    h.update(b"\x00\x00\x00\x00")
    h.update(counter16.to_bytes(2, "big"))
    return h.digest()[:16]


def base_2b_4(b16: bytes) -> list[int]:
    digits: list[int] = []
    for byte in b16:
        digits.append((byte >> 4) & 0x0F)
        digits.append(byte & 0x0F)
    return digits


def prf_msg_sf(sk_prf: bytes, pk_seed: bytes, height: int, index: int, bound: list[bytes]) -> bytes:
    # driver/src/hash.rs L182-197: HMAC-SHA256 keyed by sk_prf || 0xFF^48 over pk_seed || leaf_bytes || bound
    key = sk_prf + b"\xff" * 48
    leaf = bytes([height]) + index.to_bytes(8, "big")
    mac = hmac.new(key, digestmod=hashlib.sha256)
    mac.update(pk_seed)
    mac.update(leaf)
    for part in bound:
        mac.update(part)
    return mac.digest()[:16]


def h_msg_sf(r16: bytes, pk_seed: bytes, sf_root: bytes, height: int, index: int, bound: list[bytes]) -> bytes:
    # driver/src/hash.rs L151-170: two-pass SHA-256 matching SHRINCS.md H_msg_sf
    leaf = bytes([height]) + index.to_bytes(8, "big")
    inner = hashlib.sha256()
    inner.update(r16)
    inner.update(pk_seed)
    inner.update(sf_root)
    inner.update(leaf)
    for part in bound:
        inner.update(part)
    inner_digest = inner.digest()
    outer = hashlib.sha256()
    outer.update(r16)
    outer.update(pk_seed)
    outer.update(inner_digest)
    outer.update(leaf)
    return outer.digest()


def wots_c_chain(pk_seed: bytes, node: bytes, start: int, steps: int, height: int, index: int, chain: int) -> bytes:
    cur = node
    for j in range(start, start + steps):
        cur = thash(pk_seed, adrs(height, index, SF_WOTS_C_HASH, 0, chain, j), [cur])
    return cur


def wots_c_sk(pk_seed: bytes, sk_seed: bytes, height: int, index: int, balanced: bool, depth: int, chain: int) -> bytes:
    word1 = ((1 if balanced else 0) << 24) | (depth << 16)
    return prf(pk_seed, sk_seed, adrs(height, index, SF_WOTS_C_PRF, word1, chain, 0))


def wots_c_pubkey_gen(pk_seed: bytes, sk_seed: bytes, height: int, index: int, balanced: bool, depth: int) -> bytes:
    tips = [
        wots_c_chain(
            pk_seed,
            wots_c_sk(pk_seed, sk_seed, height, index, balanced, depth, i),
            0,
            CHAIN_MAX,
            height,
            index,
            i,
        )
        for i in range(WOTS_C_CHAIN_COUNT)
    ]
    return thash(pk_seed, adrs(height, index, SF_WOTS_C_PK, 0, 0, 0), tips)


def fxmss_node(pk_seed: bytes, sk_seed: bytes, index: int, height: int, balanced: bool, depth: int) -> bytes:
    node_depth = FXMSS_HEIGHT - height
    is_leaf = (node_depth == depth) if balanced else (index == 1 or node_depth == depth)
    if is_leaf:
        return wots_c_pubkey_gen(pk_seed, sk_seed, height, index, balanced, depth)
    left = fxmss_node(pk_seed, sk_seed, 2 * index, height - 1, balanced, depth)
    right = fxmss_node(pk_seed, sk_seed, 2 * index + 1, height - 1, balanced, depth)
    return thash(pk_seed, adrs(height, index, SF_FXMSS_TREE, 0, 0, 0), [left, right])


def leaf_for_counter(balanced: bool, depth: int, counter: int) -> tuple[int, int] | None:
    if depth == 0:
        return None
    if not balanced:
        if counter == depth:
            return (0, FXMSS_HEIGHT - depth)
        if counter < depth:
            return (1, FXMSS_HEIGHT - 1 - counter)
        return None
    if counter < (1 << depth):
        return (counter, FXMSS_HEIGHT - depth)
    return None


def leaf_index_size(depth: int) -> int:
    return (depth + 7) // 8


def wots_c_map_digest(pk_seed: bytes, digest: bytes, height: int, index: int, counter: int) -> list[int] | None:
    digits = base_2b_4(h_grind(pk_seed, height, index, digest, counter))
    return digits if sum(digits) == WOTS_C_CONSTANT_SUM else None


def sign_stateful_rue(sk: dict, message: bytes, ctx: bytes, counter: int) -> bytes:
    prefix = bytes([0, len(ctx)])
    balanced, depth = sk["balanced"], sk["depth"]
    sel = leaf_for_counter(balanced, depth, counter)
    if sel is None:
        raise ValueError("CounterExhausted")
    index, height = sel
    bound = [prefix, ctx, sk["sl_root"], message]
    r16 = prf_msg_sf(sk["sk_prf"], sk["pk_seed"], height, index, bound)
    digest = h_msg_sf(r16, sk["pk_seed"], sk["sf_root"], height, index, bound)
    found = None
    for c in range(65536):
        d = wots_c_map_digest(sk["pk_seed"], digest, height, index, c)
        if d is not None:
            found = (c, d)
            break
    assert found is not None
    wots_ctr, digits = found
    out = bytearray()
    out.append(height)
    out.extend(r16)
    ldepth = FXMSS_HEIGHT - height
    idx_sz = leaf_index_size(ldepth)
    out.extend(index.to_bytes(8, "big")[8 - idx_sz :])
    out.extend(wots_ctr.to_bytes(2, "big"))
    for i, digit in enumerate(digits):
        s_i = wots_c_sk(sk["pk_seed"], sk["sk_seed"], height, index, balanced, depth, i)
        out.extend(wots_c_chain(sk["pk_seed"], s_i, 0, digit, height, index, i))
    for j in range(ldepth):
        sibling = ((index >> j) if j < 64 else 0) ^ 1
        out.extend(fxmss_node(sk["pk_seed"], sk["sk_seed"], sibling, height + j, balanced, depth))
    return bytes(out)


def verify_stateful_rue(pk: dict, message: bytes, ctx: bytes, sig: bytes) -> bool:
    if not sig:
        return False
    height = sig[0]
    if height >= FXMSS_HEIGHT:
        return False
    ldepth = FXMSS_HEIGHT - height
    idx_sz = leaf_index_size(ldepth)
    expected_len = 1 + 16 + idx_sz + 2 + 512 + 16 * ldepth
    if len(sig) != expected_len:
        return False
    r16 = sig[1:17]
    idx_bytes = b"\x00" * (8 - idx_sz) + sig[17 : 17 + idx_sz]
    index = int.from_bytes(idx_bytes, "big")
    if ldepth < 64 and index >= (1 << ldepth):
        return False
    pos = 17 + idx_sz
    wots_ctr = int.from_bytes(sig[pos : pos + 2], "big")
    chains = sig[pos + 2 : pos + 2 + 512]
    auth = sig[pos + 2 + 512 :]
    bound = [bytes([0, len(ctx)]), ctx, pk["sl_root"], message]
    digest = h_msg_sf(r16, pk["pk_seed"], pk["sf_root"], height, index, bound)
    digits = wots_c_map_digest(pk["pk_seed"], digest, height, index, wots_ctr)
    if digits is None:
        return False
    tips = []
    for i, digit in enumerate(digits):
        start = chains[i * 16 : (i + 1) * 16]
        tips.append(wots_c_chain(pk["pk_seed"], start, digit, CHAIN_MAX - digit, height, index, i))
    node = thash(pk["pk_seed"], adrs(height, index, SF_WOTS_C_PK, 0, 0, 0), tips)
    up = index
    for k in range(ldepth):
        sib = auth[k * 16 : (k + 1) * 16]
        left, right = (sib, node) if (up & 1) else (node, sib)
        up >>= 1
        node = thash(pk["pk_seed"], adrs(height + k + 1, up, SF_FXMSS_TREE, 0, 0, 0), [left, right])
    return node == pk["sf_root"]


def secret_key_from_bytes_rue(raw: bytes) -> dict:
    # Mirrors driver/src/keys.rs L207-220: checks ONLY length == 82 and TreeConfig::from_bytes([bytes[64], bytes[65]]).
    if len(raw) != SECRET_KEY_SIZE:
        raise ValueError("SecretKeyLength")
    shape_byte, depth = raw[64], raw[65]
    if shape_byte not in (0, 1):
        raise ValueError("UnknownTreeShape")
    balanced = shape_byte == 1
    if balanced and depth > MAX_BALANCED_DEPTH:
        raise ValueError("BalancedDepthTooLarge")
    return {
        "sk_seed": raw[0:16],
        "sk_prf": raw[16:32],
        "pk_seed": raw[32:48],
        "sl_root": raw[48:64],
        "balanced": balanced,
        "depth": depth,
        "sf_root": raw[66:82],
    }


def secret_key_public_key_rue(sk: dict) -> bytes:
    # Mirrors driver/src/keys.rs L235-241: slices stored pk_seed || sl_root || sf_root without touching sk_seed or config.
    return sk["pk_seed"] + sk["sl_root"] + sk["sf_root"]


class SimulatedFileCounterStore:
    # Mirrors driver/src/file_store.rs encode/decode/open/reserve
    def __init__(self, disk_text: str):
        self.disk_text = disk_text

    @classmethod
    def create(cls, public_key_bytes: bytes, next_ctr: int = 0) -> "SimulatedFileCounterStore":
        return cls(f"{MAGIC}\n{public_key_bytes.hex()}\n{next_ctr}\n")

    def open_for(self, public_key_bytes: bytes) -> tuple[bytes, int]:
        lines = self.disk_text.splitlines()
        assert lines[0] == MAGIC
        stored_pk = bytes.fromhex(lines[1])
        next_ctr = int(lines[2])
        if stored_pk != public_key_bytes:
            raise ValueError("StoreKeyMismatch")
        return stored_pk, next_ctr

    def reserve(self, public_key_bytes: bytes) -> int:
        stored_pk, cur = self.open_for(public_key_bytes)
        self.disk_text = f"{MAGIC}\n{stored_pk.hex()}\n{cur + 1}\n"
        return cur


def stateful_signer_open_and_sign_rue(sk_bytes: bytes, store: SimulatedFileCounterStore, msg: bytes, ctx: bytes) -> bytes:
    # Mirrors SecretKey::from_bytes -> StatefulSigner::open (FileCounterStore::open + StatefulSigner::new) -> sign
    sk = secret_key_from_bytes_rue(sk_bytes)
    sk_pk = secret_key_public_key_rue(sk)
    stored_pk, next_ctr = store.open_for(sk_pk)
    if stored_pk != sk_pk:
        raise ValueError("StoreKeyMismatch")
    capacity = 0 if sk["depth"] == 0 else ((1 << sk["depth"]) if sk["balanced"] else sk["depth"] + 1)
    assert next_ctr < capacity, "Expected stateful signing branch"
    reserved_ctr = store.reserve(sk_pk)
    return sign_stateful_rue(sk, msg, ctx, reserved_ctr)


def main() -> None:
    seed = bytes(range(1, 49))
    sk_seed, sk_prf, pk_seed = seed[:16], seed[16:32], seed[32:48]
    # Representative 16-byte sl_root (deterministic test root; stateful path binds sl_root as 16 opaque bytes)
    sl_root = hashlib.sha256(b"sl_root_fixture:" + seed).digest()[:16]
    depth = 2  # UXMSS depth 2 -> capacity = 3 stateful counters (0, 1, 2)
    sf_root = fxmss_node(pk_seed, sk_seed, 0, FXMSS_HEIGHT, False, depth)

    valid_sk_bytes = sk_seed + sk_prf + pk_seed + sl_root + bytes([0, depth]) + sf_root
    assert len(valid_sk_bytes) == 82
    valid_pk_dict = {"pk_seed": pk_seed, "sl_root": sl_root, "sf_root": sf_root}
    valid_pk_bytes = pk_seed + sl_root + sf_root

    # 1. Baseline valid signing on counter 0 advances store 0 -> 1 and verifies True
    store = SimulatedFileCounterStore.create(valid_pk_bytes, 0)
    sig0 = stateful_signer_open_and_sign_rue(valid_sk_bytes, store, b"tx-0", b"")
    assert verify_stateful_rue(valid_pk_dict, b"tx-0", b"", sig0) is True
    assert store.open_for(valid_pk_bytes)[1] == 1

    # 2. Case A: Corrupted sf_structure depth (UXMSS depth 2 -> 3 at byte 65)
    # Violates SHRINCS.md L2961-2963 (import MUST check key equals shrincs_keygen output),
    # AND bypasses FileCounterStore::open + StatefulSigner::new StoreKeyMismatch, burning counter 1!
    corrupt_depth_sk = bytearray(valid_sk_bytes)
    corrupt_depth_sk[65] = 3
    sig1_bad = stateful_signer_open_and_sign_rue(bytes(corrupt_depth_sk), store, b"tx-1", b"")
    assert store.open_for(valid_pk_bytes)[1] == 2, "Counter 1 was durably burned on disk!"
    assert verify_stateful_rue(valid_pk_dict, b"tx-1", b"", sig1_bad) is False

    # 3. Case B: Corrupted sk_seed (byte 0 flipped) also preserves stored pk_seed||sl_root||sf_root,
    # bypassing StoreKeyMismatch and burning the last stateful counter (counter 2 -> 3)!
    corrupt_seed_sk = bytearray(valid_sk_bytes)
    corrupt_seed_sk[0] ^= 0x01
    sig2_bad = stateful_signer_open_and_sign_rue(bytes(corrupt_seed_sk), store, b"tx-2", b"")
    assert store.open_for(valid_pk_bytes)[1] == 3, "Counter 2 was durably burned, exhausting the UXMSS-2 tree!"
    assert verify_stateful_rue(valid_pk_dict, b"tx-2", b"", sig2_bad) is False

    # 4. Case C: Corrupted stored sl_root (byte 48 flipped) accepted by SecretKey::from_bytes,
    # poisoning bound & H_msg_sf in sign_stateful so signature fails under true public key!
    corrupt_sl_sk = bytearray(valid_sk_bytes)
    corrupt_sl_sk[48] ^= 0x80
    sk_bad_sl = secret_key_from_bytes_rue(bytes(corrupt_sl_sk))
    sig_bad_sl = sign_stateful_rue(sk_bad_sl, b"tx-0", b"", 0)
    assert verify_stateful_rue(valid_pk_dict, b"tx-0", b"", sig_bad_sl) is False

    print(
        "[PASS] Reproduced rue-shrincs SecretKey::from_bytes keygen-check omission, "
        "StoreKeyMismatch bypass on sk_seed & sf_structure corruption (counters 1 & 2 burned), "
        "and stored-root signing failure."
    )
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
