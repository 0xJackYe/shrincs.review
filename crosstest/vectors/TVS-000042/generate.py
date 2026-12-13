"""R1 framing oracle. Every length includes the indicator byte."""
import json


def frame(indicator):
    if indicator == 255:
        hypertree = 5 * (35 + 9) * 16
        fors = 10 * (1 + 13) * 16
        return None, 0, 1 + 16 + fors + hypertree
    depth = 255 - indicator
    width = (min(depth, 64) + 7) // 8
    return depth, width, 1 + 16 + width + 2 + 32 * 16 + depth * 16


def vector(indicator):
    depth, width, n = frame(indicator)
    # Swap in an allowed length belonging to another indicator.
    other = frame((indicator + 1) % 256)[2]
    return {
        "format": "shrincs-vector/1", "op": "verify_length", "id": f"042-{indicator:02x}",
        "input": {"indicator": indicator, "total_bytes": [n - 1, n, n + 1, other]},
        "expected": {"depth": depth, "index_bytes": width, "required_bytes": n,
                     "length_matches": [False, True, False, False]},
        "reason": "SHRINCS.md:454-455,2889,3295-3298" if indicator == 255
                  else "SHRINCS.md:436-437,3300-3320",
        "observed_by_inspection": {"reference": "same-size-rule", "node": "same-size-rule",
                                   "wallet": "same-size-rule"},
    }


if __name__ == "__main__":
    for b in range(256):
        print(json.dumps(vector(b), separators=(",", ":"), sort_keys=True))
