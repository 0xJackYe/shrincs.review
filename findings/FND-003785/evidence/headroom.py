#!/usr/bin/env python3
"""Varops headroom of shrincs-gsr stage 5 spends in transactions with many inputs.

Own arithmetic, MIT. Standard library only; reads nothing and runs no node.
Cost prices are transcribed from bitcoin-gsr/bitcoin at 1ef816318a879fa3ef0746ad89460789c658d9e2:
  src/script/varops.h   WordSpan, WriteCost, HashBlockSpan, HashCost, TxSelectCost, BUDGET_PER_WEIGHT_UNIT
  src/script/op_tx.cpp  Eval (charges), VisitResults (selected values), SerializeCollated (layout)
  src/script/interpreter.cpp  GetVaropsFunding, GetTransactionVaropsBudget
The anchors are the measured rows 5a and 5b of gsr/results.json in bitcoin-gsr/shrincs-gsr at
83ec6cc7f2028736796c44b8cb67019930792ebb (one input, one 43-byte output).
Usage: python3 -I headroom.py
"""
WS = lambda b: (b + 7) // 8 * 8          # WordSpan
HBS = lambda b: (b + 72) // 64 * 64      # HashBlockSpan


def optx_sha256(in_spks, out_spks):
    """Charges of `00570b222f03 TX SHA256` that depend on the transaction, for one input.

    Selected values: version, locktime, input count; 5 per input (txid, index, amount,
    scriptPubKey, sequence); output count; 2 per output; input index, annex, tapleaf hash.
    Collated bytes: 4+4+4, 49+len(spk) per input, 4, 9+len(spk) per output, 4, 1 (empty annex), 32.
    """
    k = 3 + 5 * len(in_spks) + 1 + 2 * len(out_spks) + 3
    size = 12 + sum(49 + s for s in in_spks) + 4 + sum(9 + s for s in out_spks) + 4 + 1 + 32
    return (1550 + 620 * k) + (800 + 7 * WS(size)) + (50 + 40 * HBS(size)), size, k


REF = optx_sha256([34], [34])[0]                        # the measured shape: one input, one output
ROW = {"5a": (10_752_192, 1069), "5b": (55_791_913, 6364)}  # varops, serialized witness bytes
OTHER = {"keypath": (34, 4 * 41 + 66), "p2wpkh": (22, 4 * 41 + 108)}  # prevout spk bytes, input weight


def compact(n):
    return 1 if n < 253 else 3


def spend(gsr, others=0, kind="keypath", outputs=1):
    """Weight, budget and charges of a transaction with GSR inputs `gsr` ('5a'/'5b'),
    `others` inputs that do not fund the budget, and `outputs` 43-byte outputs."""
    o_spk, o_weight = OTHER[kind]
    n = len(gsr) + others
    out_spks = [34] * outputs
    base = 4 + compact(n) + 41 * n + compact(outputs) + 43 * outputs + 4
    weight = 4 * base + 2 + sum(ROW[g][1] for g in gsr) + others * (o_weight - 4 * 41)
    budget = 10_000 * (weight - others * o_weight) - 500_000 * len(gsr)
    delta = optx_sha256([34] * len(gsr) + [o_spk] * others, out_spks)[0] - REF
    return weight, budget, sum(ROW[g][0] + delta for g in gsr)


def first_overrun(make, start, stop):
    for x in range(start, stop):
        w, b, c = make(x)
        if c > b:
            return x, w, b, c
    return None


if __name__ == "__main__":
    for g, budget in (("5a", 13_970_000), ("5b", 66_920_000)):
        w, b, c = spend([g])
        assert (b, c) == (budget, ROW[g][0]), g
        print(f"anchor {g}: weight {w} WU, budget {b:,}, varops {c:,} (matches results.json)")
    for n in (1, 2, 50, 100, 150, 156, 157, 200, 324):
        w, b, c = spend(["5a"] * n)
        print(f"{n:3} x 5a, 1 output: weight {w:7,} WU  budget {b:>15,}  varops {c:>15,}  left {b - c:>13,}")
    for m in (1, 2, 10):
        x = first_overrun(lambda n: spend(["5a"] * n, outputs=m), 1, 400)
        print(f"5a inputs only, {m} outputs: first overrun at {x[0]} inputs, {x[1]:,} WU")
    x = first_overrun(lambda n: spend(["5b"] * n), 1, 2000)
    print(f"5b inputs only, 1 output: first overrun at {x[0]} inputs, {x[1]:,} WU (the 400,000 WU cap allows 61)")
    for g in ("5a", "5b"):
        for kind in ("keypath", "p2wpkh"):
            x = first_overrun(lambda j: spend([g], j, kind), 0, 3000)
            print(f"one {g} input + {x[0]} {kind} inputs, 1 output: first overrun, {x[1]:,} WU")
