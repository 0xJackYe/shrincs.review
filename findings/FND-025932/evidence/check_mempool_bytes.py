#!/usr/bin/env python3
"""Clean-room size calculation for a P2WSH spend with unexecuted sigops.

This does not import or execute any upstream code. It serializes one synthetic
transaction with the consensus serialization and applies the formulas in
src/policy/policy.cpp (GetSigOpsAdjustedWeight/GetVirtualTransactionSize) and
src/script/script.cpp (GetSigOpCount). It is not a network test.
"""
import hashlib

# Script: OP_FALSE OP_IF <20 x OP_CHECKMULTISIG> OP_ENDIF OP_TRUE
witness_script = bytes([0x00, 0x63] + [0xAE] * 20 + [0x68, 0x51])
assert len(witness_script) == 24


def varint(n):
    assert n < 253
    return bytes([n])


def push(data):
    assert len(data) < 76
    return bytes([len(data)]) + data


# One synthetic input. The outpoint is a placeholder; this script only sizes the
# serialization, it does not claim the transaction exists on a chain.
prevout = bytes(32) + (0).to_bytes(4, "little")
script_sig = b""
sequence = bytes.fromhex("ffffffff")
# Output pays 90,000 sat to P2WSH(OP_TRUE).
p2wsh_true = bytes([0x00, 0x20]) + hashlib.sha256(b"\x51").digest()
value = (90_000).to_bytes(8, "little")
output = value + varint(len(p2wsh_true)) + p2wsh_true
# Witness stack has exactly the P2WSH witness script.
witness = varint(1) + push(witness_script)

version = (2).to_bytes(4, "little", signed=True)
locktime = bytes(4)
stripped = (
    version
    + varint(1)
    + prevout
    + varint(len(script_sig))
    + script_sig
    + sequence
    + varint(1)
    + output
    + locktime
)
serialized = (
    version
    + bytes([0x00, 0x01])
    + varint(1)
    + prevout
    + varint(len(script_sig))
    + script_sig
    + sequence
    + varint(1)
    + output
    + witness
    + locktime
)
# Consensus weight is stripped_size * 3 + total_size, where total_size
# includes the 2-byte segwit marker/flag and the witness serialization.
weight = len(stripped) * 3 + len(serialized)
bip141_vsize = (weight + 3) // 4
# The spent output must be P2WSH of the witness script above.
funding_program = bytes([0x00, 0x20]) + hashlib.sha256(witness_script).digest()
# Each OP_CHECKMULTISIG counts as 20 sigops because no OP_N immediately precedes it.
sigop_cost = 20 * 20
bytes_per_sigop = 20
adjusted_weight = max(weight, sigop_cost * bytes_per_sigop)
adjusted_vsize = (adjusted_weight + 3) // 4
# Standardness bounds from src/policy/policy.h.
assert len(stripped) >= 65  # MIN_STANDARD_TX_NONWITNESS_SIZE
assert weight <= 400_000  # MAX_STANDARD_TX_WEIGHT
assert sigop_cost <= 16_000  # MAX_STANDARD_TX_SIGOPS_COST
assert len(witness_script) <= 3_600  # MAX_STANDARD_P2WSH_SCRIPT_SIZE
assert len(witness_script) <= 80  # MAX_STANDARD_P2WSH_STACK_ITEM_SIZE
assert len(funding_program) == 34
print(f"funding_scriptPubKey={funding_program.hex()}")
print(f"witness_script_len={len(witness_script)}")
print(f"stripped_size={len(stripped)}")
print(f"witness_size={len(witness)}")
print(f"serialized_size={len(serialized)}")
print(f"weight={weight}")
print(f"sigop_cost={sigop_cost}")
print(f"bip141_vsize={bip141_vsize}")
print(f"adjusted_vsize={adjusted_vsize}")
print(f"reported_bytes_increase={adjusted_vsize}")
print(f"documented_bip141_increase={bip141_vsize}")
assert (len(stripped), len(witness), weight, bip141_vsize, adjusted_vsize) == (
    94,
    26,
    404,
    101,
    2000,
)