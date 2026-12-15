#!/usr/bin/env python3
"""
Clean-room verification of P2MR weight growth and fee-bump underweighting
for foreign inputs in shrincsnet/bdk-dev (88a2202a).
"""

# Witness item sizes (in bytes) from bdk-dev / bitcoin-dev P2MR 0xc2 leaf:
# Standard single-sig pure SHRINCS script: <49-byte type-0x01 key> OP_CHECKSIG
SCRIPT_BYTES = 1 + 49 + 1  # 51 bytes (OP_PUSHBYTES_49 + key + OP_CHECKSIG)
CONTROL_BLOCK_BYTES = 33   # 1-byte leaf version/parity (0xc2) + 32-byte Merkle sibling (2-leaf tree)

# SHRINCS signature sizes (excluding 1-byte sighash trailer):
# Depth-1 stateful minimum (SHRINCS_STATEFUL_MIN = 548) + 1B sighash = 549 bytes
# Stateless P2MR PQC max (MAX_SIGNATURE_SIZE = 5777) + 1B sighash = 5778 bytes
STATEFUL_SIG_WITNESS_BYTES = 549
STATELESS_SIG_WITNESS_BYTES = 5778

def compact_size_len(n: int) -> int:
    if n < 0xfd:
        return 1
    if n <= 0xffff:
        return 3
    if n <= 0xffffffff:
        return 5
    return 9

def serialized_witness_wu(stack_items_lengths: list[int]) -> int:
    """
    Witness weight units counted by bitcoin::Weight::from_wu_usize(
        serialize(&txin.script_sig).len() * 4 + serialize(&txin.witness).len()
    ) for empty script_sig (VarInt(0) = 1 byte -> 4 WU canceled or fixed;
    in Witness only, each byte is 1 WU).
    """
    total_bytes = compact_size_len(len(stack_items_lengths))
    for item_len in stack_items_lengths:
        total_bytes += compact_size_len(item_len) + item_len
    return total_bytes

def main() -> None:
    old_wit_wu = serialized_witness_wu([
        STATEFUL_SIG_WITNESS_BYTES,
        SCRIPT_BYTES,
        CONTROL_BLOCK_BYTES,
    ])
    new_wit_wu = serialized_witness_wu([
        STATELESS_SIG_WITNESS_BYTES,
        SCRIPT_BYTES,
        CONTROL_BLOCK_BYTES,
    ])
    delta_wu = new_wit_wu - old_wit_wu
    assert old_wit_wu == 639, f"Expected 639 WU, got {old_wit_wu}"
    assert new_wit_wu == 5868, f"Expected 5868 WU, got {new_wit_wu}"
    assert delta_wu == 5229, f"Expected 5229 WU delta, got {delta_wu}"

    # Verify with 1-input collaborative RBF tx:
    # Assume 1 P2MR local input already budgeted for stateless (or 1 P2WPKH local input = 107 WU witness),
    # 1 foreign P2MR depth-1 input, 1 P2MR output (43 B non-witness -> 172 WU) + change (172 WU).
    # Non-witness base weight per input = (32+4+1+4)*4 = 164 WU, header/locktime = (4+1+1+4)*4 + 2 (segwit marker/flag) = 42 WU.
    base_wu = 42 + 2 * 164 + 2 * 172  # 42 + 328 + 344 = 714 WU
    local_sat_wu = 108  # P2WPKH witness
    built_wu = base_wu + local_sat_wu + old_wit_wu  # 1461 WU
    actual_wu = base_wu + local_sat_wu + new_wit_wu  # 6690 WU
    target_feerate_sat_per_vb = 10
    target_vbytes = (built_wu + 3) // 4
    actual_vbytes = (actual_wu + 3) // 4
    paid_fee_sat = target_vbytes * target_feerate_sat_per_vb
    effective_feerate = paid_fee_sat / actual_vbytes

    print(f"Old foreign witness WU: {old_wit_wu} WU")
    print(f"New foreign witness WU: {new_wit_wu} WU")
    print(f"Unbudgeted weight growth per foreign SHRINCS input: +{delta_wu} WU (+{delta_wu/4:.2f} vB)")
    print(f"Example tx: budgeted={built_wu} WU ({target_vbytes} vB, fee={paid_fee_sat} sat @ 10 sat/vB) "
          f"vs actual={actual_wu} WU ({actual_vbytes} vB -> {effective_feerate:.2f} sat/vB)")

if __name__ == "__main__":
    main()
