#!/usr/bin/env python3
"""My own model (standard library only) of the SPHINCS+ signature layout in
andrepatta/hashsig at da711b11f03c4af0d610996f89848e9e15770b73, at the
parameters of the go/sphincs tests. It recomputes, from the cited constants,
which signature field each tampered byte in the Go tests lands in.
No upstream or contributor code is executed; every number below is copied
from or derived from the cited pinned lines."""

# go/sphincs/sphincs_test.go L33-47 (spTestParams)
N, H, D = 16, 4, 2
PORS = dict(N=16, K=3, ALog2=3, RBits=16, MMax=5)
WOTS_ARGS = dict(n=16, m=16, w=16, z=0, s=240, rBits=24)  # NewWOTSPlusCParams(16,16,16,0,240,24)

# go/wotsc/wots.go L86-125: len1 = ceil(m*8/log2 w); Ell = len1 - z; SigSize = Ell*N + ceil(rBits/8)
logW = WOTS_ARGS['w'].bit_length() - 1
len1 = -(-(WOTS_ARGS['m'] * 8) // logW)
ell = len1 - WOTS_ARGS['z']
wots_sig = ell * WOTS_ARGS['n'] + (WOTS_ARGS['rBits'] + 7) // 8

# go/sphincs/hypertree.go L52-60: per-layer XMSS of height H/D; SigSize = D * (WOTS sig + auth path)
layer_h = H // D
xmss_sig = wots_sig + layer_h * N          # go/xmss/xmss.go L58-60 (auth path = Height * N)
ht_sig = D * xmss_sig

# go/sphincs/sphincs.go L104-106: RSize = 2N (go/internal/hash/thash.go L105-115 returns sum[:2*p.N])
r_size = 2 * N
# go/pors/pors.go L144-146: EmbeddedSigSize = K*N + MMax*N (no counter in embedded mode)
emb = PORS['K'] * PORS['N'] + PORS['MMax'] * PORS['N']
sig_size = r_size + emb + ht_sig           # go/sphincs/sphincs.go L110-112

# go/sphincs/sphincs.go L185-188 (Sign appends r, porsBody, htSig) and L227-231 (PKFromSig slices the same)
fields = [("R (randomness)", 0, r_size)]
off = r_size
# go/pors/pors.go L412-421 assembleEmbedded / L443-452 PKFromSigEmbedded: K revealed secrets, then MMax auth values
for i in range(PORS['K']):
    fields.append((f"PORS+FP revealed secret {i}", off, off + N)); off += N
for i in range(PORS['MMax']):
    fields.append((f"PORS+FP auth set value {i}", off, off + N)); off += N
for layer in range(D):
    fields.append((f"hypertree layer {layer} WOTS+C signature", off, off + wots_sig)); off += wots_sig
    fields.append((f"hypertree layer {layer} auth path", off, off + layer_h * N)); off += layer_h * N
assert off == sig_size

def field_of(b):
    for name, lo, hi in fields:
        if lo <= b < hi:
            return f"{name} [{lo}, {hi})"
    raise ValueError(b)

print(f"N={N} H={H} D={D} PORS={PORS}")
print(f"WOTS+C: len1={len1} Ell={ell} sig={wots_sig} bytes; XMSS layer sig={xmss_sig}; hypertree sig={ht_sig}")
print(f"RSize=2N={r_size}; PORS+FP embedded body={emb} bytes at [{r_size}, {r_size+emb}); total SigSize={sig_size}")
print("layout:")
for name, lo, hi in fields:
    print(f"  [{lo:4d}, {hi:4d})  {name}")
print()
print("tampered byte in each go/sphincs SPHINCS+ test (sphincs_test.go):")
tests = [
    ("TestSPHINCSTamperedRFails     L129 bad[0]",         0),
    ("TestSPHINCSTamperedPORSFails  L150 bad[sp.N+2]",    N + 2),
    ("TestSPHINCSTamperedHTFails    L171 bad[len(bad)-1]", sig_size - 1),
]
for label, b in tests:
    print(f"  {label:50s} -> byte {b:4d}: {field_of(b)}")
print()
print("the test comment (L149) says the first revealed PORS+FP secret sits at offset N =", N,
      "->", field_of(N))
print("where the first revealed secret actually sits:", r_size, "->", field_of(r_size))
print("an index that would land in it, as the test intends:", f"RSize()+2 = {r_size+2} ->", field_of(r_size + 2))
touched = {b for _, b in tests}
print("bytes of the PORS+FP body touched by any go/sphincs test:",
      sorted(b for b in touched if r_size <= b < r_size + emb) or "none")

# ---------------------------------------------------------------------------
# Second part: the only other test in the pin whose changed byte lies inside an
# embedded PORS+FP body, go/shrincs/fallback_test.go L90-93. Same formulas as
# above, at the fallback parameters.
# go/shrincs/shrincs.go L210-223 fallbackSPHINCS: N=16, H=40, D=5,
#   WOTS+C NewWOTSPlusCParams(16, 16, 256, 0, 2040, 32), PORS K=11, ALog2=14, MMax=118.
fN, fH, fD = 16, 40, 5
fK, fMMax = 11, 118
f_logW = (256).bit_length() - 1                 # log2Exact(256) = 8
f_len1 = -(-(16 * 8) // f_logW)                 # wots.go L88-91
f_wots = (f_len1 - 0) * 16 + (32 + 7) // 8      # wots.go L109, L116-125
f_xmss = f_wots + (fH // fD) * fN               # xmss.go L52-60
f_ht = fD * f_xmss                              # hypertree.go L58-60
f_r = 2 * fN                                    # sphincs.go L106
f_emb = fK * fN + fMMax * fN                    # pors.go L144-146
f_sp = f_r + f_emb + f_ht                       # sphincs.go L110-112
# go/shrincs/shrincs.go L577-579: Body = SPHINCS+ signature || stateful root (N bytes); L515-516 StatelessBodyLen
f_body = f_sp + fN
flip = f_body // 2                              # fallback_test.go L91: bad[len(bad)/2]
print()
print("fallback (go/shrincs, fallbackSPHINCS):")
print(f"  WOTS+C sig={f_wots}; XMSS layer sig={f_xmss}; hypertree sig={f_ht}; R={f_r}; PORS+FP body={f_emb}")
print(f"  SPHINCS+ sig={f_sp}; fallback Body={f_body}")
sks_lo, auth_lo, ht_lo = f_r, f_r + fK * fN, f_r + f_emb
print(f"  R [0, {f_r}), revealed sks [{sks_lo}, {auth_lo}), auth set [{auth_lo}, {ht_lo}), "
      f"hypertree [{ht_lo}, {f_sp}), stateful root [{f_sp}, {f_body})")
assert auth_lo <= flip < ht_lo
e, b = divmod(flip - auth_lo, fN)
print(f"  fallback_test.go L91 flips byte {flip}: inside the embedded PORS+FP body, "
      f"auth set entry {e} (0-based) of {fMMax}, byte {b} of it")
