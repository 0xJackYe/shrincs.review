#!/usr/bin/env python3
"""Clean-room state-machine verifier for bitcoin-dev P2MR PSBT RPC handling.

Models the exact control flow at PIN-R1-net-node (shrincsnet/bitcoin-dev
commit d8b78453361927175ce9c3c4465bd9294659f26a):
  - STANDARD_SCRIPT_VERIFY_FLAGS / P2MR_SCRIPT_VERIFY_FLAGS (src/policy/policy.h L118-143)
  - VerifyWitnessProgram (src/script/interpreter.cpp L2242-2305)
  - ProduceSignature / SignStep (src/script/sign.cpp L654-660, L747-819)
  - PSBTInput::FillSignatureData (src/psbt.cpp L290-302)
  - PSBTInputSignedAndVerified (src/psbt.cpp L552-584)
  - SignPSBTInput (src/psbt.cpp L643-758)
  - FinalizePSBT / FinalizeAndExtractPSBT (src/psbt.cpp L797-836)
  - AnalyzePSBT (src/node/psbt.cpp L16-158)
  - decodepsbt / finalizepsbt / analyzepsbt (src/rpc/rawtransaction.cpp L1132-1474, L1696-1725, L2021-2081)

Demonstrates both the buggy baseline behavior and the fixed behavior across
six PSBT test cases (witness_utxo, non_witness_utxo, valid/garbage witness,
unfinalized P2MR, and Taproot control).
"""

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

# Script verify flags (src/script/interpreter.h & src/policy/policy.h)
SCRIPT_VERIFY_WITNESS = 1 << 11
SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM = 1 << 12
SCRIPT_VERIFY_TAPROOT = 1 << 17
SCRIPT_VERIFY_P2MR = 1 << 21
SCRIPT_VERIFY_P2MR_ECC_DISABLED = 1 << 22

STANDARD_SCRIPT_VERIFY_FLAGS = (
    SCRIPT_VERIFY_WITNESS
    | SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM
    | SCRIPT_VERIFY_TAPROOT
)
P2MR_SCRIPT_VERIFY_FLAGS = SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_P2MR_ECC_DISABLED


@dataclass
class PSBTInput:
    script_type: str  # "WITNESS_V2_P2MR" or "WITNESS_V1_TAPROOT"
    has_witness_utxo: bool
    has_non_witness_utxo: bool
    final_script_witness: Optional[List[bytes]]  # None == IsNull()
    witness_cryptographically_valid: bool
    has_proprietary_p2mr: bool = False
    value_sats: int = 100_000


@dataclass
class SignatureData:
    complete: bool = False
    witness: bool = False
    script_witness: Optional[List[bytes]] = None
    missing_pubkeys: List[str] = field(default_factory=list)
    missing_sigs: List[str] = field(default_factory=list)
    missing_redeem_script: bool = False
    missing_witness_script: bool = False


def verify_witness_program(
    script_type: str,
    witness: Optional[List[bytes]],
    cryptographically_valid: bool,
    flags: int,
) -> Tuple[bool, str]:
    """Model VerifyWitnessProgram (src/script/interpreter.cpp L2200-2305)."""
    if witness is None or len(witness) == 0:
        return False, "SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY"

    if script_type == "WITNESS_V1_TAPROOT":
        if flags & SCRIPT_VERIFY_TAPROOT:
            return (
                (True, "SCRIPT_ERR_OK")
                if cryptographically_valid
                else (False, "SCRIPT_ERR_SCHNORR_SIG")
            )
    elif script_type == "WITNESS_V2_P2MR":
        # L2242: else if (witversion == 2 && program.size() == WITNESS_V2_P2MR_SIZE && !is_p2sh && (flags & SCRIPT_VERIFY_P2MR))
        if flags & SCRIPT_VERIFY_P2MR:
            if len(witness) < 2:
                return False, "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH"
            return (
                (True, "SCRIPT_ERR_OK")
                if cryptographically_valid
                else (False, "SCRIPT_ERR_SHRINCS_SIG")
            )

    # L2300-2304: fallthrough for unactivated / unrecognized witness version
    if flags & SCRIPT_VERIFY_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM:
        return False, "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"
    return True, "SCRIPT_ERR_OK"


def psbt_input_signed_and_verified(inp: PSBTInput, *, fix_p2mr_flags: bool) -> Tuple[bool, str]:
    """Model PSBTInputSignedAndVerified (src/psbt.cpp L552-584)."""
    if not inp.has_non_witness_utxo and not inp.has_witness_utxo:
        return False, "NO_UTXO"
    flags = STANDARD_SCRIPT_VERIFY_FLAGS | (SCRIPT_VERIFY_P2MR if fix_p2mr_flags else 0)
    return verify_witness_program(
        inp.script_type, inp.final_script_witness, inp.witness_cryptographically_valid, flags
    )


def produce_signature(inp: PSBTInput, sigdata: SignatureData, *, fix_short_circuit: bool) -> bool:
    """Model ProduceSignature (src/script/sign.cpp L747-819)."""
    if sigdata.complete:
        if fix_short_circuit and sigdata.script_witness is not None:
            sigdata.witness = True
        return True
    # DUMMY_SIGNING_PROVIDER has no keys; SignStep returns false for P2MR (L654-660)
    # and Taproot without keys.
    return False


def sign_psbt_input(
    inp: PSBTInput,
    *,
    fix_p2mr_flags: bool = False,
    fix_short_circuit: bool = False,
    verify_final_witness: bool = False,
) -> Tuple[bool, str, SignatureData]:
    """Model SignPSBTInput (src/psbt.cpp L643-758)."""
    verified, err = psbt_input_signed_and_verified(inp, fix_p2mr_flags=fix_p2mr_flags)
    if verified:
        return True, "ALREADY_VERIFIED", SignatureData(complete=True, witness=True)

    sigdata = SignatureData()
    # FillSignatureData (src/psbt.cpp L290-302)
    if inp.final_script_witness is not None:
        sigdata.script_witness = list(inp.final_script_witness)
        sigdata.complete = True

    require_witness_sig = False
    if inp.has_non_witness_utxo:
        pass  # L664-673: require_witness_sig remains False
    elif inp.has_witness_utxo:
        require_witness_sig = True  # L674-680
    else:
        return False, "PSBTError::MISSING_INPUTS", sigdata

    if verify_final_witness and sigdata.complete:
        # Fixed behavior: a non-null final witness that failed verification must not
        # be treated as complete/valid.
        return False, f"VERIFY_FAILED({err})", sigdata

    sigdata.witness = False  # L724
    sig_complete = produce_signature(inp, sigdata, fix_short_circuit=fix_short_circuit)

    # L733: Verify that a witness signature was produced in case one was required.
    if require_witness_sig and not sigdata.witness:
        return False, "PSBTError::INCOMPLETE(require_witness_sig)", sigdata

    if not sig_complete:
        return False, "PSBTError::INCOMPLETE", sigdata

    return True, "OK", sigdata


def analyze_psbt(
    inp: PSBTInput,
    *,
    fix_p2mr_flags: bool = False,
    fix_short_circuit: bool = False,
    verify_final_witness: bool = False,
) -> dict:
    """Model AnalyzePSBT (src/node/psbt.cpp L16-158)."""
    has_utxo = inp.has_non_witness_utxo or inp.has_witness_utxo
    verified, verify_err = psbt_input_signed_and_verified(inp, fix_p2mr_flags=fix_p2mr_flags)

    if not verified:
        is_final = False
        ok, sign_err, outdata = sign_psbt_input(
            inp,
            fix_p2mr_flags=fix_p2mr_flags,
            fix_short_circuit=fix_short_circuit,
            verify_final_witness=verify_final_witness,
        )
        if not ok:
            if (
                not outdata.missing_pubkeys
                and not outdata.missing_redeem_script
                and not outdata.missing_witness_script
                and outdata.missing_sigs
            ):
                next_role = "signer"
            else:
                next_role = "updater"
        else:
            next_role = "finalizer"
    else:
        is_final = True
        next_role = "extractor"
        sign_err = "SKIPPED(verified)"

    # L130-153: size / feerate estimation loop calls SignPSBTInput(..., txdata=nullptr)
    est_ok, est_err, _ = sign_psbt_input(
        inp,
        fix_p2mr_flags=fix_p2mr_flags,
        fix_short_circuit=fix_short_circuit,
        verify_final_witness=verify_final_witness,
    )
    return {
        "has_utxo": has_utxo,
        "is_final": is_final,
        "next": next_role,
        "has_estimated_vsize": est_ok,
        "verify_err": verify_err,
        "sign_err": sign_err,
        "est_err": est_err,
    }


def finalize_and_extract_psbt(
    inp: PSBTInput,
    *,
    fix_p2mr_flags: bool = False,
    fix_short_circuit: bool = False,
    verify_final_witness: bool = False,
) -> dict:
    """Model FinalizeAndExtractPSBT (src/psbt.cpp L818-836) + finalizepsbt RPC."""
    ok, reason, _ = sign_psbt_input(
        inp,
        fix_p2mr_flags=fix_p2mr_flags,
        fix_short_circuit=fix_short_circuit,
        verify_final_witness=verify_final_witness,
    )
    return {
        "complete": ok,
        "extracted_hex": ok,
        "reason": reason,
    }


def main() -> None:
    cases = [
        (
            "1_p2mr_witness_utxo_valid_final",
            PSBTInput("WITNESS_V2_P2MR", True, False, [b"sig", b"script", b"\xc3" + b"\x00" * 32], True),
        ),
        (
            "2_p2mr_non_witness_utxo_valid_final",
            PSBTInput("WITNESS_V2_P2MR", False, True, [b"sig", b"script", b"\xc3" + b"\x00" * 32], True),
        ),
        (
            "3_p2mr_non_witness_utxo_GARBAGE_final",
            PSBTInput("WITNESS_V2_P2MR", False, True, [b"\xde\xad\xbe\xef"], False),
        ),
        (
            "4_p2mr_witness_utxo_unfinalized_with_prop",
            PSBTInput("WITNESS_V2_P2MR", True, False, None, False, has_proprietary_p2mr=True),
        ),
        (
            "5_taproot_witness_utxo_valid_final_control",
            PSBTInput("WITNESS_V1_TAPROOT", True, False, [b"\x11" * 64], True),
        ),
        (
            "6_taproot_non_witness_utxo_GARBAGE_control",
            PSBTInput("WITNESS_V1_TAPROOT", False, True, [b"\xde\xad\xbe\xef"], False),
        ),
    ]

    print("=== BASELINE (PIN-R1-net-node @ d8b78453) ===")
    base_results = {}
    for name, inp in cases:
        a = analyze_psbt(inp)
        f = finalize_and_extract_psbt(inp)
        base_results[name] = (a, f)
        print(
            f"{name}:\n"
            f"  analyzepsbt : is_final={a['is_final']}, next={a['next']}, "
            f"est_vsize={a['has_estimated_vsize']} (verify={a['verify_err']}, sign={a['sign_err']})\n"
            f"  finalizepsbt: complete={f['complete']}, extracted_hex={f['extracted_hex']} ({f['reason']})"
        )

    # Assert exact baseline defect behaviors:
    # 1. Valid finalized P2MR PSBT with witness_utxo is rejected by finalizepsbt and misclassified by analyzepsbt.
    a1, f1 = base_results["1_p2mr_witness_utxo_valid_final"]
    assert a1["verify_err"] == "SCRIPT_ERR_DISCOURAGE_UPGRADABLE_WITNESS_PROGRAM"
    assert a1["is_final"] is False
    assert a1["next"] == "updater"
    assert a1["has_estimated_vsize"] is False
    assert f1["complete"] is False and f1["extracted_hex"] is False
    assert f1["reason"] == "PSBTError::INCOMPLETE(require_witness_sig)"

    # 2. Valid finalized P2MR PSBT with non_witness_utxo: finalizepsbt extracts, analyzepsbt contradicts it.
    a2, f2 = base_results["2_p2mr_non_witness_utxo_valid_final"]
    assert a2["is_final"] is False and a2["next"] == "finalizer"
    assert f2["complete"] is True and f2["extracted_hex"] is True

    # 3. INVALID/GARBAGE finalized P2MR PSBT with non_witness_utxo: finalizepsbt blindly extracts unverified tx!
    a3, f3 = base_results["3_p2mr_non_witness_utxo_GARBAGE_final"]
    assert a3["is_final"] is False and a3["next"] == "finalizer"
    assert f3["complete"] is True and f3["extracted_hex"] is True

    # 4. Unfinalized P2MR PSBT with proprietary records: updater, no est_vsize, incomplete.
    a4, f4 = base_results["4_p2mr_witness_utxo_unfinalized_with_prop"]
    assert a4["is_final"] is False and a4["next"] == "updater" and a4["has_estimated_vsize"] is False
    assert f4["complete"] is False

    # 5. Control: valid finalized Taproot PSBT succeeds everywhere.
    a5, f5 = base_results["5_taproot_witness_utxo_valid_final_control"]
    assert a5["is_final"] is True and a5["next"] == "extractor" and a5["has_estimated_vsize"] is True
    assert f5["complete"] is True and f5["extracted_hex"] is True

    # 6. Note: garbage non_witness_utxo also bypasses verification on Taproot because of FillSignatureData + L749!
    a6, f6 = base_results["6_taproot_non_witness_utxo_GARBAGE_control"]
    assert a6["is_final"] is False and f6["complete"] is True

    print("\n=== FIXED (SCRIPT_VERIFY_P2MR enabled in PSBT verification + reject unverified final_script_witness) ===")
    for name, inp in cases[:4]:
        a = analyze_psbt(inp, fix_p2mr_flags=True, fix_short_circuit=True, verify_final_witness=True)
        f = finalize_and_extract_psbt(inp, fix_p2mr_flags=True, fix_short_circuit=True, verify_final_witness=True)
        print(
            f"{name}:\n"
            f"  analyzepsbt : is_final={a['is_final']}, next={a['next']}, est_vsize={a['has_estimated_vsize']}\n"
            f"  finalizepsbt: complete={f['complete']}, extracted_hex={f['extracted_hex']} ({f['reason']})"
        )
        if "valid_final" in name:
            assert a["is_final"] is True and a["next"] == "extractor" and a["has_estimated_vsize"] is True
            assert f["complete"] is True and f["extracted_hex"] is True
        elif "GARBAGE" in name:
            assert a["is_final"] is False and a["next"] == "updater" and a["has_estimated_vsize"] is False
            assert f["complete"] is False and f["extracted_hex"] is False

    print("\nALL ASSERTIONS PASSED.")


if __name__ == "__main__":
    main()
