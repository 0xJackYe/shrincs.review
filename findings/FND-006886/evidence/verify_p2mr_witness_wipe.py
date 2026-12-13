#!/usr/bin/env python3
"""Clean-room control-flow verifier for shrincsnet/bitcoin-dev SignTransaction /
ProduceSignature P2MR witness handling (commit d8b78453361927175ce9c3c4465bd9294659f26a).

Models the exact decision logic of:
  - Solver (src/script/solver.cpp L157-183)
  - VerifyWitnessProgram (src/script/interpreter.cpp L2242, L2300-2305)
  - STANDARD_SCRIPT_VERIFY_FLAGS vs P2MR_SCRIPT_VERIFY_FLAGS (src/policy/policy.h L104-143)
  - DataFromTransaction (src/script/sign.cpp L855-918)
  - SignStep (src/script/sign.cpp L644-728)
  - ProduceSignature (src/script/sign.cpp L747-819)
  - UpdateInput (src/script/sign.cpp L920-924)
  - SignTransaction (src/script/sign.cpp L1027-1093)
"""

from dataclasses import dataclass, field
from enum import Enum


class TxoutType(Enum):
    WITNESS_V0_KEYHASH = "WITNESS_V0_KEYHASH"
    WITNESS_V1_TAPROOT = "WITNESS_V1_TAPROOT"
    WITNESS_V2_P2MR = "WITNESS_V2_P2MR"
    WITNESS_UNKNOWN = "WITNESS_UNKNOWN"


SCRIPT_VERIFY_WITNESS = 1 << 11
SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM = 1 << 12
SCRIPT_VERIFY_TAPROOT = 1 << 17
SCRIPT_VERIFY_P2MR = 1 << 21

# src/policy/policy.h L104-131 (omits SCRIPT_VERIFY_P2MR, which is in P2MR_SCRIPT_VERIFY_FLAGS at L143)
STANDARD_SCRIPT_VERIFY_FLAGS = (
    SCRIPT_VERIFY_WITNESS
    | SCRIPT_VERIFY_TAPROOT
    | SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM
)


@dataclass
class TxIn:
    script_sig: bytes = b""
    witness_stack: list[bytes] = field(default_factory=list)


@dataclass
class Coin:
    script_type: TxoutType
    amount: int
    valid_witness_under_consensus: bool = True


@dataclass
class SignatureData:
    complete: bool = False
    witness: bool = False
    script_sig: bytes = b""
    witness_stack: list[bytes] = field(default_factory=list)


def verify_script(
    script_type: TxoutType,
    witness_stack: list[bytes],
    flags: int,
    has_txdata: bool,
    valid_under_consensus: bool,
) -> tuple[bool, str]:
    """Exact witness-version dispatch in interpreter.cpp L2242, L2300-2305."""
    if script_type == TxoutType.WITNESS_V0_KEYHASH:
        if len(witness_stack) == 2 and valid_under_consensus:
            return True, "SCRIPT_ERR_OK"
        return False, "SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY"

    if script_type == TxoutType.WITNESS_V1_TAPROOT:
        if not (flags & SCRIPT_VERIFY_TAPROOT):
            if flags & SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM:
                return False, "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"
            return True, "SCRIPT_ERR_OK"
        # Taproot sighash requires spent_outputs in PrecomputedTransactionData (missing in DataFromTransaction)
        if not has_txdata or not witness_stack or not valid_under_consensus:
            return False, "SCRIPT_ERR_SCHNORR_SIG"
        return True, "SCRIPT_ERR_OK"

    if script_type == TxoutType.WITNESS_V2_P2MR:
        if flags & SCRIPT_VERIFY_P2MR:
            if not witness_stack:
                return False, "SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY"
            if has_txdata and valid_under_consensus:
                return True, "SCRIPT_ERR_OK"
            return False, "SCRIPT_ERR_EVAL_FALSE"
        # interpreter.cpp L2242 skipped because SCRIPT_VERIFY_P2MR is unset; hits L2300-2302
        if flags & SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM:
            return False, "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"
        return True, "SCRIPT_ERR_OK"

    return False, "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"


def data_from_transaction(txin: TxIn, coin: Coin, flags: int = STANDARD_SCRIPT_VERIFY_FLAGS) -> SignatureData:
    """src/script/sign.cpp L855-918."""
    data = SignatureData(
        script_sig=txin.script_sig,
        witness_stack=list(txin.witness_stack),
    )
    # L864-866: MutableTransactionSignatureChecker has no PrecomputedTransactionData (txdata=nullptr)
    ok, _ = verify_script(
        coin.script_type,
        data.witness_stack,
        flags,
        has_txdata=False,
        valid_under_consensus=coin.valid_witness_under_consensus,
    )
    if ok:
        data.complete = True
        return data
    return data


def sign_step(script_type: TxoutType, has_key: bool) -> tuple[bool, list[bytes]]:
    """src/script/sign.cpp L644-728."""
    if script_type == TxoutType.WITNESS_V2_P2MR:
        # L658-660: "Signing for P2MR outputs is not implemented."
        return False, []
    if script_type == TxoutType.WITNESS_V0_KEYHASH:
        return True, [b"<20-byte-keyhash>"]
    if script_type == TxoutType.WITNESS_V1_TAPROOT:
        return (True, [b"<schnorr-sig>"]) if has_key else (False, [])
    return False, []


def produce_signature(
    script_type: TxoutType,
    has_key: bool,
    sigdata: SignatureData,
    *,
    patched: bool = False,
) -> bool:
    """src/script/sign.cpp L747-819."""
    if sigdata.complete:
        return True

    solved, result = sign_step(script_type, has_key)
    p2sh = False

    if solved and script_type == TxoutType.WITNESS_V0_KEYHASH:
        if has_key:
            sigdata.witness_stack = [b"<ecdsa-sig>", b"<pubkey>"]
            sigdata.witness = True
            solved = True
        else:
            sigdata.witness_stack = []
            sigdata.witness = True
            solved = False
        result = []
    elif script_type == TxoutType.WITNESS_V1_TAPROOT and not p2sh:
        # L800-805: unconditionally sets sigdata.witness = true even when solved == false
        sigdata.witness = True
        if solved:
            sigdata.witness_stack = result
        result = []
    elif patched and script_type == TxoutType.WITNESS_V2_P2MR and not p2sh:
        sigdata.witness = True
        result = []
    elif solved and script_type == TxoutType.WITNESS_UNKNOWN:
        sigdata.witness = True

    # L810: wipes pre-existing witness whenever sigdata.witness is false
    if not sigdata.witness:
        sigdata.witness_stack.clear()

    flags = STANDARD_SCRIPT_VERIFY_FLAGS | (SCRIPT_VERIFY_P2MR if patched else 0)
    ok, _ = verify_script(
        script_type,
        sigdata.witness_stack,
        flags,
        has_txdata=True,
        valid_under_consensus=True,
    )
    sigdata.complete = solved and ok
    return sigdata.complete


def sign_transaction(
    inputs: list[TxIn],
    coins: dict[int, Coin],
    owned_keys: set[int],
    *,
    sighash_single: bool = False,
    num_outputs: int = 1,
    patched: bool = False,
) -> tuple[bool, dict[int, str]]:
    """src/script/sign.cpp L1027-1093."""
    input_errors: dict[int, str] = {}
    verify_flags = STANDARD_SCRIPT_VERIFY_FLAGS | (SCRIPT_VERIFY_P2MR if patched else 0)

    for i, txin in enumerate(inputs):
        coin = coins.get(i)
        if coin is None:
            input_errors[i] = "Input not found or already spent"
            continue

        sigdata = data_from_transaction(txin, coin, flags=verify_flags)
        if not sighash_single or i < num_outputs:
            produce_signature(coin.script_type, i in owned_keys, sigdata, patched=patched)

        # L1068: UpdateInput unconditionally replaces txin.scriptWitness
        txin.script_sig = sigdata.script_sig
        txin.witness_stack = list(sigdata.witness_stack)

        if not sigdata.complete:
            ok, serror = verify_script(
                coin.script_type,
                txin.witness_stack,
                verify_flags,
                has_txdata=True,
                valid_under_consensus=coin.valid_witness_under_consensus,
            )
            if not ok:
                input_errors[i] = serror
            else:
                input_errors.pop(i, None)
        else:
            input_errors.pop(i, None)

    return len(input_errors) == 0, input_errors


def main() -> None:
    p2mr_witness = [b"<shrincs-stateful-sig-563B>", b"<0xc2-leaf-script>", b"<p2mr-control-block>"]
    p2tr_witness = [b"<taproot-64B-schnorr-sig>"]

    # Scenario 1: Baseline comparison — pre-signed P2TR input 0 + owned P2WPKH input 1
    tx1 = [TxIn(witness_stack=list(p2tr_witness)), TxIn()]
    coins1 = {0: Coin(TxoutType.WITNESS_V1_TAPROOT, 100_000), 1: Coin(TxoutType.WITNESS_V0_KEYHASH, 50_000)}
    complete1, errs1 = sign_transaction(tx1, coins1, owned_keys={1})
    assert complete1 is True
    assert tx1[0].witness_stack == p2tr_witness
    assert len(tx1[1].witness_stack) == 2

    # Scenario 2: Bug — pre-signed P2MR input 0 + owned P2WPKH input 1 (unpatched pinned code)
    tx2 = [TxIn(witness_stack=list(p2mr_witness)), TxIn()]
    coins2 = {0: Coin(TxoutType.WITNESS_V2_P2MR, 100_000), 1: Coin(TxoutType.WITNESS_V0_KEYHASH, 50_000)}
    complete2, errs2 = sign_transaction(tx2, coins2, owned_keys={1}, patched=False)
    assert complete2 is False
    assert tx2[0].witness_stack == [], "Expected P2MR witness to be wiped by L810 + L1068"
    assert errs2 == {0: "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"}
    assert len(tx2[1].witness_stack) == 2

    # Scenario 3: SIGHASH_SINGLE with i >= vout.size() skips ProduceSignature, yet L1077 still fails
    tx3 = [TxIn(witness_stack=list(p2mr_witness))]
    coins3 = {0: Coin(TxoutType.WITNESS_V2_P2MR, 100_000)}
    complete3, errs3 = sign_transaction(tx3, coins3, owned_keys=set(), sighash_single=True, num_outputs=0, patched=False)
    assert complete3 is False
    assert tx3[0].witness_stack == p2mr_witness
    assert errs3 == {0: "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"}

    # Scenario 4: Missing coin skips the loop body (L1055), so witness survives only when UTXO is unknown
    tx4 = [TxIn(witness_stack=list(p2mr_witness)), TxIn()]
    coins4 = {1: Coin(TxoutType.WITNESS_V0_KEYHASH, 50_000)}
    complete4, errs4 = sign_transaction(tx4, coins4, owned_keys={1}, patched=False)
    assert complete4 is False
    assert tx4[0].witness_stack == p2mr_witness
    assert errs4 == {0: "Input not found or already spent"}

    # Scenario 5: Proposed fix preserves P2MR witness and verifies with SCRIPT_VERIFY_P2MR
    tx5 = [TxIn(witness_stack=list(p2mr_witness)), TxIn()]
    coins5 = {0: Coin(TxoutType.WITNESS_V2_P2MR, 100_000), 1: Coin(TxoutType.WITNESS_V0_KEYHASH, 50_000)}
    complete5, errs5 = sign_transaction(tx5, coins5, owned_keys={1}, patched=True)
    assert complete5 is True
    assert tx5[0].witness_stack == p2mr_witness
    assert errs5 == {}

    print("Scenario 1 (P2TR + P2WPKH, unpatched):   in0_witness_len =", len(tx1[0].witness_stack), "complete =", complete1, "errors =", errs1)
    print("Scenario 2 (P2MR + P2WPKH, unpatched):   in0_witness_len =", len(tx2[0].witness_stack), "complete =", complete2, "errors =", errs2)
    print("Scenario 3 (P2MR SIGHASH_SINGLE skip):   in0_witness_len =", len(tx3[0].witness_stack), "complete =", complete3, "errors =", errs3)
    print("Scenario 4 (P2MR coin absent):           in0_witness_len =", len(tx4[0].witness_stack), "complete =", complete4, "errors =", errs4)
    print("Scenario 5 (P2MR + P2WPKH, patched):     in0_witness_len =", len(tx5[0].witness_stack), "complete =", complete5, "errors =", errs5)
    print("ALL ASSERTIONS PASSED")


if __name__ == "__main__":
    main()
