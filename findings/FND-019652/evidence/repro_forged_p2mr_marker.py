#!/usr/bin/env python3
"""Clean-room reproduction of shrincsnet/bdk-dev (88a2202a) forged p2mr
proprietary leaf-script markers on non-P2MR inputs triggering early psbt_prevouts
and psbt_sighash_type errors in sign_p521 and sign_pqc.

Mirrors src/p2mr/mod.rs L224-229 (has_leaves), L325-332 (sign_p521),
and L413-419 (sign_pqc), plus src/shrincs/sighash.rs L86-125.
"""
from dataclasses import dataclass, field

PSBT_P2MR_PREFIX = b"p2mr"
PSBT_P2MR_LEAF_SCRIPT_SUBTYPE = 0x00

class MissingPrevout(Exception): pass
class InvalidSighashType(Exception): pass

@dataclass
class PsbtInput:
    witness_utxo: bytes | None = None
    sighash_type: int | None = None
    proprietary: dict[tuple[bytes, int, bytes], bytes] = field(default_factory=dict)
    finalized: bool = False

def has_leaves(inp: PsbtInput) -> bool:
    return any(p == PSBT_P2MR_PREFIX and st == PSBT_P2MR_LEAF_SCRIPT_SUBTYPE for (p, st, _) in inp.proprietary)

def psbt_prevouts(inputs: list[PsbtInput]) -> list[bytes]:
    out = []
    for i, inp in enumerate(inputs):
        if inp.witness_utxo is None:
            raise MissingPrevout(f"input {i} missing prevout")
        out.append(inp.witness_utxo)
    return out

def psbt_sighash_type(inp: PsbtInput) -> int:
    if inp.sighash_type is None:
        return 0x00
    if inp.sighash_type not in (0x00, 0x01, 0x02, 0x03, 0x81, 0x82, 0x83):
        raise InvalidSighashType(f"invalid taproot sighash {inp.sighash_type:#x}")
    return inp.sighash_type

def main():
    forged_key = (PSBT_P2MR_PREFIX, PSBT_P2MR_LEAF_SCRIPT_SUBTYPE, b"")
    psbt_a = [
        PsbtInput(witness_utxo=b"\x00\x14" + b"\x11" * 20, proprietary={forged_key: b""}),
        PsbtInput(witness_utxo=b"\x52\x20" + b"\x22" * 32, proprietary={forged_key: b"real"}),
        PsbtInput(witness_utxo=None),
    ]
    try:
        for idx, inp in enumerate(psbt_a):
            if inp.finalized or not has_leaves(inp):
                continue
            psbt_prevouts(psbt_a)
            psbt_sighash_type(inp)
        raise AssertionError("expected MissingPrevout")
    except MissingPrevout as e:
        msg_a = str(e)

    psbt_b = [
        PsbtInput(witness_utxo=b"\x52\x20" + b"\x22" * 32, proprietary={forged_key: b"real"}),
        PsbtInput(witness_utxo=b"\x00\x14" + b"\x11" * 20, sighash_type=0x04, proprietary={forged_key: b""}),
    ]
    burned_b = 0
    try:
        for idx, inp in enumerate(psbt_b):
            if inp.finalized or not has_leaves(inp):
                continue
            prevouts = psbt_prevouts(psbt_b)
            psbt_sighash_type(inp)
            if prevouts[idx].startswith(b"\x52\x20"):
                burned_b += 1
        raise AssertionError("expected InvalidSighashType")
    except InvalidSighashType as e:
        msg_b = str(e)
    assert burned_b == 1

    print("PASS: Forged b'p2mr'/0x00 proprietary markers on non-P2MR inputs bypass has_leaves():")
    print(f"  - Scenario A (early MissingPrevout on non-P2MR input 0): {msg_a}")
    print(f"  - Scenario B (InvalidSighashType on non-P2MR input 1 after burning {burned_b} P2MR leaf): {msg_b}")

if __name__ == "__main__":
    main()
