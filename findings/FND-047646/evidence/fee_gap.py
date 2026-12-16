#!/usr/bin/env python3
# Stdlib-only arithmetic for FND-047646. Reproduces the witness-size formulas of
# bdk-hashcover miniscript 6db34cb1 src/descriptor/mr.rs (leaf_script_size L292-300,
# leaf_max_satisfaction_size L302-307, leaf_witness_size_parts L309-318) for the leaf
# multi_mr(1, ECC, SHRINCS) at depth 0, and compares the wallet's p2mr_ecc_spend estimate
# with the witness built when only the SHRINCS key signs.

def varint(n):
    return 1 if n < 0xfd else 3 if n <= 0xffff else 5

def script_len():
    keys = (1 + 32 + 1) + (1 + 48 + 1)   # ECC key push + op, SHRINCS key push + op
    return keys + 1 + 1                   # OP_1 (k) + OP_NUMEQUAL

def witness(sat_len, depth=0, elems=2):
    s, cb = script_len(), 1 + 32 * depth
    return (varint(elems + 2) - varint(0)) + sat_len + varint(s) + s + varint(cb) + cb

def est_sat():                            # weight_to_satisfy_with_keys(0, is_secp256k1)
    sizes = sorted([varint(65) + 65, varint(0) + 0], reverse=True)
    return sum(sizes[:1]) + (len(sizes) - 1)

def shrincs_sat(sig):                     # MrLeaf::satisfy with only the SHRINCS signature
    return 1 + varint(sig) + sig          # empty ECC item + SHRINCS item

BASE_NONWIT = 4 + 1 + 41 + 1 + (8 + 1 + 34) + 4   # 1 input, 1 P2MR output
def tx_weight(wit):
    return 4 * BASE_NONWIT + 2 + 1 + wit           # marker/flag, item count, witness

MIN_RELAY_SAT_PER_KVB = 100                        # DEFAULT_MIN_RELAY_TX_FEE

est_w = tx_weight(witness(est_sat()))
print("estimate: witness %d WU, tx %d WU, %d vB" % (witness(est_sat()), est_w, -(-est_w // 4)))
for label, sig in (("stateless", 5777), ("stateful max", 4619), ("stateful min", 548)):
    w = tx_weight(witness(shrincs_sat(sig)))
    vb = -(-w // 4)
    for target in (1, 2, 5):
        fee = -(-est_w * target * 250 // 1000)     # sat/vB -> sat/kwu, rounded up
        rate = fee / vb
        floor = MIN_RELAY_SAT_PER_KVB * vb / 1000
        print("%-13s sig %4d B: witness +%d WU, tx %d vB, target %d sat/vB -> fee %d sat, %.3f sat/vB, min relay %.1f sat -> %s"
              % (label, sig, witness(shrincs_sat(sig)) - witness(est_sat()), vb, target, fee, rate, floor,
                 "below" if fee < floor else "above"))
