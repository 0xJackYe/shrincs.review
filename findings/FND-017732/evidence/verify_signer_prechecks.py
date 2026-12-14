#!/usr/bin/env python3
"""Clean-room stdlib model verifying ShrincsSigner leaf-burn and unverifiable-signature
defects in QuipNetwork/hashsigs-rs at commit 2aee878ffbe50e43779f0f5b1e2a0af7388a8eee.

Models exact control flow of:
- src/shrincs/signer.rs: sign_stateful_action (L242-250), sign_stateful_adapter (L253-261),
  sign_stateful_adapter_at_leaf (L271-280), sign_stateless_adapter (L283-291)
- src/shrincs/dispatch.rs: valid_action_context (L149-153),
  matches_expected_public_key_commitment (L159-166), verify_stateful (L184-200)
- src/shrincs/uxmss.rs: sign_stateful_raw (L596-618)

Note: Uses SHA-256 as a stand-in collision-resistant hash for domain-separated message
hashing and commitment derivation (the structural control-flow defect is independent of
whether Keccak-256 or SHA-256 is instantiated). No upstream code is executed.
"""

from dataclasses import dataclass
import hashlib


ZERO32 = b"\x00" * 32


def h(*parts: bytes) -> bytes:
    m = hashlib.sha256()
    for p in parts:
        m.update(p)
    return m.digest()


@dataclass
class ActionContext:
    domain_separator: bytes
    nonce: bytes
    key_version: bytes
    action_type: bytes
    payload_hash: bytes


@dataclass
class PublicKey:
    stateful_public_key: bytes
    public_key_commitment: bytes
    pk_seed: bytes
    hypertree_root: bytes


@dataclass
class Keys:
    commitment: bytes
    max_signatures: int
    next_leaf_index: int = 1


def valid_action_context(ctx: ActionContext) -> bool:
    return (
        ctx.domain_separator != ZERO32
        and ctx.action_type != ZERO32
        and ctx.payload_hash != ZERO32
    )


def action_message_hash(op_tag: bytes, expected_commitment: bytes, ctx: ActionContext) -> bytes:
    return h(
        h(op_tag),
        b"\x01",
        expected_commitment,
        ctx.domain_separator,
        ctx.nonce,
        ctx.key_version,
        ctx.action_type,
        ctx.payload_hash,
    )


def raw_message_hash(op_tag: bytes, expected_commitment: bytes, msg_hash: bytes) -> bytes:
    return h(h(op_tag), b"\x01", expected_commitment, msg_hash)


def sign_stateful_raw(keys: Keys, message: bytes):
    """Models uxmss::sign_stateful_raw (uxmss.rs L596-618)."""
    leaf = keys.next_leaf_index
    if leaf == 0 or leaf > keys.max_signatures:
        return None
    sig = (keys.commitment, leaf, message)
    keys.next_leaf_index += 1
    return sig


def sign_stateful_action_baseline(keys: Keys, pk: PublicKey, ctx: ActionContext):
    """Models ShrincsSigner::sign_stateful_action (signer.rs L242-250)."""
    if len(pk.public_key_commitment) != 32:
        return None
    msg = action_message_hash(b"shrincs-verify-stateful", pk.public_key_commitment, ctx)
    return sign_stateful_raw(keys, msg)


def sign_stateful_adapter_baseline(keys: Keys, pk: PublicKey, msg_hash: bytes):
    """Models ShrincsSigner::sign_stateful_adapter (signer.rs L253-261)."""
    if len(pk.public_key_commitment) != 32:
        return None
    msg = raw_message_hash(b"shrincs-verify-stateful", pk.public_key_commitment, msg_hash)
    return sign_stateful_raw(keys, msg)


def sign_stateful_action_fixed(keys: Keys, pk: PublicKey, ctx: ActionContext):
    """Fixed signer: validates ActionContext and binds commitment to keys."""
    if not valid_action_context(ctx):
        return None
    if len(pk.public_key_commitment) != 32 or pk.public_key_commitment != keys.commitment:
        return None
    msg = action_message_hash(b"shrincs-verify-stateful", keys.commitment, ctx)
    return sign_stateful_raw(keys, msg)


def sign_stateful_adapter_fixed(keys: Keys, pk: PublicKey, msg_hash: bytes):
    """Fixed adapter signer: requires pk.public_key_commitment == keys.commitment."""
    if len(pk.public_key_commitment) != 32 or pk.public_key_commitment != keys.commitment:
        return None
    msg = raw_message_hash(b"shrincs-verify-stateful", keys.commitment, msg_hash)
    return sign_stateful_raw(keys, msg)


def verify_stateful_action(expected_commitment: bytes, keys_commitment: bytes, ctx: ActionContext, sig) -> bool:
    """Models dispatch::verify_stateful (dispatch.rs L184-200)."""
    if not valid_action_context(ctx):
        return False
    if expected_commitment == ZERO32 or expected_commitment != keys_commitment:
        return False
    expected_msg = action_message_hash(b"shrincs-verify-stateful", expected_commitment, ctx)
    sig_key_commit, _leaf, sig_msg = sig
    return sig_key_commit == keys_commitment and sig_msg == expected_msg


def verify_stateful_adapter(expected_commitment: bytes, keys_commitment: bytes, msg_hash: bytes, sig) -> bool:
    """Models ShrincsVerifier::verify (verifier.rs L320-345)."""
    if expected_commitment == ZERO32 or expected_commitment != keys_commitment:
        return False
    expected_msg = raw_message_hash(b"shrincs-verify-stateful", expected_commitment, msg_hash)
    sig_key_commit, _leaf, sig_msg = sig
    return sig_key_commit == keys_commitment and sig_msg == expected_msg


def main() -> None:
    commit_a = h(b"key-A")
    commit_b = h(b"key-B-or-stale-pre-reset")
    pk_a = PublicKey(b"\x01" * 68, commit_a, b"\x02" * 32, b"\x03" * 32)
    pk_stale = PublicKey(b"\x04" * 68, commit_b, b"\x05" * 32, b"\x06" * 32)
    pk_zero = PublicKey(b"\x01" * 68, ZERO32, b"\x02" * 32, b"\x03" * 32)

    valid_ctx = ActionContext(b"\x11" * 32, b"\x01" * 32, b"\x02" * 32, b"\x22" * 32, b"\x33" * 32)
    zero_domain_ctx = ActionContext(ZERO32, b"\x01" * 32, b"\x02" * 32, b"\x22" * 32, b"\x33" * 32)
    zero_action_ctx = ActionContext(b"\x11" * 32, b"\x01" * 32, b"\x02" * 32, ZERO32, b"\x33" * 32)
    zero_payload_ctx = ActionContext(b"\x11" * 32, b"\x01" * 32, b"\x02" * 32, b"\x22" * 32, ZERO32)

    # Case 1: Invalid ActionContext (each of the 3 zero-checked fields) burns a leaf on baseline
    keys = Keys(commitment=commit_a, max_signatures=4)
    for label, bad_ctx in [
        ("zero_domain_separator", zero_domain_ctx),
        ("zero_action_type", zero_action_ctx),
        ("zero_payload_hash", zero_payload_ctx),
    ]:
        before = keys.next_leaf_index
        sig = sign_stateful_action_baseline(keys, pk_a, bad_ctx)
        assert sig is not None, f"baseline unexpectedly returned None for {label}"
        assert keys.next_leaf_index == before + 1, "baseline should have burned 1 leaf"
        assert not verify_stateful_action(commit_a, commit_a, bad_ctx, sig)
    print(f"Case 1 (invalid ActionContext x3): baseline burned {keys.next_leaf_index - 1} leaves; all 3 sigs rejected by verify_stateful")

    # Case 2: Mismatched / stale PublicKey commitment (e.g. after Keys::reset) burns leaf on baseline
    keys2 = Keys(commitment=commit_a, max_signatures=4)
    sig_action_stale = sign_stateful_action_baseline(keys2, pk_stale, valid_ctx)
    sig_adapter_stale = sign_stateful_adapter_baseline(keys2, pk_stale, b"\x99" * 32)
    sig_adapter_zero = sign_stateful_adapter_baseline(keys2, pk_zero, b"\x99" * 32)
    assert sig_action_stale is not None and sig_adapter_stale is not None and sig_adapter_zero is not None
    assert keys2.next_leaf_index == 4  # 3 leaves burned
    # Unverifiable under BOTH key A's commitment and key B's commitment (and zero commitment)
    assert not verify_stateful_action(commit_a, commit_a, valid_ctx, sig_action_stale)
    assert not verify_stateful_action(commit_b, commit_a, valid_ctx, sig_action_stale)
    assert not verify_stateful_adapter(commit_a, commit_a, b"\x99" * 32, sig_adapter_stale)
    assert not verify_stateful_adapter(commit_b, commit_a, b"\x99" * 32, sig_adapter_stale)
    assert not verify_stateful_adapter(ZERO32, commit_a, b"\x99" * 32, sig_adapter_zero)
    print(f"Case 2 (stale/zero commitment x3): baseline burned {keys2.next_leaf_index - 1} leaves; all 3 sigs unverifiable under any commitment")

    # Case 3: Fixed signer rejects all 6 invalid calls with 0 leaves burned
    keys_fixed = Keys(commitment=commit_a, max_signatures=4)
    assert sign_stateful_action_fixed(keys_fixed, pk_a, zero_domain_ctx) is None
    assert sign_stateful_action_fixed(keys_fixed, pk_a, zero_action_ctx) is None
    assert sign_stateful_action_fixed(keys_fixed, pk_a, zero_payload_ctx) is None
    assert sign_stateful_action_fixed(keys_fixed, pk_stale, valid_ctx) is None
    assert sign_stateful_adapter_fixed(keys_fixed, pk_stale, b"\x99" * 32) is None
    assert sign_stateful_adapter_fixed(keys_fixed, pk_zero, b"\x99" * 32) is None
    assert keys_fixed.next_leaf_index == 1  # 0 leaves burned
    # Positive control: valid call succeeds and verifies
    ok_sig = sign_stateful_action_fixed(keys_fixed, pk_a, valid_ctx)
    assert ok_sig is not None and keys_fixed.next_leaf_index == 2
    assert verify_stateful_action(commit_a, commit_a, valid_ctx, ok_sig)
    print("Case 3 (fixed signer): 0 leaves burned on all 6 invalid inputs; positive control verified")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
