#!/usr/bin/env python3
"""
Clean-room Bitcoin Script opcode counter and ExtData::threshold model for
shrincsnet/rust-miniscript-dev (commit 5365f5e14b8cd98ed564e226441faf93ed03565c).

Models the sorting and off-by-one bugs in ExtData::threshold
(src/miniscript/types/extra_props.rs:841, 860, 873, 881-904, 1003-1006):
  - ops_count_sat_vec sorts ascending by sat_minus_dissat and sums the first
    i <= k entries without .rev(), selecting the k+1 lowest-op branches instead
    of the k highest-op branches.

Constructs a concrete wsh(thresh(5, ...)) descriptor with 20 s:d:v:after(1)
branches (ops.sat = 0, ops.nsat = 0) and 5 s:d:v:multi(10, ...) branches
(ops.sat = 10, ops.nsat = 0):
  - Witness script size (~1,955 B) < 3,600 B standardness limit.
  - Witness stack items (76) < 100 standardness limit.
  - Buggy ExtData::threshold computes ops.sat = 0 (first 6 after(1) branches),
    so ops.count + ops.sat = 169 <= 201 (passes Miniscript::from_ast / Wsh::new).
  - Satisfying the 5 multi(10) branches executes 169 + 50 = 219 consensus ops
    (> 201 SegWit v0 MAX_OPS_PER_SCRIPT limit).
"""

MAX_OPS_PER_SCRIPT = 201


def ext_sdv_after(has_swap=True):
    # after(1): <1> OP_CLTV -> ops.count=1, ops.sat=0, ops.nsat=None
    # v:after(1): + OP_VERIFY -> ops.count=2
    # d:v:after(1): OP_DUP OP_IF ... OP_ENDIF -> ops.count=5, ops.nsat=0
    # s:d:v:after(1): + OP_SWAP -> ops.count=6 (first child omits s:, ops.count=5)
    return {
        "name": "s:d:v:after(1)" if has_swap else "d:v:after(1)",
        "pk_cost": 10 + (1 if has_swap else 0),
        "ops_count": 5 + (1 if has_swap else 0),
        "ops_sat": 0,
        "ops_nsat": 0,
        "sat_stack_elems": 1,
        "dissat_stack_elems": 1,
    }


def ext_sdv_multi10():
    # multi(10, ...): ops.count=1 (OP_CHECKMULTISIG), ops.sat=10, has_free_verify=True
    # v:multi(10): free verify -> ops.count=1, ops.sat=10
    # d:v:multi(10): +3 static ops, ops.nsat=0
    # s:d:v:multi(10): +1 static op (OP_SWAP)
    return {
        "name": "s:d:v:multi(10,...)",
        "pk_cost": 10 * 34 + 3 + 3 + 1,
        "ops_count": 1 + 3 + 1,
        "ops_sat": 10,
        "ops_nsat": 0,
        "sat_stack_elems": 11,
        "dissat_stack_elems": 1,
    }


def sat_minus_dissat(item):
    return item[0] - item[1]


def evaluate_threshold(k, subs):
    n = len(subs)
    # thresh static ops: sum(sub.ops.count) + (n - 1) OP_ADD + 1 OP_EQUAL
    static_ops = sum(s["ops_count"] for s in subs) + (n - 1) + 1
    script_bytes = sum(s["pk_cost"] for s in subs) + (n - 1) + 2

    # Buggy ops_count_sat_vec calculation in extra_props.rs:894-904:
    # sorts ascending without .rev() and checks `if i <= k`
    ops_vec = [(s["ops_sat"], s["ops_nsat"]) for s in subs]
    ops_vec.sort(key=sat_minus_dissat)
    buggy_sat = sum(
        sat if i <= k else nsat for i, (sat, nsat) in enumerate(ops_vec)
    )

    # True worst-case ops_sat when picking k branches with highest (sat - nsat)
    true_vec = sorted(
        [(s["ops_sat"], s["ops_nsat"]) for s in subs],
        key=sat_minus_dissat,
        reverse=True,
    )
    true_sat = sum(
        sat if i < k else nsat for i, (sat, nsat) in enumerate(true_vec)
    )
    return static_ops, script_bytes, buggy_sat, true_sat


def main():
    k = 5
    subs = [ext_sdv_after(has_swap=False)] + [
        ext_sdv_after(has_swap=True) for _ in range(19)
    ] + [ext_sdv_multi10() for _ in range(5)]

    static_ops, script_bytes, buggy_sat, true_sat = evaluate_threshold(k, subs)
    buggy_total = static_ops + buggy_sat
    true_total = static_ops + true_sat
    witness_items = 20 * 1 + 5 * 11 + 1  # +1 for witnessScript

    print(f"thresh(k={k}, 20 x (s:)d:v:after(1), 5 x s:d:v:multi(10))")
    print(f"Estimated witnessScript bytes:       {script_bytes} (< 3600 standardness)")
    print(f"Witness stack items (incl. script):  {witness_items} (< 100 standardness)")
    print(f"Static script ops (ops.count):       {static_ops}")
    print(f"Buggy ExtData::threshold ops.sat:    {buggy_sat}")
    print(f"Buggy total (ops.count + ops.sat):   {buggy_total} <= {MAX_OPS_PER_SCRIPT} (accepted!)")
    print(f"True worst-case dynamic ops.sat:     {true_sat}")
    print(f"True consensus execution op count:   {true_total} > {MAX_OPS_PER_SCRIPT} (consensus-invalid!)")
    assert script_bytes < 3600
    assert witness_items < 100
    assert buggy_total <= MAX_OPS_PER_SCRIPT
    assert true_total > MAX_OPS_PER_SCRIPT


if __name__ == "__main__":
    main()
