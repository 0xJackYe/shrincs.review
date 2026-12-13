#!/usr/bin/env python3
"""Clean-room verifier for P2MR activation off-by-one between RPCs and mempool checks.

Models the exact deployment-height checks at PIN-R1-net-node
(shrincsnet/bitcoin-dev @ d8b78453361927175ce9c3c4465bd9294659f26a):
  - DeploymentActiveAt(block_index, H): block_index.nHeight >= H
  - DeploymentActiveAfter(tip, H): (tip.nHeight + 1) >= H
  - getdeploymentinfo (src/rpc/blockchain.cpp L1339-1343, L1543): DeploymentActiveAfter
  - getp2mrtripwireinfo (src/rpc/blockchain.cpp L1611, L1628): DeploymentActiveAfter
  - GetBlockScriptFlags (src/validation.cpp L2312-2320): DeploymentActiveAt
  - MemPoolAccept::PolicyScriptChecks (src/validation.cpp L1140-1147):
      * P2MR uses GetBlockScriptFlags(*Tip) -> DeploymentActiveAt(*Tip)  [OFF BY ONE]
      * HashCover uses DeploymentActiveAfter(Tip)                        [NEXT BLOCK]
  - MemPoolAccept::ConsensusScriptChecks (src/validation.cpp L1186-1194):
      * Uses GetBlockScriptFlags(*Tip) -> DeploymentActiveAt(*Tip)       [OFF BY ONE]
  - Chainstate::ConnectBlock (src/validation.cpp L2519):
      * Uses GetBlockScriptFlags(*pindex) where pindex.nHeight == Tip.nHeight + 1
"""

SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM = 1 << 12
SCRIPT_VERIFY_P2MR = 1 << 21
SCRIPT_VERIFY_P2MR_ECC_DISABLED = 1 << 22
SCRIPT_VERIFY_CHECKSHRINCS = 1 << 23
SCRIPT_VERIFY_P2MR_TAPSCRIPT = 1 << 24

STANDARD_SCRIPT_VERIFY_FLAGS = SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM
P2MR_SCRIPT_VERIFY_FLAGS = SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_P2MR_ECC_DISABLED
HASHCOVER_SCRIPT_VERIFY_FLAGS = SCRIPT_VERIFY_CHECKSHRINCS | SCRIPT_VERIFY_P2MR_TAPSCRIPT


def deployment_active_at(height: int, activation_height: int) -> bool:
    return height >= activation_height


def deployment_active_after(tip_height: int, activation_height: int) -> bool:
    return (tip_height + 1) >= activation_height


def get_block_script_flags(block_height: int, p2mr_h: int, hc_h: int) -> int:
    """Mirror of src/validation.cpp L2312-2322."""
    flags = 0
    if deployment_active_at(block_height, p2mr_h):
        flags |= SCRIPT_VERIFY_P2MR
    if deployment_active_at(block_height, hc_h):
        flags |= HASHCOVER_SCRIPT_VERIFY_FLAGS
    return flags


def simulate_at_tip(tip_height: int, p2mr_h: int, hc_h: int, *, fixed: bool = False) -> dict:
    # RPCs (src/rpc/blockchain.cpp L1341, L1628)
    rpc_getdeploymentinfo_p2mr = deployment_active_after(tip_height, p2mr_h)
    rpc_getp2mrtripwireinfo_active = deployment_active_after(tip_height, p2mr_h)

    # Next block consensus flags (ConnectBlock on block tip_height + 1, L2519)
    next_block_flags = get_block_script_flags(tip_height + 1, p2mr_h, hc_h)

    if not fixed:
        # Baseline src/validation.cpp L1140-1147
        policy_flags = STANDARD_SCRIPT_VERIFY_FLAGS | (
            get_block_script_flags(tip_height, p2mr_h, hc_h) & P2MR_SCRIPT_VERIFY_FLAGS
        )
        if deployment_active_after(tip_height, hc_h):
            policy_flags |= HASHCOVER_SCRIPT_VERIFY_FLAGS
        # Baseline src/validation.cpp L1186
        consensus_mempool_flags = get_block_script_flags(tip_height, p2mr_h, hc_h)
    else:
        # Fixed: both PolicyScriptChecks and ConsensusScriptChecks use next-block flags (tip_height + 1)
        policy_flags = STANDARD_SCRIPT_VERIFY_FLAGS
        if deployment_active_after(tip_height, p2mr_h):
            policy_flags |= SCRIPT_VERIFY_P2MR
        if deployment_active_after(tip_height, hc_h):
            policy_flags |= HASHCOVER_SCRIPT_VERIFY_FLAGS
        consensus_mempool_flags = next_block_flags

    # Mempool admission of a valid P2MR spend (VerifyWitnessProgram L2242, L2300-2302)
    mempool_accepts_p2mr = bool(policy_flags & SCRIPT_VERIFY_P2MR)
    mempool_p2mr_err = "OK" if mempool_accepts_p2mr else "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"

    return {
        "tip": tip_height,
        "next_block": tip_height + 1,
        "rpc_tripwire_active": rpc_getp2mrtripwireinfo_active,
        "rpc_deploy_p2mr_active": rpc_getdeploymentinfo_p2mr,
        "next_block_enforces_p2mr": bool(next_block_flags & SCRIPT_VERIFY_P2MR),
        "mempool_accepts_p2mr": mempool_accepts_p2mr,
        "mempool_p2mr_err": mempool_p2mr_err,
        "policy_has_hashcover": bool(policy_flags & HASHCOVER_SCRIPT_VERIFY_FLAGS),
        "consensus_mempool_has_hashcover": bool(consensus_mempool_flags & HASHCOVER_SCRIPT_VERIFY_FLAGS),
    }


def main() -> None:
    P2MR_H = 1000
    HC_H = 2000

    print("=== BASELINE (PIN-R1-net-node @ d8b78453) around P2MRHeight=1000 ===")
    for tip in [998, 999, 1000, 1001]:
        r = simulate_at_tip(tip, P2MR_H, HC_H, fixed=False)
        print(
            f"tip={r['tip']} (next={r['next_block']}): "
            f"getp2mrtripwireinfo={r['rpc_tripwire_active']}, "
            f"getdeploymentinfo={r['rpc_deploy_p2mr_active']}, "
            f"next_block_p2mr={r['next_block_enforces_p2mr']}, "
            f"PolicyScriptChecks_accepts_p2mr={r['mempool_accepts_p2mr']} ({r['mempool_p2mr_err']})"
        )

    # Assert exact off-by-one defect at tip == P2MRHeight - 1
    r999 = simulate_at_tip(P2MR_H - 1, P2MR_H, HC_H, fixed=False)
    assert r999["rpc_tripwire_active"] is True
    assert r999["rpc_deploy_p2mr_active"] is True
    assert r999["next_block_enforces_p2mr"] is True
    assert r999["mempool_accepts_p2mr"] is False
    assert r999["mempool_p2mr_err"] == "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"

    # Also assert HashCover policy-vs-consensus mempool flag mismatch at tip == HashCoverHeight - 1
    r1999 = simulate_at_tip(HC_H - 1, P2MR_H, HC_H, fixed=False)
    assert r1999["policy_has_hashcover"] is True
    assert r1999["consensus_mempool_has_hashcover"] is False
    print(
        f"\n[Bonus check] At tip=HashCoverHeight-1 ({HC_H - 1}): "
        f"PolicyScriptChecks has HashCover={r1999['policy_has_hashcover']}, "
        f"ConsensusScriptChecks has HashCover={r1999['consensus_mempool_has_hashcover']} (flag mismatch!)."
    )

    print("\n=== FIXED (next-block DeploymentActiveAfter flags in PolicyScriptChecks & ConsensusScriptChecks) ===")
    for tip in [998, 999, 1000, 1999, 2000]:
        r = simulate_at_tip(tip, P2MR_H, HC_H, fixed=True)
        assert r["rpc_tripwire_active"] == r["mempool_accepts_p2mr"] == r["next_block_enforces_p2mr"]
        assert r["policy_has_hashcover"] == r["consensus_mempool_has_hashcover"]
        print(
            f"tip={r['tip']}: rpc={r['rpc_tripwire_active']}, "
            f"mempool_p2mr={r['mempool_accepts_p2mr']}, "
            f"hc_policy==hc_consensus ({r['policy_has_hashcover']})"
        )

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
