#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Clean-room deterministic generator and dual-lane verifier for TVS-000052 (TASK-038043).

Generates an MIT-licensed shrincs-vector/1 JSON Lines suite of 78 consensus must-reject
and boundary-accept P2MR script vectors across four adversarial categories:
  1. Control-block geometry, parity bits, annex framing, depth 0/1/128/129, and leaf versions.
  2. Stack & push size limits (0xc4 520B vs 0xc2 6000B, stateless 5777/5778/5779B and
     0x07 hybrid 5973/5974/5975B boundaries, 1000-item stack cap, and MINIMALDATA).
  3. Mixed 0xc2 hybrid (0x01/0x03/0x07) OP_CHECKSIGADD thresholds, empty skips,
     single-leg 1-bit flips, trailing hash_type mismatches, and malformed pubkey framing.
  4. WOTS+C grinding counter mutations (non-sum-240, second valid sum-240 c2 > c1 with
     stale chains vs freshly chained non-minimal c2 > c1) and stateful header mutations.

Verifies every vector against:
  - Lane A: compiled PIN-R4-net-node (d8b78453) C++ VerifyScript + MaySpendP2MREccLeaf harness.
  - Lane B: independent Python reference P2MR/SHRINCS/P-521/secp256k1 verifier.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

DEFAULT_BITCOIN_DEV = Path(os.environ.get("BITCOIN_DEV", str(Path.home() / "bitcoin-dev")))


def _setup_imports(bitcoin_dev: Path) -> None:
    tf_dir = str(bitcoin_dev / "test" / "functional")
    if tf_dir not in sys.path:
        sys.path.insert(0, tf_dir)


def _u64_le(n: int) -> bytes:
    return struct.pack("<Q", n)


def _compact_size(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def _tagged_hash(tag: str, data: bytes) -> bytes:
    th = hashlib.sha256(tag.encode("ascii")).digest()
    return hashlib.sha256(th + th + data).digest()


def _tapleaf_hash(leaf_ver: int, script_bytes: bytes) -> bytes:
    return _tagged_hash("TapLeaf", bytes([leaf_ver]) + _compact_size(len(script_bytes)) + script_bytes)


def _tapbranch_hash(a: bytes, b: bytes) -> bytes:
    return _tagged_hash("TapBranch", a + b if a < b else b + a)


def _compute_merkle_root(leaf_hash: bytes, siblings: list[bytes]) -> bytes:
    h = leaf_hash
    for s in siblings:
        h = _tapbranch_hash(h, s)
    return h


def _det_bytes(label: str, length: int) -> bytes:
    out = bytearray()
    ctr = 0
    while len(out) < length:
        out.extend(hashlib.sha256(f"TVS-000052|{label}|{ctr}".encode("ascii")).digest())
        ctr += 1
    return bytes(out[:length])


def _push_raw(data: bytes, *, force_opcode: int | None = None) -> bytes:
    n = len(data)
    if force_opcode is not None:
        if force_opcode == 0x4C:
            return bytes([0x4C, n]) + data
        if force_opcode == 0x4D:
            return bytes([0x4D]) + struct.pack("<H", n) + data
        if force_opcode == 0x4E:
            return bytes([0x4E]) + struct.pack("<I", n) + data
        raise ValueError(f"unsupported force_opcode {force_opcode:#x}")
    if n == 0:
        return b"\x00"
    if n == 1 and 1 <= data[0] <= 16:
        return bytes([0x50 + data[0]])
    if n == 1 and data[0] == 0x81:
        return b"\x4f"
    if n <= 75:
        return bytes([n]) + data
    if n <= 0xFF:
        return bytes([0x4C, n]) + data
    if n <= 0xFFFF:
        return bytes([0x4D]) + struct.pack("<H", n) + data
    return bytes([0x4E]) + struct.pack("<I", n) + data


def _flip_bit(data: bytes, byte_index: int, bit_mask: int = 0x01) -> bytes:
    b = bytearray(data)
    b[byte_index] ^= bit_mask
    return bytes(b)


def _make_tx_and_prevout(
    label: str,
    merkle_root: bytes,
    witness_items: list[bytes],
    *,
    amount: int = 100_000,
    locktime: int = 0,
    sequence: int = 0xFFFFFFFD,
):
    from test_framework.messages import (
        COutPoint,
        CTransaction,
        CTxIn,
        CTxInWitness,
        CTxOut,
        CTxWitness,
        sha256,
    )
    from test_framework.script import CScript, OP_0, OP_2

    spk = CScript([OP_2, merkle_root])
    prevout = CTxOut(amount, spk)
    txid_int = int.from_bytes(sha256(f"TVS-000052-prevtx-{label}".encode("ascii")), "little")
    out_spk = CScript([OP_0, hashlib.sha256(f"TVS-000052-dest-{label}".encode("ascii")).digest()[:20]])
    tx = CTransaction()
    tx.version = 2
    tx.nLockTime = locktime
    tx.vin = [CTxIn(COutPoint(txid_int, 0), b"", sequence)]
    tx.vout = [CTxOut(max(amount - 1000, 546), out_spk)]
    tx.wit = CTxWitness()
    wit = CTxInWitness()
    wit.scriptWitness.stack = list(witness_items)
    tx.wit.vtxinwit = [wit]
    return tx, prevout


def _make_leaf_branch(label: str, leaf_ver: int, script_bytes: bytes, depth: int) -> tuple[bytes, bytes, list[bytes]]:
    lh = _tapleaf_hash(leaf_ver, script_bytes)
    siblings = [_det_bytes(f"sib-{label}-{i}", 32) for i in range(depth)]
    root = _compute_merkle_root(lh, siblings)
    return lh, root, siblings


def _p2mr_sighash_raw(tx, prevout, hash_type: int, leaf_script: bytes, leaf_ver: int, key_version: int) -> bytes:
    from test_framework.script import CScript, TaprootSignatureHash

    return TaprootSignatureHash(
        tx,
        [prevout],
        hash_type,
        0,
        scriptpath=True,
        leaf_script=CScript(leaf_script),
        leaf_ver=leaf_ver,
        key_version=key_version,
        codeseparator_pos=0xFFFFFFFF,
    )


def _make_nonminimal_counter_variants(
    shrincs_key,
    msg: bytes,
    orig_sig: bytes,
) -> tuple[int, int, int, bytes, bytes, bytes]:
    """From a valid stateful SHRINCS signature, produce:
    - c1: original minimal grinding counter
    - c_bad: counter with nibble sum != 240
    - c2: next valid counter > c1 with nibble sum == 240
    - sig_bad_sum: orig_sig with 2-byte counter overwritten by c_bad
    - sig_c2_stale: orig_sig with 2-byte counter overwritten by c2 (stale chains from c1)
    - sig_c2_valid: genuinely re-signed stateful signature using counter c2 and matching WOTS+C chains
    """
    from test_framework.crypto import shrincs

    # Parse serialized 82-byte seckey: sk_seed(16) || sk_prf(16) || pk_seed(16) || sl_root(16) || struct(2) || sf_root(16)
    sk_seed = shrincs_key.seckey[0:16]
    pk_seed = shrincs_key.seckey[32:48]
    sl_root = shrincs_key.seckey[48:64]
    tree_balanced = bool(shrincs_key.seckey[64])
    tree_depth = shrincs_key.seckey[65]
    sf_root = shrincs_key.seckey[66:82]

    leaf_height = orig_sig[0]
    leaf_depth = shrincs.FXMSS_HEIGHT - leaf_height
    r_bytes = orig_sig[1:17]
    idx_len = (min(leaf_depth, 64) + 7) // 8
    leaf_index = int.from_bytes(orig_sig[17 : 17 + idx_len], "big")
    ctr_off = 17 + idx_len
    c1 = int.from_bytes(orig_sig[ctr_off : ctr_off + 2], "big")
    auth_off = ctr_off + 2 + shrincs.WOTS_C_CHAINS_SIZE
    auth_path = orig_sig[auth_off:]

    # Recompute exact H_msg_sf(R, pk_seed, sf_root, leaf_height, leaf_index, 0x00 || 0x00 || sl_root || msg)
    bound_msg = b"\x00\x00" + sl_root + msg
    msg_digest = shrincs.H_msg_sf(r_bytes, pk_seed, sf_root, leaf_height, leaf_index, bound_msg)

    c_bad = None
    c2 = None
    indexes_2 = None
    for cand in range(c1 + 1, 65536):
        idxs = shrincs.wots_c_map_digest(pk_seed, msg_digest, leaf_height, leaf_index, cand)
        if idxs is None and c_bad is None:
            c_bad = cand
        elif idxs is not None and c2 is None:
            c2 = cand
            indexes_2 = idxs
        if c_bad is not None and c2 is not None:
            break
    assert c_bad is not None and c2 is not None and indexes_2 is not None

    sig_bad_sum = orig_sig[:ctr_off] + c_bad.to_bytes(2, "big") + orig_sig[ctr_off + 2 :]
    sig_c2_stale = orig_sig[:ctr_off] + c2.to_bytes(2, "big") + orig_sig[ctr_off + 2 :]

    chains_2 = []
    for i in range(shrincs.WOTS_C_CHAIN_COUNT):
        sk_i = shrincs.PRF(
            pk_seed,
            sk_seed,
            shrincs.WotsCPrf(leaf_height, leaf_index, tree_balanced, tree_depth, i),
        )
        chains_2.append(
            shrincs.wots_c_chain_iter(sk_i, 0, indexes_2[i], pk_seed, leaf_height, leaf_index, i)
        )
    sig_c2_valid = (
        orig_sig[:ctr_off]
        + c2.to_bytes(2, "big")
        + b"".join(chains_2)
        + auth_path
    )
    return c1, c_bad, c2, sig_bad_sum, sig_c2_stale, sig_c2_valid


# ---------------------------------------------------------------------------
# Independent Clean-Room Python Reference P2MR Script Verifier (Lane B)
# ---------------------------------------------------------------------------

def _check_minimal_push(data: bytes, opcode: int) -> bool:
    n = len(data)
    if n == 0:
        return opcode == 0x00
    if n == 1 and 1 <= data[0] <= 16:
        return False
    if n == 1 and data[0] == 0x81:
        return False
    if n <= 75:
        return opcode == n
    if n <= 255:
        return opcode == 0x4C
    if n <= 65535:
        return opcode == 0x4D
    return True


def _decode_scriptnum(b: bytes, require_minimal: bool) -> int | None:
    if len(b) > 4:
        return None
    if require_minimal and len(b) > 0:
        if (b[-1] & 0x7F) == 0:
            if len(b) <= 1 or (b[-2] & 0x80) == 0:
                return None
    if not b:
        return 0
    neg = bool(b[-1] & 0x80)
    val = int.from_bytes(b[:-1] + bytes([b[-1] & 0x7F]), "little")
    return -val if neg else val


def _encode_scriptnum(v: int) -> bytes:
    if v == 0:
        return b""
    neg = v < 0
    abs_v = -v if neg else v
    out = bytearray()
    while abs_v:
        out.append(abs_v & 0xFF)
        abs_v >>= 8
    if out[-1] & 0x80:
        out.append(0x80 if neg else 0x00)
    elif neg:
        out[-1] |= 0x80
    return bytes(out)


def _cast_to_bool(b: bytes) -> bool:
    for i, byte in enumerate(b):
        if byte != 0:
            if i == len(b) - 1 and byte == 0x80:
                return False
            return True
    return False


def _may_spend_p2mr_ecc_py(tx) -> bool:
    for txin_w in tx.wit.vtxinwit:
        st = list(txin_w.scriptWitness.stack)
        if len(st) >= 3 and len(st[-1]) > 0 and st[-1][0] == 0x50:
            st = st[:-1]
        if len(st) < 2:
            continue
        ctrl = st[-1]
        if len(ctrl) % 32 != 1:
            continue
        if (ctrl[0] & 0xFE) == 0xC4:
            return True
    return False


def _verify_p2mr_once_py(tx, prevout, *, standard: bool, ecc_disabled: bool, p2mr_active: bool) -> str | None:
    """Clean-room Python verifier mirroring BIP 360 / doc/p2mr-pqc.md consensus & standardness rules."""
    from test_framework.crypto import p521, shrincs
    from test_framework.key import verify_schnorr as secp256k1_verify_schnorr

    spk = bytes(prevout.scriptPubKey)
    assert len(spk) == 34 and spk[0] == 0x52 and spk[1] == 0x20, "expected P2MR witness v2 program"
    program = spk[2:]

    if not p2mr_active:
        if standard:
            return "Witness version reserved for soft-fork upgrades"
        return None

    stack = list(tx.wit.vtxinwit[0].scriptWitness.stack)
    if len(stack) == 0:
        return "Witness program was passed an empty witness"
    if len(stack) < 2:
        return "Witness program hash mismatch"

    annex = None
    if len(stack[-1]) > 0 and stack[-1][0] == 0x50:
        if len(stack) == 2:
            return "Witness program hash mismatch"
        annex = stack.pop()

    control = stack.pop()
    script_bytes = stack.pop()

    if len(control) < 1 or len(control) > 1 + 32 * 128 or (len(control) - 1) % 32 != 0:
        return "Invalid Taproot control block size"
    if (control[0] & 1) == 0:
        return "The lowest bit of the first byte of a P2MR control block must be set"

    leaf_ver = control[0] & 0xFE
    lh = _tapleaf_hash(leaf_ver, script_bytes)
    siblings = [control[1 + 32 * i : 1 + 32 * (i + 1)] for i in range((len(control) - 1) // 32)]
    if _compute_merkle_root(lh, siblings) != program:
        return "Witness program hash mismatch"

    if len(control) == 1:
        if standard:
            return "P2MR script trees of a single leaf are reserved for soft-fork upgrades"
        return None

    if leaf_ver == 0xC2:
        sigver = "P2MR_PQC"
        max_elem = 6000
    elif leaf_ver == 0xC4:
        if ecc_disabled:
            return "The ECC leaf version of P2MR is disabled"
        sigver = "P2MR_ECC"
        max_elem = 520
    else:
        if standard:
            return "Taproot version reserved for soft-fork upgrades"
        return None

    # ExecuteWitnessScript: OP_SUCCESSx scan skipped (none used in our scripts), initial stack checks
    if len(stack) > 1000:
        return "Stack size limit exceeded"
    for elem in stack:
        if len(elem) > max_elem:
            return "Push value size limit exceeded"

    # Parse and execute script subset used in our vectors
    altstack: list[bytes] = []
    pos = 0
    n_script = len(script_bytes)
    require_minimal = standard

    while pos < n_script:
        op = script_bytes[pos]
        pos += 1
        push_data: bytes | None = None
        if 1 <= op <= 75:
            if pos + op > n_script:
                return "Opcode missing or not understood"
            push_data = script_bytes[pos : pos + op]
            pos += op
        elif op == 0x4C:
            if pos + 1 > n_script:
                return "Opcode missing or not understood"
            sz = script_bytes[pos]
            pos += 1
            if pos + sz > n_script:
                return "Opcode missing or not understood"
            push_data = script_bytes[pos : pos + sz]
            pos += sz
        elif op == 0x4D:
            if pos + 2 > n_script:
                return "Opcode missing or not understood"
            sz = struct.unpack("<H", script_bytes[pos : pos + 2])[0]
            pos += 2
            if pos + sz > n_script:
                return "Opcode missing or not understood"
            push_data = script_bytes[pos : pos + sz]
            pos += sz
        elif op == 0x4E:
            if pos + 4 > n_script:
                return "Opcode missing or not understood"
            sz = struct.unpack("<I", script_bytes[pos : pos + 4])[0]
            pos += 4
            if pos + sz > n_script:
                return "Opcode missing or not understood"
            push_data = script_bytes[pos : pos + sz]
            pos += sz
        elif op == 0x00:
            push_data = b""

        if push_data is not None:
            if len(push_data) > max_elem:
                return "Push value size limit exceeded"
            if require_minimal and not _check_minimal_push(push_data, op):
                return "Data push larger than necessary"
            stack.append(push_data)
        elif 0x51 <= op <= 0x60:  # OP_1..OP_16
            stack.append(bytes([op - 0x50]))
        elif op == 0x4F:  # OP_1NEGATE
            stack.append(b"\x81")
        elif op == 0x6B:  # OP_TOALTSTACK
            if len(stack) < 1:
                return "Operation not valid with the current stack size"
            altstack.append(stack.pop())
        elif op == 0x6C:  # OP_FROMALTSTACK
            if len(altstack) < 1:
                return "Operation not valid with the current stack size"
            stack.append(altstack.pop())
        elif op == 0x75:  # OP_DROP
            if len(stack) < 1:
                return "Operation not valid with the current stack size"
            stack.pop()
        elif op == 0x6D:  # OP_2DROP
            if len(stack) < 2:
                return "Operation not valid with the current stack size"
            stack.pop()
            stack.pop()
        elif op == 0x76:  # OP_DUP
            if len(stack) < 1:
                return "Operation not valid with the current stack size"
            stack.append(stack[-1])
        elif op == 0x87:  # OP_EQUAL
            if len(stack) < 2:
                return "Operation not valid with the current stack size"
            b = stack.pop()
            a = stack.pop()
            stack.append(b"\x01" if a == b else b"")
        elif op == 0x9C:  # OP_NUMEQUAL
            if len(stack) < 2:
                return "Operation not valid with the current stack size"
            b = _decode_scriptnum(stack.pop(), require_minimal)
            a = _decode_scriptnum(stack.pop(), require_minimal)
            if a is None or b is None:
                return "Script number overflowed or is non-minimally encoded"
            stack.append(b"\x01" if a == b else b"")
        elif op in (0xAC, 0xBA):  # OP_CHECKSIG / OP_CHECKSIGADD
            is_add = op == 0xBA
            need = 3 if is_add else 2
            if len(stack) < need:
                return "Operation not valid with the current stack size"
            pubkey = stack.pop()
            num = None
            if is_add:
                num = _decode_scriptnum(stack.pop(), require_minimal)
                if num is None:
                    return "Script number overflowed or is non-minimally encoded"
            sig = stack.pop()
            success = len(sig) > 0
            if len(pubkey) == 0:
                return "Empty public key in Tapscript"
            # Classify pubkey
            if sigver == "P2MR_ECC":
                ktype = "KNOWN" if len(pubkey) in (66, 98) else "UNKNOWN"
            else:
                k0 = pubkey[0]
                if k0 == 0x01:
                    ktype = "KNOWN" if len(pubkey) == 49 else "MALFORMED"
                elif k0 == 0x03:
                    ktype = "KNOWN" if len(pubkey) == 115 else "MALFORMED"
                elif k0 == 0x07:
                    ktype = "KNOWN" if len(pubkey) == 147 else "MALFORMED"
                else:
                    ktype = "UNKNOWN"
            if ktype == "MALFORMED":
                return "Public key of a known type has the wrong size"
            if ktype == "UNKNOWN":
                if standard:
                    return "Public key version reserved for soft-fork upgrades"
            elif success:
                # Verify P2MR signature
                if sigver == "P2MR_ECC":
                    hybrid = len(pubkey) == 98
                    p521_pk = pubkey[:66]
                    secp_pk = pubkey[66:] if hybrid else b""
                    key_ver = 0x06 if hybrid else 0
                    base_sz = (64 if hybrid else 0) + 132
                    if len(sig) not in (base_sz, base_sz + 1):
                        return "Invalid signature size for the type of the public key"
                    ht = 0
                    sig_body = sig
                    if len(sig) == base_sz + 1:
                        ht = sig[-1]
                        sig_body = sig[:-1]
                        if ht == 0:
                            return "Invalid Schnorr signature hash type"
                    shrincs_pk = b""
                else:
                    key_ver = pubkey[0]
                    shrincs_pk = pubkey[1:49]
                    p521_pk = pubkey[49:115] if key_ver in (0x03, 0x07) else b""
                    secp_pk = pubkey[115:147] if key_ver == 0x07 else b""
                    if len(sig) == 0:
                        return "Invalid signature size for the type of the public key"
                    ht = sig[-1]
                    sig_body = sig[:-1]
                    if ht == 0:
                        return "Invalid Schnorr signature hash type"
                    ecc_sz = (64 if secp_pk else 0) + (132 if p521_pk else 0)
                    rem = len(sig_body) - ecc_sz
                    if rem < 0 or not (rem == 5777 or (548 <= rem <= 4619)):
                        return "Invalid signature size for the type of the public key"

                # Validate hash_type per BIP 341
                if ht not in (0x00, 0x01, 0x02, 0x03, 0x81, 0x82, 0x83):
                    return "Invalid Schnorr signature hash type"
                if (ht & 0x03) == 0x03 and 0 >= len(tx.vout):
                    return "Invalid Schnorr signature hash type"

                sighash = _p2mr_sighash_raw(tx, prevout, ht, script_bytes, leaf_ver, key_ver)
                secp_sig = sig_body[:64] if secp_pk else b""
                p521_sig = sig_body[len(secp_sig) : len(secp_sig) + (132 if p521_pk else 0)]
                shrincs_sig = sig_body[len(secp_sig) + len(p521_sig) :]

                if secp_pk:
                    if not secp256k1_verify_schnorr(secp_pk, secp_sig, sighash):
                        return "Invalid secp256k1 Schnorr signature of a P2MR hybrid key"
                msg = sighash
                if p521_pk:
                    msg = msg + secp_sig
                    if not p521.verify_schnorr(p521_pk, p521_sig, msg):
                        return "Invalid P-521 Schnorr signature"
                if shrincs_pk:
                    msg = msg + p521_sig
                    if not shrincs.shrincs_verify(msg, shrincs_sig, b"", shrincs_pk):
                        return "Invalid SHRINCS signature"

            if is_add:
                assert num is not None
                stack.append(_encode_scriptnum(num + (1 if success else 0)))
            else:
                stack.append(b"\x01" if success else b"")
        else:
            raise NotImplementedError(f"unsupported opcode {op:#x} in reference verifier")

        if len(stack) + len(altstack) > 1000:
            return "Stack size limit exceeded"

    if len(stack) != 1:
        return "Stack size must be exactly one after execution"
    if not _cast_to_bool(stack[-1]):
        return "Script evaluated without error but finished with a false/empty top stack element"
    return None


def verify_vector_py(tx, prevout) -> dict:
    err_c = _verify_p2mr_once_py(tx, prevout, standard=False, ecc_disabled=False, p2mr_active=True)
    err_s = _verify_p2mr_once_py(tx, prevout, standard=True, ecc_disabled=False, p2mr_active=True)
    err_e = _verify_p2mr_once_py(tx, prevout, standard=False, ecc_disabled=True, p2mr_active=True)
    err_p = _verify_p2mr_once_py(tx, prevout, standard=False, ecc_disabled=False, p2mr_active=False)
    return {
        "consensus_valid": err_c is None,
        "consensus_error": err_c,
        "standard_valid": err_s is None,
        "standard_error": err_s,
        "ecc_disabled_valid": err_e is None,
        "ecc_disabled_error": err_e,
        "pre_p2mr_valid": err_p is None,
        "may_spend_ecc": _may_spend_p2mr_ecc_py(tx),
    }


def build_vectors() -> list[dict]:
    from test_framework import p2mr
    from test_framework.crypto import p521
    from test_framework.script import (
        CScript,
        OP_0,
        OP_1,
        OP_2,
        OP_2DROP,
        OP_3,
        OP_CHECKSIG,
        OP_CHECKSIGADD,
        OP_DROP,
        OP_FALSE,
        OP_NUMEQUAL,
        OP_TOALTSTACK,
        OP_TRUE,
        SIGHASH_ALL,
        SIGHASH_ANYONECANPAY,
        SIGHASH_NONE,
    )
    SIGHASH_ALL_ANYONECANPAY = SIGHASH_ALL | SIGHASH_ANYONECANPAY

    # Deterministic key material (depth=4 UXMSS for fast stateful signing, depth=1 for stateless)
    sk_shrincs_1 = p2mr.ShrincsKey(b"TVS-000052-shrincs-key-1", balanced=False, depth=4)
    sk_shrincs_3 = p2mr.ShrincsKey(b"TVS-000052-shrincs-key-3", balanced=False, depth=4)
    sk_shrincs_7 = p2mr.ShrincsKey(b"TVS-000052-shrincs-key-7", balanced=False, depth=4)
    sk_shrincs_sl = p2mr.ShrincsKey(b"TVS-000052-shrincs-stateless", balanced=False, depth=1)

    p521_sk_3, p521_pk_3 = p521.generate_key(b"TVS-000052-p521-key-3")
    p521_sk_7, p521_pk_7 = p521.generate_key(b"TVS-000052-p521-key-7")
    p521_sk_ecc, p521_pk_ecc = p521.generate_key(b"TVS-000052-p521-key-ecc")

    secp_sk_7, secp_pk_7 = p2mr.generate_secp256k1_key(b"TVS-000052-secp-key-7")

    pk_0x01 = p2mr.pqc_shrincs_pubkey(sk_shrincs_1)
    pk_0x03 = p2mr.pqc_hybrid_pubkey(sk_shrincs_3, p521_pk_3)
    pk_0x07 = p2mr.pqc_hybrid_secp256k1_pubkey(sk_shrincs_7, p521_pk_7, secp_pk_7)
    pk_0x01_sl = p2mr.pqc_shrincs_pubkey(sk_shrincs_sl)
    pk_0x07_sl = p2mr.pqc_hybrid_secp256k1_pubkey(sk_shrincs_sl, p521_pk_7, secp_pk_7)

    raw_vectors: list[dict] = []

    def add_vec(
        vid: str,
        category: str,
        purpose: str,
        tx,
        prevout,
        *,
        meta: dict | None = None,
    ) -> None:
        raw_vectors.append(
            {
                "id": f"TVS-000052/{vid}",
                "category": category,
                "purpose": purpose,
                "tx_obj": tx,
                "prevout_obj": prevout,
                "meta": meta or {},
            }
        )

    # =========================================================================
    # CATEGORY 1: Control-Block Geometry, Parity, Annex & Leaf Versions (25)
    # =========================================================================
    s_true = bytes(CScript([OP_TRUE]))
    s_false = bytes(CScript([OP_FALSE]))
    _, root_m1_c2, sibs_m1_c2 = _make_leaf_branch("c1-m1-c2", 0xC2, s_true, 1)
    cb_m1_c3 = bytes([0xC3]) + sibs_m1_c2[0]

    # 1.1 Witness framing & annex
    add_vec(
        "cb-witness-empty",
        "control-block",
        "empty witness stack for P2MR output must reject with WITNESS_PROGRAM_WITNESS_EMPTY",
        *_make_tx_and_prevout("cb-wit-empty", root_m1_c2, [], amount=101_000),
    )
    add_vec(
        "cb-witness-single",
        "control-block",
        "single-item P2MR witness (no key-path spend) must reject with WITNESS_PROGRAM_MISMATCH",
        *_make_tx_and_prevout("cb-wit-single", root_m1_c2, [s_true], amount=102_000),
    )
    add_vec(
        "cb-annex-two-items",
        "control-block",
        "2-item witness ending with 0x50 annex leaves only 1 item and must reject with WITNESS_PROGRAM_MISMATCH",
        *_make_tx_and_prevout("cb-annex-2", root_m1_c2, [s_true, b"\x50\x01"], amount=103_000),
    )
    add_vec(
        "cb-annex-valid",
        "control-block",
        "valid 3-item P2MR 0xc2 spend carrying a 0x50 annex passes consensus VerifyScript",
        *_make_tx_and_prevout("cb-annex-ok", root_m1_c2, [s_true, cb_m1_c3, b"\x50\xde\xad"], amount=104_000),
    )

    # 1.2 Control block length 0, 1 (m=0), 2..32, 33 (m=1), 34, 4097 (m=128), 4129 (m=129)
    add_vec(
        "cb-len-0",
        "control-block",
        "0-byte control block must reject with TAPROOT_WRONG_CONTROL_SIZE",
        *_make_tx_and_prevout("cb-len-0", root_m1_c2, [s_true, b""]),
    )

    _, root_d0_c2, _ = _make_leaf_branch("c1-d0-c2", 0xC2, s_false, 0)
    add_vec(
        "cb-len-1-depth0-0xc3",
        "control-block",
        "1-byte (m=0) odd control block 0xc3 is anyone-can-spend under consensus (OP_FALSE unexecuted) and discouraged under standard",
        *_make_tx_and_prevout("cb-d0-c3", root_d0_c2, [s_false, bytes([0xC3])], amount=105_000),
    )
    _, root_d0_c4, _ = _make_leaf_branch("c1-d0-c4", 0xC4, s_false, 0)
    add_vec(
        "cb-len-1-depth0-0xc5-ecc-tripwire",
        "control-block",
        "1-byte (m=0) 0xc5 depth-0 spend remains consensus-valid even under SCRIPT_VERIFY_P2MR_ECC_DISABLED while MaySpendP2MREccLeaf is true (FND-000599)",
        *_make_tx_and_prevout("cb-d0-c5", root_d0_c4, [s_false, bytes([0xC5])], amount=106_000),
    )
    add_vec(
        "cb-len-1-depth0-even-0xc2",
        "control-block",
        "1-byte (m=0) even control block 0xc2 (bit-0 clear) must reject with P2MR_CONTROL_BIT before depth-0 bypass",
        *_make_tx_and_prevout("cb-d0-c2", root_d0_c2, [s_false, bytes([0xC2])]),
    )
    add_vec(
        "cb-len-1-depth0-mismatch",
        "control-block",
        "1-byte (m=0) odd 0xc3 with mismatched Merkle root must reject with WITNESS_PROGRAM_MISMATCH",
        *_make_tx_and_prevout("cb-d0-bad", _flip_bit(root_d0_c2, 0), [s_false, bytes([0xC3])]),
    )

    for bad_len in (2, 17, 32, 34):
        add_vec(
            f"cb-len-{bad_len}",
            "control-block",
            f"{bad_len}-byte control block (not 1 + 32m) must reject with TAPROOT_WRONG_CONTROL_SIZE",
            *_make_tx_and_prevout(
                f"cb-len-{bad_len}",
                root_m1_c2,
                [s_true, bytes([0xC3]) + _det_bytes(f"cb-pad-{bad_len}", bad_len - 1)],
            ),
        )

    add_vec(
        "cb-len-33-m1-0xc3-valid",
        "control-block",
        "33-byte (m=1) odd control block 0xc3 executes 0xc2 PQC leaf and succeeds",
        *_make_tx_and_prevout("cb-m1-c3", root_m1_c2, [s_true, cb_m1_c3], amount=107_000, locktime=500_000),
    )
    add_vec(
        "cb-len-33-m1-0xc2-even",
        "control-block",
        "33-byte (m=1) even control block 0xc2 (bit-0 clear) must reject with P2MR_CONTROL_BIT",
        *_make_tx_and_prevout("cb-m1-c2-even", root_m1_c2, [s_true, bytes([0xC2]) + sibs_m1_c2[0]]),
    )

    _, root_m1_c4, sibs_m1_c4 = _make_leaf_branch("c1-m1-c4", 0xC4, s_true, 1)
    add_vec(
        "cb-len-33-m1-0xc5-valid",
        "control-block",
        "33-byte (m=1) odd control block 0xc5 executes 0xc4 ECC leaf (valid normally, disabled under Tripwire)",
        *_make_tx_and_prevout("cb-m1-c5", root_m1_c4, [s_true, bytes([0xC5]) + sibs_m1_c4[0]], amount=108_000),
    )
    add_vec(
        "cb-len-33-m1-0xc4-even",
        "control-block",
        "33-byte (m=1) even control block 0xc4 (bit-0 clear) must reject with P2MR_CONTROL_BIT",
        *_make_tx_and_prevout("cb-m1-c4-even", root_m1_c4, [s_true, bytes([0xC4]) + sibs_m1_c4[0]]),
    )
    add_vec(
        "cb-len-33-m1-bad-root",
        "control-block",
        "33-byte (m=1) odd 0xc3 with 1-bit flip in sibling hash must reject with WITNESS_PROGRAM_MISMATCH",
        *_make_tx_and_prevout("cb-m1-bad-root", root_m1_c2, [s_true, bytes([0xC3]) + _flip_bit(sibs_m1_c2[0], 31)]),
    )

    # m=128 (4097 B) valid maximum depth & m=129 (4129 B) must-reject
    _, root_m128, sibs_m128 = _make_leaf_branch("c1-m128", 0xC2, s_true, 128)
    cb_m128 = bytes([0xC3]) + b"".join(sibs_m128)
    assert len(cb_m128) == 4097
    add_vec(
        "cb-len-4097-m128-valid",
        "control-block",
        "4097-byte (m=128) control block at P2MR_CONTROL_MAX_SIZE boundary with valid 128-step Merkle path passes consensus and standard (FND-029862)",
        *_make_tx_and_prevout("cb-m128", root_m128, [s_true, cb_m128], amount=128_000),
        meta={"control_block_len": 4097, "merkle_depth": 128},
    )
    _, root_m129, sibs_m129 = _make_leaf_branch("c1-m129", 0xC2, s_true, 129)
    cb_m129 = bytes([0xC3]) + b"".join(sibs_m129)
    assert len(cb_m129) == 4129
    add_vec(
        "cb-len-4129-m129-reject",
        "control-block",
        "4129-byte (m=129) control block exceeding P2MR_CONTROL_MAX_SIZE by 1 sibling must reject with TAPROOT_WRONG_CONTROL_SIZE",
        *_make_tx_and_prevout("cb-m129", root_m129, [s_true, cb_m129], amount=129_000),
        meta={"control_block_len": 4129, "merkle_depth": 129},
    )

    # Unknown leaf versions: 0xc0, 0xc6, 0xfe (odd valid / discouraged, even control-bit error)
    for ver, label_ver in ((0xC0, "0xc0"), (0xC6, "0xc6"), (0xFE, "0xfe")):
        _, root_u, sibs_u = _make_leaf_branch(f"c1-ver-{label_ver}", ver, s_false, 1)
        add_vec(
            f"cb-ver-{label_ver}-odd-0x{ver | 1:02x}",
            "control-block",
            f"unknown P2MR leaf version {label_ver} (odd control byte 0x{ver | 1:02x}) succeeds unexecuted under consensus and is discouraged under standard",
            *_make_tx_and_prevout(f"cb-ver-{label_ver}-odd", root_u, [s_false, bytes([ver | 1]) + sibs_u[0]]),
        )
    for ver, label_ver in ((0xC0, "0xc0"), (0xFE, "0xfe")):
        _, root_u, sibs_u = _make_leaf_branch(f"c1-ver-{label_ver}", ver, s_false, 1)
        add_vec(
            f"cb-ver-{label_ver}-even",
            "control-block",
            f"unknown leaf version {label_ver} with bit-0 clear must reject with P2MR_CONTROL_BIT before upgradable-version acceptance",
            *_make_tx_and_prevout(f"cb-ver-{label_ver}-even", root_u, [s_false, bytes([ver]) + sibs_u[0]]),
        )

    # =========================================================================
    # CATEGORY 2: Stack & Push Size Boundaries (22)
    # =========================================================================
    s_drop_true = bytes(CScript([OP_DROP, OP_TRUE]))
    _, root_c4_drop, sibs_c4_drop = _make_leaf_branch("c2-c4-drop", 0xC4, s_drop_true, 1)
    cb_c4_drop = bytes([0xC5]) + sibs_c4_drop[0]
    add_vec(
        "stk-0xc4-wit-520-valid",
        "stack-limits",
        "0xc4 ECC leaf witness item of exactly 520 B (MAX_SCRIPT_ELEMENT_SIZE) passes consensus and standard",
        *_make_tx_and_prevout("c2-c4-wit-520", root_c4_drop, [_det_bytes("w520", 520), s_drop_true, cb_c4_drop]),
    )
    add_vec(
        "stk-0xc4-wit-521-reject",
        "stack-limits",
        "0xc4 ECC leaf witness item of 521 B exceeds MAX_SCRIPT_ELEMENT_SIZE and must reject with PUSH_SIZE",
        *_make_tx_and_prevout("c2-c4-wit-521", root_c4_drop, [_det_bytes("w521", 521), s_drop_true, cb_c4_drop]),
    )

    for sz, vid_suffix, desc in (
        (520, "520-valid", "0xc4 script inline push of 520 B passes MAX_SCRIPT_ELEMENT_SIZE"),
        (521, "521-reject", "0xc4 script inline push of 521 B must reject with PUSH_SIZE"),
    ):
        scr = _push_raw(_det_bytes(f"p{sz}", sz)) + bytes(CScript([OP_DROP, OP_TRUE]))
        _, r, sb = _make_leaf_branch(f"c2-c4-p{sz}", 0xC4, scr, 1)
        add_vec(f"stk-0xc4-push-{vid_suffix}", "stack-limits", desc, *_make_tx_and_prevout(f"c2-c4-p{sz}", r, [scr, bytes([0xC5]) + sb[0]]))

    _, root_c2_drop, sibs_c2_drop = _make_leaf_branch("c2-c2-drop", 0xC2, s_drop_true, 1)
    cb_c2_drop = bytes([0xC3]) + sibs_c2_drop[0]
    for sz, vid_suffix, desc in (
        (521, "521-valid", "0xc2 PQC leaf lifts 520 B cap: 521 B witness item passes consensus and standard"),
        (6000, "6000-valid", "0xc2 PQC leaf witness item of exactly 6000 B (MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE) passes"),
        (6001, "6001-reject", "0xc2 PQC leaf witness item of 6001 B must reject with PUSH_SIZE"),
    ):
        add_vec(
            f"stk-0xc2-wit-{vid_suffix}",
            "stack-limits",
            desc,
            *_make_tx_and_prevout(f"c2-c2-w{sz}", root_c2_drop, [_det_bytes(f"c2w{sz}", sz), s_drop_true, cb_c2_drop]),
        )

    for sz, vid_suffix, desc in (
        (6000, "6000-valid", "0xc2 script inline push of exactly 6000 B passes MAX_P2MR_PQC_SCRIPT_ELEMENT_SIZE"),
        (6001, "6001-reject", "0xc2 script inline push of 6001 B must reject with PUSH_SIZE"),
    ):
        scr = _push_raw(_det_bytes(f"c2p{sz}", sz)) + bytes(CScript([OP_DROP, OP_TRUE]))
        _, r, sb = _make_leaf_branch(f"c2-c2-p{sz}", 0xC2, scr, 1)
        add_vec(f"stk-0xc2-push-{vid_suffix}", "stack-limits", desc, *_make_tx_and_prevout(f"c2-c2-p{sz}", r, [scr, bytes([0xC3]) + sb[0]]))

    # Stateless 0x01 (5777 / 5778 / 5779 B) and stateless 0x07 hybrid (5973 / 5974 / 5975 B)
    s_0x01_sl = bytes(CScript([pk_0x01_sl, OP_CHECKSIG]))
    _, root_0x01_sl, sibs_0x01_sl = _make_leaf_branch("c2-0x01-sl", 0xC2, s_0x01_sl, 1)
    cb_0x01_sl = bytes([0xC3]) + sibs_0x01_sl[0]
    tx_01_base, prev_01_sl = _make_tx_and_prevout("c2-0x01-sl", root_0x01_sl, [b"", s_0x01_sl, cb_0x01_sl], amount=201_000, locktime=10)
    sh_01_sl = _p2mr_sighash_raw(tx_01_base, prev_01_sl, SIGHASH_ALL, s_0x01_sl, 0xC2, 0x01)
    sig_01_sl_valid = p2mr.sign_pqc_shrincs(sk_shrincs_sl, sh_01_sl, SIGHASH_ALL, stateless=True)
    assert len(sig_01_sl_valid) == 5778

    add_vec(
        "stk-0xc2-0x01-stateless-5777-short",
        "stack-limits",
        "0x01 stateless signature of 5777 B (missing 1-byte hash_type -> 5776 B body) must reject with P2MR_SIG_SIZE",
        *_make_tx_and_prevout("c2-0x01-sl", root_0x01_sl, [sig_01_sl_valid[:-1], s_0x01_sl, cb_0x01_sl], amount=201_000, locktime=10),
        meta={"sig_len": 5777},
    )
    add_vec(
        "stk-0xc2-0x01-stateless-5778-valid",
        "stack-limits",
        "0x01 real cryptographic stateless SHRINCS signature of exactly 5778 B (5777 B + 0x01 hash_type) passes consensus and standard",
        *_make_tx_and_prevout("c2-0x01-sl", root_0x01_sl, [sig_01_sl_valid, s_0x01_sl, cb_0x01_sl], amount=201_000, locktime=10),
        meta={"sig_len": 5778},
    )
    add_vec(
        "stk-0xc2-0x01-stateless-5779-long",
        "stack-limits",
        "0x01 stateless signature padded to 5779 B (5778 B body + hash_type) must reject with P2MR_SIG_SIZE",
        *_make_tx_and_prevout("c2-0x01-sl", root_0x01_sl, [sig_01_sl_valid[:-1] + b"\x00\x01", s_0x01_sl, cb_0x01_sl], amount=201_000, locktime=10),
        meta={"sig_len": 5779},
    )

    s_0x07_sl = bytes(CScript([pk_0x07_sl, OP_CHECKSIG]))
    _, root_0x07_sl, sibs_0x07_sl = _make_leaf_branch("c2-0x07-sl", 0xC2, s_0x07_sl, 1)
    cb_0x07_sl = bytes([0xC3]) + sibs_0x07_sl[0]
    tx_07_base, prev_07_sl = _make_tx_and_prevout("c2-0x07-sl", root_0x07_sl, [b"", s_0x07_sl, cb_0x07_sl], amount=207_000, locktime=20)
    sh_07_sl = _p2mr_sighash_raw(tx_07_base, prev_07_sl, SIGHASH_ALL, s_0x07_sl, 0xC2, 0x07)
    sig_07_sl_valid = p2mr.sign_pqc_hybrid_secp256k1(sk_shrincs_sl, p521_sk_7, secp_sk_7, sh_07_sl, SIGHASH_ALL, stateless=True)
    assert len(sig_07_sl_valid) == 5974

    add_vec(
        "stk-0xc2-0x07-stateless-5973-short",
        "stack-limits",
        "0x07 hybrid stateless signature of 5973 B (1 byte short of 64+132+5777+1) must reject with P2MR_SIG_SIZE",
        *_make_tx_and_prevout("c2-0x07-sl", root_0x07_sl, [sig_07_sl_valid[:-2] + b"\x01", s_0x07_sl, cb_0x07_sl], amount=207_000, locktime=20),
        meta={"sig_len": 5973},
    )
    add_vec(
        "stk-0xc2-0x07-stateless-5974-valid",
        "stack-limits",
        "0x07 real cryptographic stateless hybrid signature of exactly 5974 B (max consensus P2MR signature) passes consensus and standard",
        *_make_tx_and_prevout("c2-0x07-sl", root_0x07_sl, [sig_07_sl_valid, s_0x07_sl, cb_0x07_sl], amount=207_000, locktime=20),
        meta={"sig_len": 5974},
    )
    add_vec(
        "stk-0xc2-0x07-stateless-5975-long",
        "stack-limits",
        "0x07 hybrid stateless signature of 5975 B (1 byte over max 5974 B) must reject with P2MR_SIG_SIZE",
        *_make_tx_and_prevout("c2-0x07-sl", root_0x07_sl, [sig_07_sl_valid[:-1] + b"\x00\x01", s_0x07_sl, cb_0x07_sl], amount=207_000, locktime=20),
        meta={"sig_len": 5975},
    )

    # 1000-item stack cap at entry, mid-execution, and combined main+altstack
    s_drop_999 = bytes(CScript([OP_2DROP] * 499 + [OP_DROP]))
    _, root_stk1000, sibs_stk1000 = _make_leaf_branch("c2-stk1000", 0xC2, s_drop_999, 1)
    cb_stk1000 = bytes([0xC3]) + sibs_stk1000[0]
    add_vec(
        "stk-0xc2-entry-1000-valid",
        "stack-limits",
        "0xc2 witness with exactly 1000 initial stack items (MAX_STACK_SIZE) passes after dropping 999 items",
        *_make_tx_and_prevout("c2-e1000", root_stk1000, [b"\x01"] + [b""] * 999 + [s_drop_999, cb_stk1000]),
    )
    add_vec(
        "stk-0xc2-entry-1001-reject",
        "stack-limits",
        "0xc2 witness with 1001 initial stack items exceeds MAX_STACK_SIZE at entry and must reject with STACK_SIZE",
        *_make_tx_and_prevout("c2-e1001", root_stk1000, [b"\x01"] + [b""] * 1000 + [s_drop_999, cb_stk1000]),
    )

    s_mid_1000 = bytes(CScript([OP_1] + [OP_2DROP] * 499 + [OP_DROP]))
    _, root_mid1000, sibs_mid1000 = _make_leaf_branch("c2-mid1000", 0xC2, s_mid_1000, 1)
    cb_mid1000 = bytes([0xC3]) + sibs_mid1000[0]
    add_vec(
        "stk-0xc2-midexec-1000-valid",
        "stack-limits",
        "0xc2 witness with 999 items plus OP_1 reaches exact 1000-item cap mid-execution and passes",
        *_make_tx_and_prevout("c2-m1000", root_mid1000, [b"\x01"] + [b""] * 998 + [s_mid_1000, cb_mid1000]),
    )
    add_vec(
        "stk-0xc2-midexec-1001-reject",
        "stack-limits",
        "0xc2 witness with 1000 items plus OP_1 reaches 1001 items mid-execution and must reject with STACK_SIZE",
        *_make_tx_and_prevout("c2-m1001", root_mid1000, [b"\x01"] + [b""] * 999 + [s_mid_1000, cb_mid1000]),
    )

    s_alt_1001 = bytes(CScript([OP_TOALTSTACK, OP_1, OP_1]))
    _, root_alt1001, sibs_alt1001 = _make_leaf_branch("c2-alt1001", 0xC2, s_alt_1001, 1)
    cb_alt1001 = bytes([0xC3]) + sibs_alt1001[0]
    add_vec(
        "stk-0xc2-altstack-combined-1001-reject",
        "stack-limits",
        "0xc2 script moving 1 of 999 items to altstack then pushing two OP_1s hits stack+altstack=1001 and must reject with STACK_SIZE",
        *_make_tx_and_prevout("c2-a1001", root_alt1001, [b""] * 999 + [s_alt_1001, cb_alt1001]),
    )

    # Non-minimal MINIMALDATA pushes (consensus-valid without SCRIPT_VERIFY_MINIMALDATA, standard-rejected with MINIMALDATA)
    s_nonmin_1 = _push_raw(b"\x01", force_opcode=0x4C)
    _, r_nm1, sb_nm1 = _make_leaf_branch("c2-nm1", 0xC2, s_nonmin_1, 1)
    add_vec(
        "stk-0xc2-nonminimal-pushdata1",
        "stack-limits",
        "non-minimal OP_PUSHDATA1 of 0x01 (should be OP_1) is consensus-valid in 0xc2 and standard-rejected with MINIMALDATA",
        *_make_tx_and_prevout("c2-nm1", r_nm1, [s_nonmin_1, bytes([0xC3]) + sb_nm1[0]]),
    )
    s_nonmin_521 = _push_raw(_det_bytes("nm521", 521), force_opcode=0x4E) + bytes(CScript([OP_DROP, OP_TRUE]))
    _, r_nm521, sb_nm521 = _make_leaf_branch("c2-nm521", 0xC2, s_nonmin_521, 1)
    add_vec(
        "stk-0xc2-nonminimal-pushdata4-521",
        "stack-limits",
        "non-minimal OP_PUSHDATA4 for 521-byte PQC push (should be OP_PUSHDATA2) is consensus-valid and standard-rejected with MINIMALDATA",
        *_make_tx_and_prevout("c2-nm521", r_nm521, [s_nonmin_521, bytes([0xC3]) + sb_nm521[0]]),
    )
    s_nonmin_csa = bytes(CScript([pk_0x01, OP_CHECKSIGADD, OP_0, OP_NUMEQUAL]))
    _, r_nmcsa, sb_nmcsa = _make_leaf_branch("c2-nmcsa", 0xC2, s_nonmin_csa, 1)
    add_vec(
        "stk-0xc2-nonminimal-scriptnum-checksigadd",
        "stack-limits",
        "OP_CHECKSIGADD receiving non-minimal CScriptNum 0x00 accumulator is consensus-valid and standard-rejected with MINIMALDATA",
        *_make_tx_and_prevout("c2-nmcsa", r_nmcsa, [b"", b"\x00", s_nonmin_csa, bytes([0xC3]) + sb_nmcsa[0]]),
    )

    # =========================================================================
    # CATEGORY 3: Mixed 0xc2 Hybrid OP_CHECKSIGADD Thresholds (18)
    # =========================================================================
    # 2-of-3 script: <pk_0x01> OP_CHECKSIG <pk_0x03> OP_CHECKSIGADD <pk_0x07> OP_CHECKSIGADD OP_2 OP_NUMEQUAL
    # Stack order: [sig_0x07, sig_0x03, sig_0x01] (top is sig_0x01)
    s_2of3 = bytes(CScript([pk_0x01, OP_CHECKSIG, pk_0x03, OP_CHECKSIGADD, pk_0x07, OP_CHECKSIGADD, OP_2, OP_NUMEQUAL]))
    _, root_2of3, sibs_2of3 = _make_leaf_branch("c3-2of3", 0xC2, s_2of3, 1)
    cb_2of3 = bytes([0xC3]) + sibs_2of3[0]

    def sign_2of3_legs(label: str, *, amount: int, locktime: int, sequence: int, ht1=SIGHASH_ALL, ht3=SIGHASH_ALL, ht7=SIGHASH_ALL):
        tx0, prev0 = _make_tx_and_prevout(label, root_2of3, [b"", b"", b"", s_2of3, cb_2of3], amount=amount, locktime=locktime, sequence=sequence)
        sh1 = _p2mr_sighash_raw(tx0, prev0, ht1, s_2of3, 0xC2, 0x01)
        sh3 = _p2mr_sighash_raw(tx0, prev0, ht3, s_2of3, 0xC2, 0x03)
        sh7 = _p2mr_sighash_raw(tx0, prev0, ht7, s_2of3, 0xC2, 0x07)
        s1 = p2mr.sign_pqc_shrincs(sk_shrincs_1, sh1, ht1)
        s3 = p2mr.sign_pqc_hybrid(sk_shrincs_3, p521_sk_3, sh3, ht3)
        s7 = p2mr.sign_pqc_hybrid_secp256k1(sk_shrincs_7, p521_sk_7, secp_sk_7, sh7, ht7)
        return s1, s3, s7

    s1_a, s3_a, s7_a = sign_2of3_legs("c3-base", amount=300_000, locktime=850_000, sequence=0xFFFFFFFE)

    add_vec(
        "hyb-2of3-skip-0x01-valid",
        "hybrid-thresholds",
        "mixed 2-of-3 (0x01/0x03/0x07) OP_CHECKSIGADD skipping 0x01 via empty sig with valid 0x03+0x07 passes",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a, s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-skip-0x03-valid",
        "hybrid-thresholds",
        "mixed 2-of-3 (0x01/0x03/0x07) OP_CHECKSIGADD skipping 0x03 via empty sig with valid 0x01+0x07 passes",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a, b"", s1_a, s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-skip-0x07-valid",
        "hybrid-thresholds",
        "mixed 2-of-3 (0x01/0x03/0x07) OP_CHECKSIGADD skipping 0x07 via empty sig with valid 0x01+0x03 passes",
        *_make_tx_and_prevout("c3-base", root_2of3, [b"", s3_a, s1_a, s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )

    s_3of3 = bytes(CScript([pk_0x01, OP_CHECKSIG, pk_0x03, OP_CHECKSIGADD, pk_0x07, OP_CHECKSIGADD, OP_3, OP_NUMEQUAL]))
    _, root_3of3, sibs_3of3 = _make_leaf_branch("c3-3of3", 0xC2, s_3of3, 1)
    cb_3of3 = bytes([0xC3]) + sibs_3of3[0]
    tx_33, prev_33 = _make_tx_and_prevout("c3-3of3", root_3of3, [b"", b"", b"", s_3of3, cb_3of3], amount=333_333, locktime=12345, sequence=0x00000010)
    s1_33 = p2mr.sign_pqc_shrincs(sk_shrincs_1, _p2mr_sighash_raw(tx_33, prev_33, SIGHASH_ALL, s_3of3, 0xC2, 0x01), SIGHASH_ALL)
    s3_33 = p2mr.sign_pqc_hybrid(sk_shrincs_3, p521_sk_3, _p2mr_sighash_raw(tx_33, prev_33, SIGHASH_ALL, s_3of3, 0xC2, 0x03), SIGHASH_ALL)
    s7_33 = p2mr.sign_pqc_hybrid_secp256k1(sk_shrincs_7, p521_sk_7, secp_sk_7, _p2mr_sighash_raw(tx_33, prev_33, SIGHASH_ALL, s_3of3, 0xC2, 0x07), SIGHASH_ALL)
    add_vec(
        "hyb-3of3-all-valid",
        "hybrid-thresholds",
        "mixed 3-of-3 (0x01+0x03+0x07) OP_CHECKSIGADD with all three keys signing passes",
        *_make_tx_and_prevout("c3-3of3", root_3of3, [s7_33, s3_33, s1_33, s_3of3, cb_3of3], amount=333_333, locktime=12345, sequence=0x00000010),
    )

    add_vec(
        "hyb-2of3-only-1-valid-eval-false",
        "hybrid-thresholds",
        "mixed 2-of-3 with only 0x07 signed and two empty skips reaches count 1 != 2 and rejects with EVAL_FALSE",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a, b"", b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )

    # Single-leg 1-bit flips inside mixed 2-of-3
    add_vec(
        "hyb-2of3-0x07-flip-secp256k1",
        "hybrid-thresholds",
        "1-bit flip in ONLY the secp256k1 leg (byte 0) of 0x07 inside mixed 2-of-3 must reject with P2MR_SECP256K1_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [_flip_bit(s7_a, 0), s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x07-flip-p521",
        "hybrid-thresholds",
        "1-bit flip in ONLY the P-521 leg (byte 64) of 0x07 inside mixed 2-of-3 must reject with P521_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [_flip_bit(s7_a, 64), s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x07-flip-shrincs",
        "hybrid-thresholds",
        "1-bit flip in ONLY the SHRINCS leg (byte 220) of 0x07 inside mixed 2-of-3 must reject with SHRINCS_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [_flip_bit(s7_a, 64 + 132 + 24), s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x03-flip-p521",
        "hybrid-thresholds",
        "1-bit flip in ONLY the P-521 leg (byte 0) of 0x03 inside mixed 2-of-3 must reject with P521_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a, _flip_bit(s3_a, 0), b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x03-flip-shrincs",
        "hybrid-thresholds",
        "1-bit flip in ONLY the SHRINCS leg (byte 156) of 0x03 inside mixed 2-of-3 must reject with SHRINCS_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a, _flip_bit(s3_a, 132 + 24), b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x01-flip-shrincs",
        "hybrid-thresholds",
        "1-bit flip in ONLY the SHRINCS signature of 0x01 inside mixed 2-of-3 must reject with SHRINCS_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [b"", s3_a, _flip_bit(s1_a, 24), s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )

    # Trailing hash_type mutations & mixed valid hash_types
    add_vec(
        "hyb-2of3-0x07-hashtype-default-0x00",
        "hybrid-thresholds",
        "trailing hash_type 0x00 (SIGHASH_DEFAULT) on 0x07 PQC signature is forbidden and must reject with SCHNORR_SIG_HASHTYPE",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a[:-1] + b"\x00", s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x07-hashtype-invalid-0x04",
        "hybrid-thresholds",
        "invalid trailing hash_type 0x04 on 0x07 signature must reject with SCHNORR_SIG_HASHTYPE",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a[:-1] + b"\x04", s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x07-hashtype-mismatch-none",
        "hybrid-thresholds",
        "valid SIGHASH_ALL (0x01) 0x07 sig relabeled to SIGHASH_NONE (0x02) fails at first checked leg with P2MR_SECP256K1_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a[:-1] + bytes([SIGHASH_NONE]), s3_a, b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x03-hashtype-mismatch-acp",
        "hybrid-thresholds",
        "valid SIGHASH_ALL (0x01) 0x03 sig relabeled to SIGHASH_ALL|ANYONECANPAY (0x81) fails at P-521 leg with P521_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [s7_a, s3_a[:-1] + bytes([SIGHASH_ALL_ANYONECANPAY]), b"", s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )
    add_vec(
        "hyb-2of3-0x01-hashtype-mismatch-none",
        "hybrid-thresholds",
        "valid SIGHASH_ALL (0x01) 0x01 sig relabeled to SIGHASH_NONE (0x02) fails at SHRINCS leg with SHRINCS_SIG",
        *_make_tx_and_prevout("c3-base", root_2of3, [b"", s3_a, s1_a[:-1] + bytes([SIGHASH_NONE]), s_2of3, cb_2of3], amount=300_000, locktime=850_000, sequence=0xFFFFFFFE),
    )

    _, s3_mix, s7_mix = sign_2of3_legs(
        "c3-mixht",
        amount=310_000,
        locktime=777,
        sequence=0xFFFFFFFC,
        ht1=SIGHASH_ALL,
        ht3=SIGHASH_NONE,
        ht7=SIGHASH_ALL_ANYONECANPAY,
    )
    add_vec(
        "hyb-2of3-mixed-hashtypes-valid",
        "hybrid-thresholds",
        "mixed 2-of-3 with 0x03 signed under SIGHASH_NONE (0x02) and 0x07 signed under SIGHASH_ALL|ANYONECANPAY (0x81) passes",
        *_make_tx_and_prevout("c3-mixht", root_2of3, [s7_mix, s3_mix, b"", s_2of3, cb_2of3], amount=310_000, locktime=777, sequence=0xFFFFFFFC),
    )

    # Malformed pubkey (0x07 prefix, 146 B instead of 147 B) fails even when signature is empty!
    s_malformed_pk = bytes(CScript([pk_0x01, OP_CHECKSIG, pk_0x07[:-1], OP_CHECKSIGADD, OP_1, OP_NUMEQUAL]))
    _, root_mal_pk, sibs_mal_pk = _make_leaf_branch("c3-malpk", 0xC2, s_malformed_pk, 1)
    cb_mal_pk = bytes([0xC3]) + sibs_mal_pk[0]
    tx_mal, prev_mal = _make_tx_and_prevout("c3-malpk", root_mal_pk, [b"", b"", s_malformed_pk, cb_mal_pk], amount=320_000)
    s1_mal = p2mr.sign_pqc_shrincs(sk_shrincs_1, _p2mr_sighash_raw(tx_mal, prev_mal, SIGHASH_ALL, s_malformed_pk, 0xC2, 0x01), SIGHASH_ALL)
    add_vec(
        "hyb-malformed-0x07-pk-empty-sig",
        "hybrid-thresholds",
        "known key prefix 0x07 with truncated 146-byte length fails with P2MR_PUBKEY_SIZE even when skipped with an empty signature",
        *_make_tx_and_prevout("c3-malpk", root_mal_pk, [b"", s1_mal, s_malformed_pk, cb_mal_pk], amount=320_000),
    )

    # =========================================================================
    # CATEGORY 4: WOTS+C Counter & Stateful Header Mutations (12)
    # =========================================================================
    # Use a dedicated depth-4 balanced BXMSS key (all leaves at depth 4, leaf_height = 251)
    sk_wotsc_01 = p2mr.ShrincsKey(b"TVS-000052-wotsc-01", balanced=True, depth=4)
    sk_wotsc_07 = p2mr.ShrincsKey(b"TVS-000052-wotsc-07", balanced=True, depth=4)
    pk_w01 = p2mr.pqc_shrincs_pubkey(sk_wotsc_01)
    pk_w07 = p2mr.pqc_hybrid_secp256k1_pubkey(sk_wotsc_07, p521_pk_7, secp_pk_7)

    s_w01 = bytes(CScript([pk_w01, OP_CHECKSIG]))
    _, root_w01, sibs_w01 = _make_leaf_branch("c4-w01", 0xC2, s_w01, 1)
    cb_w01 = bytes([0xC3]) + sibs_w01[0]
    tx_w01_0, prev_w01 = _make_tx_and_prevout("c4-w01", root_w01, [b"", s_w01, cb_w01], amount=401_000, locktime=401)
    sh_w01 = _p2mr_sighash_raw(tx_w01_0, prev_w01, SIGHASH_ALL, s_w01, 0xC2, 0x01)
    raw_shrincs_w01 = sk_wotsc_01.sign(sh_w01, stateless=False)
    c1_01, cbad_01, c2_01, sig_w01_badsum, sig_w01_c2stale, sig_w01_c2valid = _make_nonminimal_counter_variants(
        sk_wotsc_01, sh_w01, raw_shrincs_w01
    )

    add_vec(
        "wotsc-0x01-valid-minimal-c1",
        "wots-c-counter",
        f"baseline valid stateful 0x01 P2MR spend with minimal WOTS+C sum-240 counter c1={c1_01}",
        *_make_tx_and_prevout("c4-w01", root_w01, [raw_shrincs_w01 + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
        meta={"counter_c1": c1_01, "leaf_depth": 4},
    )
    add_vec(
        "wotsc-0x01-mutated-nonsum240",
        "wots-c-counter",
        f"mutating 2-byte WOTS+C counter from c1={c1_01} to non-sum-240 c_bad={cbad_01} must reject with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w01", root_w01, [sig_w01_badsum + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
        meta={"counter_orig": c1_01, "counter_mutated": cbad_01},
    )
    add_vec(
        "wotsc-0x01-mutated-c2-stale-chains",
        "wots-c-counter",
        f"mutating 2-byte WOTS+C counter from c1={c1_01} to second valid sum-240 counter c2={c2_01} with stale c1 chains passes sum-240 gate but rejects with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w01", root_w01, [sig_w01_c2stale + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
        meta={"counter_c1": c1_01, "counter_c2": c2_01},
    )
    add_vec(
        "wotsc-0x01-resigned-nonminimal-c2-valid",
        "wots-c-counter",
        f"genuinely re-signing 0x01 sighash with non-minimal sum-240 counter c2={c2_01} > c1={c1_01} and matching WOTS+C chains is boundary-accepted by consensus and reference verifiers",
        *_make_tx_and_prevout("c4-w01", root_w01, [sig_w01_c2valid + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
        meta={"counter_c1": c1_01, "counter_c2": c2_01},
    )

    # Same counter mutations inside 0x07 hybrid (valid secp256k1 + valid P-521 + mutated SHRINCS leg)
    s_w07 = bytes(CScript([pk_w07, OP_CHECKSIG]))
    _, root_w07, sibs_w07 = _make_leaf_branch("c4-w07", 0xC2, s_w07, 1)
    cb_w07 = bytes([0xC3]) + sibs_w07[0]
    tx_w07_0, prev_w07 = _make_tx_and_prevout("c4-w07", root_w07, [b"", s_w07, cb_w07], amount=407_000, locktime=407)
    sh_w07 = _p2mr_sighash_raw(tx_w07_0, prev_w07, SIGHASH_ALL, s_w07, 0xC2, 0x07)
    secp_w07 = p2mr.sign_secp256k1(secp_sk_7, sh_w07)
    p521_w07 = p521.sign_schnorr(p521_sk_7, sh_w07 + secp_w07)
    msg_shrincs_w07 = sh_w07 + secp_w07 + p521_w07
    raw_shrincs_w07 = sk_wotsc_07.sign(msg_shrincs_w07, stateless=False)
    c1_07, cbad_07, c2_07, sig_w07_badsum, sig_w07_c2stale, sig_w07_c2valid = _make_nonminimal_counter_variants(
        sk_wotsc_07, msg_shrincs_w07, raw_shrincs_w07
    )

    add_vec(
        "wotsc-0x07-mutated-nonsum240",
        "wots-c-counter",
        f"inside valid 0x07 hybrid witness, mutating SHRINCS WOTS+C counter c1={c1_07} -> non-sum-240 c_bad={cbad_07} passes secp256k1+P-521 and rejects with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w07", root_w07, [secp_w07 + p521_w07 + sig_w07_badsum + b"\x01", s_w07, cb_w07], amount=407_000, locktime=407),
        meta={"counter_orig": c1_07, "counter_mutated": cbad_07},
    )
    add_vec(
        "wotsc-0x07-mutated-c2-stale-chains",
        "wots-c-counter",
        f"inside valid 0x07 hybrid witness, mutating SHRINCS counter c1={c1_07} -> second sum-240 c2={c2_07} with stale chains rejects with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w07", root_w07, [secp_w07 + p521_w07 + sig_w07_c2stale + b"\x01", s_w07, cb_w07], amount=407_000, locktime=407),
        meta={"counter_c1": c1_07, "counter_c2": c2_07},
    )
    add_vec(
        "wotsc-0x07-resigned-nonminimal-c2-valid",
        "wots-c-counter",
        f"inside 0x07 hybrid witness, re-signing SHRINCS leg with non-minimal sum-240 counter c2={c2_07} > c1={c1_07} and matching chains is boundary-accepted",
        *_make_tx_and_prevout("c4-w07", root_w07, [secp_w07 + p521_w07 + sig_w07_c2valid + b"\x01", s_w07, cb_w07], amount=407_000, locktime=407),
        meta={"counter_c1": c1_07, "counter_c2": c2_07},
    )

    # Stateful header & framing mutations inside P2MR 0xc2
    mut_indicator = bytes([raw_shrincs_w01[0] - 1]) + raw_shrincs_w01[1:]
    add_vec(
        "wotsc-0x01-header-indicator-flip",
        "wots-c-counter",
        "decrementing stateful leaf_height indicator (251 -> 250) creates depth/length mismatch inside valid size band and rejects with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w01", root_w01, [mut_indicator + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
    )
    mut_oob_idx = raw_shrincs_w01[:17] + bytes([16]) + raw_shrincs_w01[18:]  # depth=4 -> max leaf_index=15, 16=2^4 OOB
    add_vec(
        "wotsc-0x01-header-leaf-index-oob",
        "wots-c-counter",
        "setting stateful leaf_index=16 (= 2^4) for depth-4 signature triggers range check failure and rejects with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w01", root_w01, [mut_oob_idx + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
    )
    mut_r = _flip_bit(raw_shrincs_w01, 1)
    add_vec(
        "wotsc-0x01-header-R-bitflip",
        "wots-c-counter",
        "1-bit flip in 16-byte stateful randomizer R alters H_msg_sf digest and rejects with SHRINCS_SIG",
        *_make_tx_and_prevout("c4-w01", root_w01, [mut_r + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
    )
    add_vec(
        "wotsc-0x01-stateful-size-547-short",
        "wots-c-counter",
        "547-byte SHRINCS body (+1 B hash_type = 548 B) is 1 byte below STATEFUL_SIGNATURE_SIZE_MIN (548) and rejects with P2MR_SIG_SIZE",
        *_make_tx_and_prevout("c4-w01", root_w01, [raw_shrincs_w01[:547] + b"\x01", s_w01, cb_w01], amount=401_000, locktime=401),
        meta={"shrincs_body_len": 547, "sig_len": 548},
    )
    add_vec(
        "wotsc-0x01-stateful-size-4620-long",
        "wots-c-counter",
        "4620-byte SHRINCS body (+1 B hash_type = 4621 B) is 1 byte above STATEFUL_SIGNATURE_SIZE_MAX (4619) and below 5777, rejecting with P2MR_SIG_SIZE",
        *_make_tx_and_prevout(
            "c4-w01",
            root_w01,
            [raw_shrincs_w01 + b"\x00" * (4620 - len(raw_shrincs_w01)) + b"\x01", s_w01, cb_w01],
            amount=401_000,
            locktime=401,
        ),
        meta={"shrincs_body_len": 4620, "sig_len": 4621},
    )

    return raw_vectors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bitcoin-dev", type=Path, default=DEFAULT_BITCOIN_DEV)
    ap.add_argument("--harness", type=Path, required=True, help="Path to compiled C++ VerifyScript harness")
    ap.add_argument("--out", type=Path, required=True, help="Output vectors.jsonl path")
    args = ap.parse_args()

    _setup_imports(args.bitcoin_dev)
    raw_vecs = build_vectors()

    # Run Lane A (C++ PIN-R4-net-node consensus harness)
    harness_lines = []
    for rv in raw_vecs:
        tx_hex = rv["tx_obj"].serialize_with_witness().hex()
        prev_hex = rv["prevout_obj"].serialize().hex()
        harness_lines.append(f"{rv['id']}\t{tx_hex}\t{prev_hex}\t0\n")

    proc = subprocess.run(
        [str(args.harness)],
        input="".join(harness_lines),
        text=True,
        capture_output=True,
        check=True,
    )
    cpp_results = [json.loads(line) for line in proc.stdout.splitlines()]
    assert len(cpp_results) == len(raw_vecs)

    # Run Lane B (independent Python verifier) and assert 100% agreement on every vector & flag profile
    out_records = []
    mismatches = 0
    for rv, cpp in zip(raw_vecs, cpp_results):
        py = verify_vector_py(rv["tx_obj"], rv["prevout_obj"])
        assert cpp["id"] == rv["id"]
        for k in (
            "consensus_valid",
            "consensus_error",
            "standard_valid",
            "standard_error",
            "ecc_disabled_valid",
            "ecc_disabled_error",
            "pre_p2mr_valid",
            "may_spend_ecc",
        ):
            if cpp[k] != py[k]:
                print(f"MISMATCH on {rv['id']} field {k}: cpp={cpp[k]!r} py={py[k]!r}", file=sys.stderr)
                mismatches += 1

        tx_b64 = base64.b64encode(rv["tx_obj"].serialize_with_witness()).decode("ascii")
        prev_hex = rv["prevout_obj"].serialize().hex()
        rec = {
            "format": "shrincs-vector/1",
            "id": rv["id"],
            "category": rv["category"],
            "function": "p2mr_verify_script",
            "purpose": rv["purpose"],
            "input": {
                "tx_b64": tx_b64,
                "prevouts": [prev_hex],
                "input_index": 0,
            },
            "expected": {
                "consensus_valid": cpp["consensus_valid"],
                "consensus_error": cpp["consensus_error"],
                "standard_valid": cpp["standard_valid"],
                "standard_error": cpp["standard_error"],
                "ecc_disabled_valid": cpp["ecc_disabled_valid"],
                "ecc_disabled_error": cpp["ecc_disabled_error"],
                "pre_p2mr_valid": cpp["pre_p2mr_valid"],
                "may_spend_ecc": cpp["may_spend_ecc"],
            },
            "observed": {
                "node_d8b7845_VerifyScript": "match",
                "python_ref_verifier": "match",
            },
        }
        if rv["meta"]:
            rec["meta"] = rv["meta"]
        out_records.append(rec)

    if mismatches != 0:
        print(f"FATAL: {mismatches} differential mismatches!", file=sys.stderr)
        return 1

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as f:
        for rec in out_records:
            f.write(json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n")

    n_valid = sum(1 for r in out_records if r["expected"]["consensus_valid"])
    n_reject = len(out_records) - n_valid
    n_std_diff = sum(
        1 for r in out_records if r["expected"]["consensus_valid"] != r["expected"]["standard_valid"]
    )
    print(
        f"Generated & dual-verified {len(out_records)} vectors "
        f"({n_valid} consensus-valid, {n_reject} consensus-reject, {n_std_diff} consensus-valid/standard-reject) "
        f"with 0 mismatches -> {args.out}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
