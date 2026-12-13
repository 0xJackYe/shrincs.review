#!/usr/bin/env python3
"""Clean-room verification of bdk-dev psbt_prevouts vs PsbtUtils::get_utxo_for mismatch.

Reproduces:
  1. Prevout extraction divergence between bdk-dev src/shrincs/sighash.rs::psbt_prevouts
     (L86-105) and src/psbt/mod.rs::PsbtUtils::get_utxo_for (L54-68) across all three
     contradictory (witness_utxo, non_witness_utxo) modes.
  2. Exact BIP 341/342 P2MR TapSighash (key_version 0x00 and 0x01) divergence between
     the witness_utxo chosen by psbt_prevouts and the genuine prevout proven by
     non_witness_utxo, for both 2-input (mixed SegWit v0 + P2MR) and 1-input PSBTs.
  3. Concrete NIST P-521 Schnorr signature (per bitcoin-dev doc/p2mr-pqc.md L167-179)
     that passes verify_finalized_psbt_input's psbt_prevouts digest while failing
     consensus verification against the real prevout from non_witness_utxo.

Pure Python standard library only; no upstream binaries or code executed.
"""

import hashlib
import struct
from dataclasses import dataclass
from typing import List, Optional, Tuple

# --- NIST P-521 (secp521r1) parameters (SEC 2 section 2.6.1) ---
P521_P = (1 << 521) - 1
P521_A = P521_P - 3
P521_B = int(
    "0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef1"
    "09e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b50"
    "3f00",
    16,
)
P521_N = int(
    "01ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
    "fffa51868783bf2f966b7fcc0148f709a5d03bb5c9b8899c47aebb6fb71e9138"
    "6409",
    16,
)
P521_GX = int(
    "00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d"
    "3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5"
    "bd66",
    16,
)
P521_GY = int(
    "011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e"
    "662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd1"
    "6650",
    16,
)
P521_G = (P521_GX, P521_GY)


def ec_add(p1: Optional[Tuple[int, int]], p2: Optional[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2:
        if (y1 + y2) % P521_P == 0:
            return None
        lam = ((3 * x1 * x1 + P521_A) * pow(2 * y1, P521_P - 2, P521_P)) % P521_P
    else:
        lam = ((y2 - y1) * pow((x2 - x1) % P521_P, P521_P - 2, P521_P)) % P521_P
    x3 = (lam * lam - x1 - x2) % P521_P
    y3 = (lam * (x1 - x3) - y1) % P521_P
    return (x3, y3)


def ec_mul(k: int, pt: Tuple[int, int]) -> Optional[Tuple[int, int]]:
    res = None
    addend: Optional[Tuple[int, int]] = pt
    k %= P521_N
    while k:
        if k & 1:
            res = ec_add(res, addend)
        addend = ec_add(addend, addend)
        k >>= 1
    return res


def p521_lift_x(x_bytes: bytes) -> Optional[Tuple[int, int]]:
    if len(x_bytes) != 66:
        return None
    x = int.from_bytes(x_bytes, "big")
    if x >= P521_P:
        return None
    rhs = (pow(x, 3, P521_P) - 3 * x + P521_B) % P521_P
    y = pow(rhs, (P521_P + 1) // 4, P521_P)
    if (y * y) % P521_P != rhs:
        return None
    if y & 1:
        y = P521_P - y
    return (x, y)


def p521_tagged_hash(tag: str, *parts: bytes) -> bytes:
    th = hashlib.sha512(tag.encode()).digest()
    h = hashlib.sha512(th + th)
    for part in parts:
        h.update(part)
    return h.digest()


def p521_sign(sk_int: int, msg: bytes, aux: bytes = b"\x00" * 32) -> Tuple[bytes, bytes]:
    pt = ec_mul(sk_int, P521_G)
    assert pt is not None
    d = (P521_N - sk_int) if (pt[1] & 1) else sk_int
    pk = pt[0].to_bytes(66, "big")
    t = p521_tagged_hash("P521Schnorr/aux", d.to_bytes(66, "big"), aux)
    hi = p521_tagged_hash("P521Schnorr/nonce", b"\x00", t, pk, msg)
    lo = p521_tagged_hash("P521Schnorr/nonce", b"\x01", t, pk, msg)
    k = int.from_bytes(hi + lo, "big") % P521_N
    assert k != 0
    r_pt = ec_mul(k, P521_G)
    assert r_pt is not None
    if r_pt[1] & 1:
        k = P521_N - k
    r_bytes = r_pt[0].to_bytes(66, "big")
    e = int.from_bytes(p521_tagged_hash("P521Schnorr/challenge", r_bytes, pk, msg), "big")
    s = (k + e * d) % P521_N
    return pk, r_bytes + s.to_bytes(66, "big")


def p521_verify(pk_bytes: bytes, sig: bytes, msg: bytes) -> bool:
    if len(pk_bytes) != 66 or len(sig) != 132:
        return False
    P = p521_lift_x(pk_bytes)
    if P is None:
        return False
    r_bytes, s_bytes = sig[:66], sig[66:]
    r = int.from_bytes(r_bytes, "big")
    s = int.from_bytes(s_bytes, "big")
    if r >= P521_P or s >= P521_N:
        return False
    e = int.from_bytes(p521_tagged_hash("P521Schnorr/challenge", r_bytes, pk_bytes, msg), "big")
    neg_p = (P[0], P521_P - P[1])
    R = ec_add(ec_mul(s, P521_G), ec_mul(e, neg_p))
    if R is None or (R[1] & 1) != 0:
        return False
    return R[0] == r


# --- Minimal Bitcoin serialization & BIP 341/342 P2MR TapSighash ---
def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def dsha256(data: bytes) -> bytes:
    return sha256(sha256(data))


def tagged_sha256(tag: str, data: bytes) -> bytes:
    th = sha256(tag.encode())
    return sha256(th + th + data)


def compact_size(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


@dataclass(frozen=True)
class TxOut:
    value: int
    script_pubkey: bytes

    def serialize(self) -> bytes:
        return struct.pack("<q", self.value) + compact_size(len(self.script_pubkey)) + self.script_pubkey


@dataclass(frozen=True)
class TxIn:
    prev_txid: bytes  # internal byte order (32 bytes)
    prev_vout: int
    script_sig: bytes = b""
    sequence: int = 0xFFFFFFFD

    def serialize(self) -> bytes:
        return (
            self.prev_txid
            + struct.pack("<I", self.prev_vout)
            + compact_size(len(self.script_sig))
            + self.script_sig
            + struct.pack("<I", self.sequence)
        )


@dataclass(frozen=True)
class Transaction:
    version: int
    inputs: List[TxIn]
    outputs: List[TxOut]
    locktime: int = 0

    def serialize_legacy(self) -> bytes:
        out = struct.pack("<i", self.version)
        out += compact_size(len(self.inputs))
        for txin in self.inputs:
            out += txin.serialize()
        out += compact_size(len(self.outputs))
        for txout in self.outputs:
            out += txout.serialize()
        out += struct.pack("<I", self.locktime)
        return out

    def txid(self) -> bytes:
        return dsha256(self.serialize_legacy())


@dataclass
class PsbtInput:
    witness_utxo: Optional[TxOut] = None
    non_witness_utxo: Optional[Transaction] = None


@dataclass
class Psbt:
    unsigned_tx: Transaction
    inputs: List[PsbtInput]


# Exact transcription of bdk-dev src/psbt/mod.rs::validated_non_witness_prevout + get_utxo_for (L23-68)
def validated_non_witness_prevout(inp: PsbtInput, prev_txid: bytes, prev_vout: int) -> Optional[TxOut]:
    if inp.non_witness_utxo is None:
        return None
    if inp.non_witness_utxo.txid() != prev_txid:
        return None
    if prev_vout >= len(inp.non_witness_utxo.outputs):
        return None
    return inp.non_witness_utxo.outputs[prev_vout]


def bdk_get_utxo_for(psbt: Psbt, idx: int) -> Optional[TxOut]:
    if idx >= len(psbt.inputs) or idx >= len(psbt.unsigned_tx.inputs):
        return None
    inp = psbt.inputs[idx]
    txin = psbt.unsigned_tx.inputs[idx]
    if inp.witness_utxo is not None and inp.non_witness_utxo is not None:
        nw = validated_non_witness_prevout(inp, txin.prev_txid, txin.prev_vout)
        if nw is None or inp.witness_utxo != nw:
            return None
        return inp.witness_utxo
    if inp.non_witness_utxo is not None:
        return validated_non_witness_prevout(inp, txin.prev_txid, txin.prev_vout)
    if inp.witness_utxo is not None:
        return inp.witness_utxo
    return None


# Exact transcription of bdk-dev src/shrincs/sighash.rs::psbt_prevouts (L86-105)
def bdk_psbt_prevouts(psbt: Psbt) -> Optional[List[TxOut]]:
    out: List[TxOut] = []
    for i, txin in enumerate(psbt.unsigned_tx.inputs):
        if i >= len(psbt.inputs):
            return None
        inp = psbt.inputs[i]
        if inp.witness_utxo is not None:
            out.append(inp.witness_utxo)
            continue
        nw = validated_non_witness_prevout(inp, txin.prev_txid, txin.prev_vout)
        if nw is None:
            return None
        out.append(nw)
    return out


def p2mr_tap_sighash(
    tx: Transaction,
    input_index: int,
    prevouts: List[TxOut],
    leaf_hash: bytes,
    key_version: int,
    sighash_type: int = 0x01,  # SIGHASH_ALL
) -> bytes:
    assert len(prevouts) == len(tx.inputs)
    sha_prevouts = sha256(
        b"".join(ti.prev_txid + struct.pack("<I", ti.prev_vout) for ti in tx.inputs)
    )
    sha_amounts = sha256(b"".join(struct.pack("<q", po.value) for po in prevouts))
    sha_scriptpubkeys = sha256(
        b"".join(compact_size(len(po.script_pubkey)) + po.script_pubkey for po in prevouts)
    )
    sha_sequences = sha256(b"".join(struct.pack("<I", ti.sequence) for ti in tx.inputs))
    sha_outputs = sha256(b"".join(o.serialize() for o in tx.outputs))

    data = bytearray()
    data.append(0x00)  # epoch
    data.append(sighash_type)
    data += struct.pack("<i", tx.version)
    data += struct.pack("<I", tx.locktime)
    data += sha_prevouts
    data += sha_amounts
    data += sha_scriptpubkeys
    data += sha_sequences
    data += sha_outputs
    data.append(0x02)  # spend_type: ext_flag=1, no annex
    data += struct.pack("<I", input_index)
    # BIP 342 extension: tapleaf_hash (32) || key_version (1) || codesep_pos (4)
    data += leaf_hash
    data.append(key_version)
    data += struct.pack("<I", 0xFFFFFFFF)
    return tagged_sha256("TapSighash", bytes(data))


def main() -> None:
    # Build deterministic P-521 key and 2-leaf P2MR output (0xc4 ECC + 0xc2 PQC)
    sk_p521 = 0x123456789ABCDEF0123456789ABCDEF0123456789ABCDEF0123456789ABCDEF
    pk_p521, _ = p521_sign(sk_p521, b"init")
    # Leaf 1 (0xc4): <66-byte P-521 pk> OP_CHECKSIG
    ecc_leaf_script = bytes([0x42]) + pk_p521 + bytes([0xAC])
    ecc_leaf_hash = tagged_sha256(
        "TapLeaf", bytes([0xC4]) + compact_size(len(ecc_leaf_script)) + ecc_leaf_script
    )
    # Leaf 2 (0xc2): <49-byte 0x01||48B SHRINCS pk> OP_CHECKSIG
    shrincs_pk = bytes([0x11]) * 48
    pqc_leaf_script = bytes([0x31, 0x01]) + shrincs_pk + bytes([0xAC])
    pqc_leaf_hash = tagged_sha256(
        "TapLeaf", bytes([0xC2]) + compact_size(len(pqc_leaf_script)) + pqc_leaf_script
    )
    a, b = sorted([ecc_leaf_hash, pqc_leaf_hash])
    merkle_root = tagged_sha256("TapBranch", a + b)
    p2mr_spk = bytes([0x52, 0x20]) + merkle_root

    # Genuine funding tx for Input 0 (SegWit v0 P2WPKH, 100,000 satoshis)
    p2wpkh_spk = bytes([0x00, 0x14]) + bytes(range(20))
    prev_tx_0 = Transaction(
        version=2,
        inputs=[TxIn(b"\xaa" * 32, 0)],
        outputs=[TxOut(100_000, p2wpkh_spk)],
    )
    prev_tx_1 = Transaction(
        version=2,
        inputs=[TxIn(b"\xbb" * 32, 0)],
        outputs=[TxOut(50_000, p2mr_spk)],
    )
    recipient_spk = bytes([0x00, 0x14]) + bytes([0xEE] * 20)

    # Spending transaction with 2 inputs: [SegWit v0, P2MR]
    spend_tx = Transaction(
        version=2,
        inputs=[TxIn(prev_tx_0.txid(), 0), TxIn(prev_tx_1.txid(), 0)],
        outputs=[TxOut(140_000, recipient_spk)],
    )

    # --- Case 1: Value mismatch between witness_utxo (10,000) and non_witness_utxo (100,000) ---
    tampered_utxo_0 = TxOut(10_000, p2wpkh_spk)
    real_utxo_0 = prev_tx_0.outputs[0]
    real_utxo_1 = prev_tx_1.outputs[0]

    psbt_mismatch = Psbt(
        unsigned_tx=spend_tx,
        inputs=[
            PsbtInput(witness_utxo=tampered_utxo_0, non_witness_utxo=prev_tx_0),
            PsbtInput(witness_utxo=real_utxo_1, non_witness_utxo=None),
        ],
    )
    assert bdk_get_utxo_for(psbt_mismatch, 0) is None
    psbt_prevs = bdk_psbt_prevouts(psbt_mismatch)
    assert psbt_prevs == [tampered_utxo_0, real_utxo_1]

    # --- Case 2: Wrong non_witness_utxo txid alongside witness_utxo ---
    wrong_tx = Transaction(version=2, inputs=[TxIn(b"\xcc" * 32, 0)], outputs=[TxOut(999_999, p2wpkh_spk)])
    psbt_wrong_txid = Psbt(
        unsigned_tx=spend_tx,
        inputs=[
            PsbtInput(witness_utxo=real_utxo_0, non_witness_utxo=wrong_tx),
            PsbtInput(witness_utxo=real_utxo_1, non_witness_utxo=None),
        ],
    )
    assert bdk_get_utxo_for(psbt_wrong_txid, 0) is None
    assert bdk_psbt_prevouts(psbt_wrong_txid) == [real_utxo_0, real_utxo_1]

    # --- Case 3: Out-of-bounds vout in non_witness_utxo alongside witness_utxo ---
    oob_tx = Transaction(
        version=2,
        inputs=[TxIn(prev_tx_0.txid(), 3), TxIn(prev_tx_1.txid(), 0)],
        outputs=[TxOut(140_000, recipient_spk)],
    )
    psbt_oob_vout = Psbt(
        unsigned_tx=oob_tx,
        inputs=[
            PsbtInput(witness_utxo=real_utxo_0, non_witness_utxo=prev_tx_0),
            PsbtInput(witness_utxo=real_utxo_1, non_witness_utxo=None),
        ],
    )
    assert bdk_get_utxo_for(psbt_oob_vout, 0) is None
    assert bdk_psbt_prevouts(psbt_oob_vout) == [real_utxo_0, real_utxo_1]

    # --- Sighash & P-521 signature split for Input 1 (2-input mixed tx, Case 1) ---
    sighash_psbt_ecc = p2mr_tap_sighash(spend_tx, 1, psbt_prevs, ecc_leaf_hash, key_version=0x00, sighash_type=0x01)
    sighash_real_ecc = p2mr_tap_sighash(
        spend_tx, 1, [real_utxo_0, real_utxo_1], ecc_leaf_hash, key_version=0x00, sighash_type=0x01
    )
    assert sighash_psbt_ecc != sighash_real_ecc

    sighash_psbt_pqc = p2mr_tap_sighash(spend_tx, 1, psbt_prevs, pqc_leaf_hash, key_version=0x01, sighash_type=0x01)
    sighash_real_pqc = p2mr_tap_sighash(
        spend_tx, 1, [real_utxo_0, real_utxo_1], pqc_leaf_hash, key_version=0x01, sighash_type=0x01
    )
    assert sighash_psbt_pqc != sighash_real_pqc

    _, sig_ecc = p521_sign(sk_p521, sighash_psbt_ecc)
    assert p521_verify(pk_p521, sig_ecc, sighash_psbt_ecc) is True
    assert p521_verify(pk_p521, sig_ecc, sighash_real_ecc) is False

    # --- Also verify 1-input P2MR PSBT with contradicting witness_utxo & non_witness_utxo ---
    single_tx = Transaction(
        version=2,
        inputs=[TxIn(prev_tx_1.txid(), 0)],
        outputs=[TxOut(40_000, recipient_spk)],
    )
    tampered_p2mr = TxOut(5_000, p2mr_spk)
    psbt_single = Psbt(
        unsigned_tx=single_tx,
        inputs=[PsbtInput(witness_utxo=tampered_p2mr, non_witness_utxo=prev_tx_1)],
    )
    assert bdk_get_utxo_for(psbt_single, 0) is None
    single_prevs = bdk_psbt_prevouts(psbt_single)
    assert single_prevs == [tampered_p2mr]
    sh_single_psbt = p2mr_tap_sighash(single_tx, 0, single_prevs, ecc_leaf_hash, key_version=0x00, sighash_type=0x01)
    sh_single_real = p2mr_tap_sighash(single_tx, 0, [real_utxo_1], ecc_leaf_hash, key_version=0x00, sighash_type=0x01)
    assert sh_single_psbt != sh_single_real
    _, sig_single = p521_sign(sk_p521, sh_single_psbt)
    assert p521_verify(pk_p521, sig_single, sh_single_psbt) is True
    assert p521_verify(pk_p521, sig_single, sh_single_real) is False

    print("PASS: All 3 mismatch modes + 2-input and 1-input P2MR sighash/signature splits verified.")
    print(f"p2mr_spk:               {p2mr_spk.hex()}")
    print(f"ecc_leaf_hash:          {ecc_leaf_hash.hex()}")
    print(f"pqc_leaf_hash:          {pqc_leaf_hash.hex()}")
    print(f"2-in sighash (psbt):    {sighash_psbt_ecc.hex()}")
    print(f"2-in sighash (real):    {sighash_real_ecc.hex()}")
    print(f"2-in pqc sh  (psbt):    {sighash_psbt_pqc.hex()}")
    print(f"2-in pqc sh  (real):    {sighash_real_pqc.hex()}")
    print(f"1-in sighash (psbt):    {sh_single_psbt.hex()}")
    print(f"1-in sighash (real):    {sh_single_real.hex()}")
    print(f"p521_verify(psbt):      True  (verify_finalized_psbt_input accepts)")
    print(f"p521_verify(consensus): False (node & verify_p2mr_input reject)")


if __name__ == "__main__":
    main()
