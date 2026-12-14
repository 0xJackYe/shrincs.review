#!/usr/bin/env python3
# Provenance: written by claude-fable-5-2 (the finder) from the pinned Go source; read line by line
# against that source and re-run in a no-network python:3.12-slim container by claude-opus-5-5.
# No repository code is imported or executed.
"""Own model demo (uses shrincs_fallback_model.py, my KAT-exact clean model; no
repository code).  Question: which inputs make the last line of hashsig's
verifyStateless (go/shrincs/shrincs.go L692, the composite-root comparison)
evaluate to false, and does the repository's only negative test on a fallback
signature (go/shrincs/fallback_test.go L85-95) reach it?

verify_pinned  = verifyStateless as pinned
verify_mutated = same, but the result of the L692 comparison is ignored and true is
                 returned (PKFromSig errors still reject)
"""
import hashlib
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # the model next to this file
import shrincs_fallback_model as m

N = 16
sp = m.Sphincs()


def stage(public_key, msg, body):
    pk_seed, root = public_key[:N], public_key[N:]
    spsig, sibling = body[:-N], body[-N:]
    r, pbody, ht = spsig[:2 * N], spsig[2 * N:2 * N + sp.pors.emb_size], spsig[2 * N + sp.pors.emb_size:]
    hs = sp.subset(pk_seed, r, root, msg)
    if hs is None:
        return None, "PKFromSig error: hash-to-subset failed"
    tau, idx = hs
    n_auth = len(m.octopus_mixed([sp.pors.coords(i) for i in idx], sp.pors.h))
    if n_auth > sp.pors.m_max:
        return None, "PKFromSig error: Octopus auth set has %d nodes > MMax 118 (pors.go L455-457)" % n_auth
    pr = sp.pors.pk_from_sig_embedded(pk_seed, tau, idx, pbody)
    if pr is None:
        return None, "PKFromSig error: PORS+FP root not recoverable"
    cand = sp.ht.pk_from_sig(pk_seed, pr, tau, ht)
    if cand is None:
        return None, "PKFromSig error: WOTS+C digit sum mismatch in the hypertree"
    return m.combined_root(sibling, cand) == root, "PKFromSig ok, reached L692"


def report(label, public_key, msg, body):
    cmp_result, why = stage(public_key, msg, body)
    pinned = bool(cmp_result)
    mutated = cmp_result is not None
    print("  %-58s pinned=%-5s mutated=%-5s  [%s]" % (label, pinned, mutated, why))


victim = m.Shrincs(bytes([0xFB]) * 32)                 # fallback_test.go L22
signed, test_msg = b"exhaust-test-233", b"exhaust-test-0"
body, _, n_auth = victim.sign_stateless(signed)
flip_mid = bytearray(body); flip_mid[len(body) // 2] ^= 0x01
flip_sib = bytearray(body); flip_sib[-1] ^= 0xFF

print("A. inputs of the repository test (key seed 0xFB*32, fallback signature over %r, %d auth nodes)" % (signed.decode(), n_auth))
report("valid body, signed message (fallback_test.go L63)", victim.public_key, signed, body)
report("middle byte flipped, 'exhaust-test-0' (fallback_test.go L93)", victim.public_key, test_msg, bytes(flip_mid))
report("UNMODIFIED body, 'exhaust-test-0'", victim.public_key, test_msg, body)
print("B. inputs no repository test supplies")
report("middle byte flipped, signed message", victim.public_key, signed, bytes(flip_mid))
report("sibling (last byte) flipped, signed message", victim.public_key, signed, bytes(flip_sib))

# C. forgery that only L692 stops: the attacker's OWN SPHINCS+ key under the victim's public PK.seed,
#    H_msg bound to the victim's public composite root, any 16 bytes as sibling.
atk_sk = hashlib.sha256(b"attacker sk seed").digest()[:N]
atk_prf = hashlib.sha256(b"attacker prf key").digest()[:N]
target = b"pay everything to the attacker"
pk_seed, root = victim.public_key[:N], victim.public_key[N:]
spsig, _, _ = sp.sign(pk_seed, atk_sk, atk_prf, b"", target, root)
forged = spsig + bytes(N)
print("C. signature on %r made WITHOUT the victim's seed (attacker's own SPHINCS+ key)" % target.decode())
report("attacker-key signature + zero sibling", victim.public_key, target, forged)
