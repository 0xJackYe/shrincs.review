#!/usr/bin/env python3
"""Clean-room verification of bdk-dev Wallet::complete_transaction rejecting foreign P2MR UTXOs.

Models the exact predicate divergence in shrincsnet/bdk-dev @ 88a2202a87c4cce92db474c5c0c4997ada2d4cab:
  - src/descriptor/mod.rs::DescriptorMeta::is_taproot (L416-418) returns true for DescriptorType::Mr.
  - src/wallet/mod.rs::Wallet::get_psbt_input (L2065-2070) therefore populates witness_utxo only
    and omits non_witness_utxo for local P2MR outputs.
  - src/wallet/mod.rs::Wallet::build_fee_bump (L1576-1584) populates witness_utxo for any witness
    version (including v2 P2MR) when only the foreign TxOut was registered via insert_txout.
  - src/wallet/mod.rs::Wallet::complete_transaction (L2008-2018) checks script_pubkey.is_p2tr()
    (witness v1 only), rejecting foreign P2MR inputs with MissingNonWitnessUtxo unless
    only_witness_utxo is enabled.

Pure Python standard library only; no upstream binaries or code executed.
"""

import hashlib
from dataclasses import dataclass
from typing import Optional


def sha256(data: bytes) -> bytes:
    return hashlib.sha256(data).digest()


def tagged_sha256(tag: str, data: bytes) -> bytes:
    th = sha256(tag.encode())
    return sha256(th + th + data)


def compact_size(n: int) -> bytes:
    assert n < 0xFD
    return bytes([n])


# rust-bitcoin Script::is_p2tr: len == 34 && [0] == OP_PUSHNUM_1 (0x51) && [1] == OP_PUSHBYTES_32 (0x20)
def is_p2tr(spk: bytes) -> bool:
    return len(spk) == 34 and spk[0] == 0x51 and spk[1] == 0x20


# rust-miniscript-dev src/descriptor/mr.rs::is_p2mr (L841-844): len == 34 && [0] == 0x52 && [1] == 0x20
def is_p2mr(spk: bytes) -> bool:
    return len(spk) == 34 and spk[0] == 0x52 and spk[1] == 0x20


# rust-bitcoin Script::witness_version (BIP 141 / BIP 341 / BIP 360)
def witness_version(spk: bytes) -> Optional[int]:
    if not (4 <= len(spk) <= 42):
        return None
    op = spk[0]
    if op == 0x00:
        ver = 0
    elif 0x51 <= op <= 0x60:
        ver = op - 0x50
    else:
        return None
    if spk[1] != len(spk) - 2:
        return None
    return ver


@dataclass
class TxOut:
    value: int
    script_pubkey: bytes


@dataclass
class PsbtInput:
    witness_utxo: Optional[TxOut] = None
    non_witness_utxo: Optional[bytes] = None


# Exact model of src/descriptor/mod.rs:416-418 + src/wallet/mod.rs:2065-2070
def wallet_get_psbt_input(desc_type: str, prevout: TxOut, prev_tx: bytes, only_witness_utxo: bool) -> PsbtInput:
    desc_is_taproot = desc_type in ("Tr", "Mr")
    desc_is_witness = desc_type in ("Wpkh", "ShWpkh", "Wsh", "ShWsh")
    inp = PsbtInput()
    if desc_is_witness or desc_is_taproot:
        inp.witness_utxo = prevout
    if (not desc_is_taproot) and ((not desc_is_witness) or (not only_witness_utxo)):
        inp.non_witness_utxo = prev_tx
    return inp


# Exact model of src/wallet/mod.rs:1576-1598 (build_fee_bump foreign input with only insert_txout)
def build_fee_bump_foreign_input(prev_txout: TxOut, prev_tx: Optional[bytes]) -> PsbtInput:
    wit_utxo = prev_txout if witness_version(prev_txout.script_pubkey) is not None else None
    assert wit_utxo is not None or prev_tx is not None
    return PsbtInput(witness_utxo=wit_utxo, non_witness_utxo=prev_tx)


# Exact model of src/wallet/mod.rs:2008-2019 (complete_transaction foreign UTXO guard)
def complete_transaction_foreign_check(foreign_input: PsbtInput, only_witness_utxo: bool) -> str:
    is_taproot = (
        is_p2tr(foreign_input.witness_utxo.script_pubkey)
        if foreign_input.witness_utxo is not None
        else False
    )
    if (not is_taproot) and (not only_witness_utxo) and (foreign_input.non_witness_utxo is None):
        return "Err(CreateTxError::MissingNonWitnessUtxo)"
    return "Ok(psbt)"


def main() -> None:
    # Build concrete 2-leaf P2MR scriptPubKey and P2TR scriptPubKey
    shrincs_pk = bytes([0x11]) * 48
    p521_pk = bytes([0x00, 0xC6]) + bytes([0x22]) * 64
    pqc_script = bytes([0x31, 0x01]) + shrincs_pk + bytes([0xAC])
    ecc_script = bytes([0x42]) + p521_pk + bytes([0xAC])
    h_pqc = tagged_sha256("TapLeaf", bytes([0xC2]) + compact_size(len(pqc_script)) + pqc_script)
    h_ecc = tagged_sha256("TapLeaf", bytes([0xC4]) + compact_size(len(ecc_script)) + ecc_script)
    a, b = sorted([h_pqc, h_ecc])
    p2mr_root = tagged_sha256("TapBranch", a + b)
    p2mr_spk = bytes([0x52, 0x20]) + p2mr_root
    p2tr_spk = bytes([0x51, 0x20]) + bytes([0x33]) * 32

    assert is_p2mr(p2mr_spk) is True
    assert is_p2tr(p2mr_spk) is False
    assert witness_version(p2mr_spk) == 2
    assert is_p2tr(p2tr_spk) is True
    assert witness_version(p2tr_spk) == 1

    # Workflow 1: Wallet A produces psbt::Input via get_psbt_input(only_witness_utxo=false);
    # Wallet B passes it to add_foreign_utxo() and calls finish(only_witness_utxo=false).
    p2mr_input = wallet_get_psbt_input("Mr", TxOut(50_000, p2mr_spk), b"<prev_tx>", only_witness_utxo=False)
    p2tr_input = wallet_get_psbt_input("Tr", TxOut(50_000, p2tr_spk), b"<prev_tx>", only_witness_utxo=False)
    assert p2mr_input.witness_utxo is not None and p2mr_input.non_witness_utxo is None
    assert p2tr_input.witness_utxo is not None and p2tr_input.non_witness_utxo is None

    res_p2mr = complete_transaction_foreign_check(p2mr_input, only_witness_utxo=False)
    res_p2tr = complete_transaction_foreign_check(p2tr_input, only_witness_utxo=False)
    assert res_p2mr == "Err(CreateTxError::MissingNonWitnessUtxo)"
    assert res_p2tr == "Ok(psbt)"

    # Workflow 2: build_fee_bump on a tx with a foreign P2MR output registered via insert_txout
    bump_p2mr = build_fee_bump_foreign_input(TxOut(50_000, p2mr_spk), prev_tx=None)
    bump_p2tr = build_fee_bump_foreign_input(TxOut(50_000, p2tr_spk), prev_tx=None)
    assert complete_transaction_foreign_check(bump_p2mr, only_witness_utxo=False) == "Err(CreateTxError::MissingNonWitnessUtxo)"
    assert complete_transaction_foreign_check(bump_p2tr, only_witness_utxo=False) == "Ok(psbt)"

    print("PASS: Foreign P2MR UTXO rejection verified for both add_foreign_utxo and build_fee_bump.")
    print(f"p2mr_spk:                       {p2mr_spk.hex()}")
    print(f"is_p2mr(p2mr_spk):              True")
    print(f"is_p2tr(p2mr_spk):              False")
    print(f"get_psbt_input(Mr).non_wit:     None")
    print(f"complete_transaction(Mr):       {res_p2mr}")
    print(f"complete_transaction(Tr):       {res_p2tr}")


if __name__ == "__main__":
    main()
