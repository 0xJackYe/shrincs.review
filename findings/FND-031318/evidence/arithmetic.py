#!/usr/bin/env python3
"""TASK-031013 / FND-031318 evidence: exact worst-case OP_RIPEMD160 compressions
per 4,000,000-weight-unit block at PIN-R3-net-node (src/script/interpreter.cpp
blob 2f3989308d270872db9e1c869b9084d232eb8925, commit d8b784533619).

Model of the pinned code (line refs in the finding):
- RIPEMD-160/SHA-256/SHA-1 pad with 1 byte 0x80 + zeros + 8-byte length, 64-byte
  blocks: an n-byte input takes ceil((n+9)/64) compressions (ripemd160.cpp
  L273-279).
- 0xc2 (P2MR PQC leaf): witness elements and pushes <= 6000 bytes
  (interpreter.h L295; interpreter.cpp L547, L561-562, L2093-2097).
- 0xc0 (tapscript v1): <= 520 bytes (MaxScriptElementSize).
- No script-size cap and no opcode-count cap for tapscript-like sigversions
  (interpreter.cpp L541, L564-569 apply to BASE and WITNESS_V0 only).
- Stack+altstack <= 1000 items (script.h L44; interpreter.cpp L1336, L2090).
- Final main stack must be exactly one truthy item (interpreter.cpp L2103-2104).
- Weight = 3*base_size + total_size: each non-witness byte costs 4 WU, each
  witness byte (marker, flag, witness serialization) costs 1 WU.
- Control block: P2MR (v2) = 1 + 32m bytes, m>=1 needed for execution
  (interpreter.h L261; interpreter.cpp L2270-2277); taproot (v1) = 33 + 32m,
  m=0 executes. Item cost below uses the 33-byte minimum in both cases.

Attack script (byte-optimal repeated hash of one large element e):
  prologue  OP_DUP OP_DUP                     (2 bytes: [e] -> [e,e,e])
  cycle     OP_3DUP + 3x (OP_RIPEMD160 OP_DROP)   (7 bytes, +3 hashes, stack back to [e,e,e])
  single    OP_DUP OP_RIPEMD160 OP_DROP       (3 bytes, +1 hash, stack back to [e,e,e])
  epilogue  OP_2DROP                          (1 byte: [e,e,e] -> [e], truthy)
Every hash is on a full copy of e (94 compressions for 5944 <= e <= 6000 bytes;
9 compressions for 504 <= e <= 520 bytes). All opcodes exist in tapscript-like
leaves (interpreter.cpp L809-842, L908-916, L1136-1160) and none is OP_SUCCESSx,
so the pre-scan at L2071-2087 runs the script rather than short-circuiting.
"""

def comp(n):  # compressions for an n-byte hash input
    return -(-(n + 9) // 64)

def varint(n):  # CompactSize length in bytes
    if n <= 252: return 1
    if n <= 0xffff: return 3
    if n <= 0xffffffff: return 5
    return 9

def best_hashes(budget):
    """max 3a+b s.t. 7a+3b <= budget, a,b >= 0 integers (a cycles, b singles)"""
    best = (-1, None, None)
    a = budget // 7
    for aa in range(max(0, a - 3), a + 1):
        rem = budget - 7 * aa
        if rem < 0: continue
        b = rem // 3
        h = 3 * aa + b
        if h > best[0]:
            best = (h, aa, b)
    return best

def block_case(name, elem_bytes, elem_comps, W_budget):
    # one-input transaction, one 10-byte output (OP_TRUE), empty scriptSig
    base = 4 + 1 + 41 + 1 + 10 + 4              # version, in-count, input, out-count, output, locktime
    w_base = 4 * base                            # non-witness bytes cost 4 WU each
    wit = 2 + 1 + (varint(elem_bytes) + elem_bytes) + 34   # marker+flag, item count, element item, control item
    # script bytes S = 2 (DUP DUP) + 7a + 3b + 1 (2DROP); varint(S) = 5 for S > 65535
    fixed = w_base + wit + 5                     # includes the 5-byte script-length prefix
    budget = W_budget - fixed - 3                # minus the 3 non-cycle script bytes
    h, a, b = best_hashes(budget)
    S = 3 + 7 * a + 3 * b
    W = fixed + S
    hashes = h
    compressions = hashes * elem_comps
    copies = (2 + 3 * a + b) * elem_bytes        # bytes memcpy'd by DUP/3DUP
    print(f"{name}:")
    print(f"  element {elem_bytes} B -> {elem_comps} compressions/hash")
    print(f"  cycles a={a}, singles b={b}, script S={S} B, tx weight W={W}")
    print(f"  OP_RIPEMD160 executions: {hashes:,}")
    print(f"  compressions per {W_budget:,} WU block: {compressions:,}")
    print(f"  compressions per WU: {compressions / W_budget:.6f} (marginal {elem_comps * 3 / 7:.6f})")
    print(f"  element bytes copied by dup opcodes: {copies:,}")
    print()
    return hashes, compressions, W

print("compressions per element size:")
for n in (504, 520, 5944, 6000, 6001):
    print(f"  {n} B -> {comp(n)}")
assert comp(5944) == 94 and comp(504) == 9 and comp(6000) == 94
print()

# 0xc2: smallest element that still needs 94 compressions is 5944 bytes
h2, c2, W2 = block_case("P2MR 0xc2 leaf (PQC), one 1-input tx", 5944, comp(5944), 4_000_000)
# 0xc0: smallest element that still needs 9 compressions is 504 bytes
h0, c0, W0 = block_case("tapscript 0xc0 leaf (P2TR script path), one 1-input tx", 504, comp(504), 4_000_000)

# Legacy (BASE): scripts pre-stored in UTXO scriptPubKeys; spending block pays
# only 41 base bytes per input (164 WU). 201-op cap: 2+7*28+1 = 199 ops -> 84 hashes.
ops = 2 + 7 * 28 + 1
assert ops <= 201
hashes_per_input = 3 * 28
comps_per_input = hashes_per_input * comp(504)
fixed_base = 4 + 1 + 1 + 10 + 4                # version, in-count, out-count, output, locktime
N = (4_000_000 - 4 * fixed_base) // 164
Wl = 4 * (fixed_base + 41 * N)
hl = N * hashes_per_input
cl = hl * comp(504)
print(f"legacy bare scriptPubKey (201-op cap, 84 hashes per input):")
print(f"  inputs N={N}, weight W={Wl}")
print(f"  OP_RIPEMD160 executions: {hl:,}")
print(f"  compressions per 4,000,000 WU block: {cl:,}")
print(f"  compressions per WU: {cl / 4_000_000:.6f}")
print()

print(f"ratios: 0xc2/0xc0 = {c2 / c0:.4f}, 0xc2/legacy = {c2 / cl:.4f}")
print(f"FND-000187 3-byte-step ceiling (4e6 * 94/3): {4_000_000 * 94 // 3:,}")
print(f"exact 0xc2 count is {c2 / (4_000_000 * 94 / 3) - 1:+.3%} vs that ceiling")
print()

# Mempool-standard 0xc2 transaction (MAX_STANDARD_TX_WEIGHT = 400,000)
h400, c400, W400 = block_case("P2MR 0xc2 leaf, one standard-weight tx (400,000 WU cap)", 5944, comp(5944), 400_000)

# memory amplification: 1000 stack items x 6000 B
print(f"max stack bytes: {1000 * 6000:,} B = {1000 * 6000 / 1_048_576:.2f} MiB")
