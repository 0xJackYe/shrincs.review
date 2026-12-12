"""Generate reproducible valid SHRINCS signatures using public test-only labels."""

import hashlib
import json

from impl.shrincs import shrincs_keygen, shrincs_sign, shrincs_verify


def main():
    cases = (
        ("stateful-msg63-empty-ctx", 4, 0, bytes(range(63)), b""),
        ("stateful-msg64-binary-ctx", 6, 2, bytes(range(64)), bytes(range(16))),
        ("stateful-msg65-one-byte-ctx", 4, 1, bytes(range(65)), bytes([0])),
        ("stateless-msg1-binary-ctx", 4, None, bytes([165]), bytes(range(16))),
    )
    for row, (label, depth, counter, message, context) in enumerate(cases, 1):
        domain = b"shrincs.review/task-433/positive-control/" + label.encode("ascii")
        seed = hashlib.shake_256(domain + b"/seed").digest(48)
        randomness = hashlib.sha256(domain + b"/randomness").digest()[:16]
        secret_key, public_key = shrincs_keygen(seed, bytes((0, depth)))
        signature = shrincs_sign(message, context, secret_key, counter, randomness)
        assert isinstance(signature, bytes)
        assert shrincs_verify(message, signature, context, public_key)
        print(json.dumps({
            "row": row,
            "label": label,
            "fxmss_depth": depth,
            "state_counter": counter,
            "msg": message.hex(),
            "sig": signature.hex(),
            "ctx": context.hex(),
            "pubkey": public_key.hex(),
        }))


if __name__ == "__main__":
    main()
