"""Decode leaf height and index from chialisp-shrincs vectors.json, following
verify.clsp L56-61, and list per-level child-order bits for the FXMSS path walk
(verify.clsp L47-52: walk from HEIGHT to 255, test (logand INDEX 1), shift right).
Compares the bit test with the alternative test INDEX > 0 at every level.
Reads one data file given as argv[1]; imports only json and sys."""
import json
import sys

data = json.load(open(sys.argv[1]))
rows = [(v, True) for v in data['vectors']] + [(v, False) for v in data['rejected_vectors']]
total_steps = disagree = even_nonzero = odd = zero = 0
for v, positive in rows:
    sig = bytes.fromhex(v['signature'])
    height = sig[0]
    if height == 255:
        print(f"{v['name']:28s} positive={positive} stateless len={len(sig)}")
        continue
    depth = 255 - height
    isize = 8 if depth > 64 else (depth + 7) >> 3
    start = 17 + isize
    index = int.from_bytes(sig[17:start], 'big')
    ok_len = len(sig) == start + 514 + 16 * depth
    ok_range = index < (1 << min(depth, 64))
    steps = []
    i = index
    for h in range(height, 255):
        bit = i & 1
        gt = 1 if i > 0 else 0
        total_steps += 1
        if bit != gt:
            disagree += 1
        if bit == 0 and i > 0:
            even_nonzero += 1
        if bit:
            odd += 1
        if i == 0:
            zero += 1
        steps.append(bit)
        i >>= 1
    first_zero_above_one = any(steps[k] == 0 and any(steps[k + 1:]) for k in range(len(steps)))
    print(f"{v['name']:28s} positive={positive} height={height} depth={depth} isize={isize} "
          f"index={index} (bin {bin(index)}) len_ok={ok_len} range_ok={ok_range} "
          f"steps={len(steps)} odd_steps={sum(steps)} zero_below_one={first_zero_above_one}")
print(f"stateful path steps={total_steps} odd={odd} index_zero={zero} "
      f"even_nonzero={even_nonzero} bit_vs_gt0_disagree={disagree}")
