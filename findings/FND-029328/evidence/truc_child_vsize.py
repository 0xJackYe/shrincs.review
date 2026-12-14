# Virtual size of the smallest TRUC child that spends one P2MR output through a
# one-key leaf of version 0xc2 (leaf script: <key> OP_CHECKSIG) in a two-leaf tree.
# One input, one 34-byte-script output. Sizes are from doc/p2mr-pqc.md and
# src/script/interpreter.h at shrincsnet/bitcoin-dev d8b78453361927175ce9c3c4465bd9294659f26a.
# Sigop adjustment is ignored; it can only raise the virtual size.
TRUC_CHILD_MAX_VSIZE = 1000  # src/policy/truc_policy.h


def compact_size(n):
    return 1 if n < 253 else 3


def push_len(n):  # opcode bytes to push n bytes
    return 1 if n <= 75 else 2


NON_WITNESS = 4 + 1 + (32 + 4 + 1 + 4) + 1 + (8 + 1 + 34) + 4  # version, input, output, locktime
CONTROL_BLOCK = 1 + 32  # two leaves


def vsize(sig_len, key_len):
    script = push_len(key_len) + key_len + 1
    witness = 2 + 1 + compact_size(sig_len) + sig_len + compact_size(script) + script + 1 + CONTROL_BLOCK
    weight = NON_WITNESS * 4 + witness
    return (weight + 3) // 4


CASES = [
    ("0x01 SHRINCS, stateful, counter 0", 548 + 1, 49),
    ("0x01 SHRINCS, stateful, depth 64", 1563 + 1, 49),
    ("0x01 SHRINCS, stateful, largest", 4619 + 1, 49),
    ("0x01 SHRINCS, stateless", 5777 + 1, 49),
    ("0x03 SHRINCS+P-521, stateful, counter 0", 132 + 548 + 1, 115),
    ("0x03 SHRINCS+P-521, stateless", 132 + 5777 + 1, 115),
    ("0x07 SHRINCS+P-521+secp256k1, stateful, counter 0", 64 + 132 + 548 + 1, 147),
    ("0x07 SHRINCS+P-521+secp256k1, stateless", 64 + 132 + 5777 + 1, 147),
]

for name, sig, key in CASES:
    v = vsize(sig, key)
    print(f"{name:50} signature {sig:5} B  vsize {v:5}  {'over' if v > TRUC_CHILD_MAX_VSIZE else 'fits'}")

first = next(s for s in range(549, 6001) if vsize(s, 49) > TRUC_CHILD_MAX_VSIZE)
print(f"smallest 0x01 signature (with hash type) that no longer fits: {first} bytes")
