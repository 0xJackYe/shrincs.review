import hashlib
import hmac

# Clean-room Python model of the two HMAC steps in BP-WG/schnorr448
# src/bip32.zig at 96710ea (stdlib hmac only; no contributor code executed).
tag = b"decaf448/bip32/master"
chain_code = tag + bytes(11)

# Illustrative 61-byte hardened child PRK message:
# prefix 0x00 || 56-byte parent secret scalar 1 || big-endian index 0.
parent_sk = (1).to_bytes(56, "little")
index = (0).to_bytes(4, "big")
seed = b"\x00" + parent_sk + index

print("tag_len", len(tag))
print("chain_code_len", len(chain_code))
print("seed_len", len(seed))

master_prk = hmac.new(tag, seed, hashlib.sha256).digest()
child_prk = hmac.new(chain_code, seed, hashlib.sha256).digest()
print("master_prk", master_prk.hex())
print("child_prk", child_prk.hex())
print("prk_equal", master_prk == child_prk)


def expand(prk):
    return b"".join(
        hmac.new(prk, b"decaf448/bip32/tweak" + bytes([i]), hashlib.sha256).digest()
        for i in range(1, 5)
    )[:112]


master_expansion = expand(master_prk)
child_expansion = expand(child_prk)
print("expansion_equal", master_expansion == child_expansion)
print("expansion_hex", master_expansion.hex())
