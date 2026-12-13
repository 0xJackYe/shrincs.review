# MIT. Written for FND-002184; runs only the Python standard library.
# Rebuilds, byte for byte, the PRF_msg_sl input and the digest message that AppliedPQC shrincs-rs
# (PIN-R1-impl-appliedpqc, commit e4b37e8c) forms on the SHRINCS stateless path, following its source:
#   lib.rs  sign_with_limit -> stateless::slh_dsa_sign(&[sf_root, message], ctx, ..., opt_rand)
#   stateless.rs slh_dsa_sign:  m = [0x00, len(ctx)] || ctx || sf_root || message
#   stateless.rs slh_dsa_sign_internal: R = prf_msg_sl(sk_prf, opt_rand.unwrap_or(pk_seed), m)
#   hash.rs prf_msg_sl: mac(sk_prf, [opt_rand] ++ m); mac = HMAC-SHA-256 over the plain concatenation
# It does not run any AppliedPQC code. It shows that two different sign requests give the same
# HMAC input, hence the same randomizer R, while the message fed to H_msg differs.
import hashlib, hmac, os

def prf_input(opt_rand, ctx, sf_root, message):
    assert len(ctx) < 256
    return opt_rand + bytes([0x00, len(ctx)]) + ctx + sf_root + message

def hmsg_message(ctx, sf_root, message):           # the m passed to digest_message (H_msg_sl)
    return bytes([0x00, len(ctx)]) + ctx + sf_root + message

def R(sk_prf, x):                                    # PRF_msg_sl: first 16 bytes of HMAC-SHA-256
    return hmac.new(sk_prf, x, hashlib.sha256).digest()[:16]

sk_prf  = os.urandom(16)        # secret; the attacker never needs it
sf_root = os.urandom(16)        # public: part of the SHRINCS public key

# Request 1: a 16-byte opt_rand (as the spec requires); the attacker-chosen message embeds a
# second request (empty ctx, sf_root, m2) after a free prefix p.
o1, ctx1 = os.urandom(16), b""
p, ctx2, m2 = b"any prefix", b"", b"the message the attacker wants signed under R1"
m1 = p + bytes([0x00, len(ctx2)]) + ctx2 + sf_root + m2

# Request 2: an opt_rand of 16 + 2 + 0 + 16 + len(p) bytes, which the public API accepts.
o2 = o1 + bytes([0x00, len(ctx1)]) + ctx1 + sf_root + p

x1, x2 = prf_input(o1, ctx1, sf_root, m1), prf_input(o2, ctx2, sf_root, m2)
print("len(opt_rand) request 1, 2:", len(o1), len(o2))
print("PRF inputs identical:      ", x1 == x2)
print("R identical:               ", R(sk_prf, x1) == R(sk_prf, x2))
print("H_msg messages differ:     ", hmsg_message(ctx1, sf_root, m1) != hmsg_message(ctx2, sf_root, m2))
# With opt_rand fixed at 16 bytes the input is injective: equal inputs force o1 == o2, then equal
# ctx length byte and ctx, then equal message, so no such pair exists.
