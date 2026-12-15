#!/usr/bin/env python3
"""Clean-room witness/script rule comparator:
shrincsnet/bitcoin-dev@52785a92f vs bip-checkshrincs@d8af116806 / bitcoin-hashcover/bitcoin@a1ccb975db.
"""

MAX_SCRIPT_ELEMENT_SIZE = 520
MAX_SHRINCS_SCRIPT_ELEMENT_SIZE = 6000

COPY_OPS = ("OP_DUP", "OP_2DUP", "OP_3DUP", "OP_OVER", "OP_2OVER", "OP_PICK", "OP_TUCK", "OP_IFDUP")

def eval_bitcoin_dev_52785a92(case):
    """Models shrincsnet/bitcoin-dev@52785a92f src/script/interpreter.cpp L221-224, L598, L877-1044, L2235-2249."""
    kind, size, op = case
    if kind == "initial_stack_drop_true":
        # L2235: if (!large_elements) { check <= 520 } -> skipped completely when OP_CHECKSHRINCS* present
        return ("ACCEPT", "OK (initial stack size unchecked when large_elements=true)")
    if kind == "script_push_drop_true":
        # L598: max_element_size = MaxScriptElementSize(TAPSCRIPT) = 520
        return ("REJECT", "SCRIPT_ERR_PUSH_SIZE") if size > MAX_SCRIPT_ELEMENT_SIZE else ("ACCEPT", "OK")
    if kind == "copy_op_drop_true":
        # L877-1044: IsLarge(TAPSCRIPT, v) rejects > 520 on all 8 copy opcodes
        if op in COPY_OPS and size > MAX_SCRIPT_ELEMENT_SIZE:
            return ("REJECT", "SCRIPT_ERR_LARGE_ELEMENT")
        return ("ACCEPT", "OK")
    if kind == "final_stack_large":
        # L2249: if (IsLarge(TAPSCRIPT, stack.back())) return SCRIPT_ERR_LARGE_ELEMENT
        return ("REJECT", "SCRIPT_ERR_LARGE_ELEMENT") if size > MAX_SCRIPT_ELEMENT_SIZE else ("ACCEPT", "OK")
    raise ValueError(kind)

def eval_bip_checkshrincs(case):
    """Models bip-checkshrincs@d8af116806 L86-95 and bitcoin-hashcover/bitcoin@a1ccb975db interpreter.cpp L501, L1965-1997."""
    kind, size, op = case
    if kind == "initial_stack_drop_true":
        return ("REJECT", "SCRIPT_ERR_PUSH_SIZE") if size > MAX_SHRINCS_SCRIPT_ELEMENT_SIZE else ("ACCEPT", "OK")
    if kind == "script_push_drop_true":
        return ("REJECT", "SCRIPT_ERR_PUSH_SIZE") if size > MAX_SHRINCS_SCRIPT_ELEMENT_SIZE else ("ACCEPT", "OK")
    if kind == "copy_op_drop_true":
        return ("REJECT", "SCRIPT_ERR_PUSH_SIZE") if size > MAX_SHRINCS_SCRIPT_ELEMENT_SIZE else ("ACCEPT", "OK")
    if kind == "final_stack_large":
        return ("REJECT", "SCRIPT_ERR_PUSH_SIZE") if size > MAX_SHRINCS_SCRIPT_ELEMENT_SIZE else ("ACCEPT", "OK")
    raise ValueError(kind)

CASES = [
    ("initial_stack_drop_true", 6001, "OP_DROP"),
    ("initial_stack_drop_true", 65536, "OP_DROP"),
    ("script_push_drop_true", 521, "OP_PUSHDATA2"),
    ("script_push_drop_true", 5778, "OP_PUSHDATA2"),
    ("script_push_drop_true", 6000, "OP_PUSHDATA2"),
    ("copy_op_drop_true", 548, "OP_DUP"),
    ("copy_op_drop_true", 5778, "OP_DUP"),
    ("copy_op_drop_true", 548, "OP_2DUP"),
    ("copy_op_drop_true", 548, "OP_3DUP"),
    ("copy_op_drop_true", 548, "OP_OVER"),
    ("copy_op_drop_true", 548, "OP_2OVER"),
    ("copy_op_drop_true", 548, "OP_PICK"),
    ("copy_op_drop_true", 548, "OP_TUCK"),
    ("copy_op_drop_true", 548, "OP_IFDUP"),
    ("final_stack_large", 548, "FINAL"),
    ("final_stack_large", 6000, "FINAL"),
]

splits_a = 0
splits_b = 0
for case in CASES:
    r_dev = eval_bitcoin_dev_52785a92(case)
    r_bip = eval_bip_checkshrincs(case)
    assert r_dev[0] != r_bip[0], f"Expected split for {case}"
    if r_dev[0] == "ACCEPT":
        splits_a += 1
    else:
        splits_b += 1
    print(f"{case[0]:24s} size={case[1]:5d} op={case[2]:12s} | bitcoin-dev={r_dev[0]:6s} ({r_dev[1]}) | bip-checkshrincs={r_bip[0]:6s} ({r_bip[1]})")

print(f"\nSUMMARY: {len(CASES)} consensus splits verified ({splits_a} bitcoin-dev ACCEPT / BIP REJECT, {splits_b} BIP ACCEPT / bitcoin-dev REJECT)")
