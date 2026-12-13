# Make stateful signatures whose WOTS+C digits sum to something other than 240, with honestly computed chains,
# by asking the reference signer to grind for a different sum. Reference code is imported unmodified.
import sys, hashlib
sys.path.insert(0, '/src/impl')
import shrincs as S
seed = hashlib.sha256(b'off-sum key').digest() + hashlib.sha256(b'off-sum key 2').digest()[:16]
sk, pk = S.shrincs_keygen(seed, bytes([0, 3]))
print('pubkey,message,ctx,signature,digit_sum,reference_verdict')
for target in (240, 239, 241, 225, 255):
    msg = b'off-sum vector %d' % target
    S.WOTS_C_CONSTANT_SUM = target
    sig = S.shrincs_sign(msg, b'', sk, 1, None)
    S.WOTS_C_CONSTANT_SUM = 240
    print(','.join([pk.hex(), msg.hex(), '', sig.hex(), str(target), str(int(bool(S.shrincs_verify(msg, sig, b'', pk))))]))
