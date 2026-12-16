#!/usr/bin/env python3
"""Clean-room arithmetic model for flockroot base_2b on a 32-bit usize target.

Reads no upstream code and executes no contributor code. It models only the
integer arithmetic of src/shrincs.rs lines 363-378 at the pinned commit
246f2559e7447f2471f5b0cddfb625232b7ce00d under ILP32 release semantics
(usize = 32 bits, overflow checks off so multiplication and addition wrap).
"""
from math import gcd


def ilp32_base_2b_summary(N, bits, input_len, usize_bits=32, overflow_checks=False):
    mod = 1 << usize_bits
    mask = mod - 1
    exact_product = N * bits
    exact_needed = (exact_product + 7) // 8

    if overflow_checks:
        if input_len * 8 >= mod or exact_product >= mod:
            return {"outcome": "panic-overflow-or-assert", "exact_needed": exact_needed}

    lhs = (input_len * 8) & mask
    rhs = exact_product & mask
    if lhs < rhs:
        return {"outcome": "assert-panics", "lhs": lhs, "rhs": rhs, "exact_needed": exact_needed}

    total_iterations = exact_product
    # bit_offset is usize and starts at 0; each access uses bit_offset // 8.
    if total_iterations == 0:
        max_byte_index = None
    else:
        last_iter_bit_offset = (total_iterations - 1) & mask
        # The wrap cycle is 2^usize_bits, which is divisible by 8, so the
        # maximum byte index over all iterations is the maximum over one cycle.
        if total_iterations >= mod:
            max_byte_index = (mod - 1) // 8
        else:
            max_byte_index = last_iter_bit_offset // 8

    out_of_bounds = max_byte_index is not None and max_byte_index >= input_len
    shortfall = exact_needed - input_len
    return {
        "outcome": "returns-with-short-input" if (not out_of_bounds and shortfall > 0) else
                   ("loop-out-of-bounds-panic" if out_of_bounds else "returns-with-enough-input"),
        "lhs_mod_2_pow_usize": lhs,
        "rhs_mod_2_pow_usize": rhs,
        "exact_needed_bytes": exact_needed,
        "input_len_bytes": input_len,
        "shortfall_bytes": shortfall,
        "total_bit_iterations": total_iterations,
        "usize_cycle_bits": mod,
        "cycles": total_iterations // mod,
        "max_byte_index_accessed": max_byte_index,
        "all_indices_in_bounds": not out_of_bounds,
        "second_half_repeats_first": total_iterations >= mod and N % 2 == 0,
    }


def scaled_8bit_simulation():
    """Iteration-by-iteration simulation with an 8-bit usize to observe the loop."""
    N, bits, input_len, mod = 32, 16, 32, 256
    req = N * bits
    lhs = (input_len * 8) % mod
    rhs = req % mod
    assert lhs == 0 and rhs == 0
    assert (req + 7) // 8 == 64 > input_len
    bit_offset = 0
    outputs = []
    max_idx = -1
    for _ in range(N):
        parsed = 0
        for _ in range(bits):
            idx = bit_offset // 8
            max_idx = max(max_idx, idx)
            if idx >= input_len:
                return {"error": "out of bounds", "idx": idx}
            byte = (idx * 37 + 11) & 0xFF  # deterministic stand-in content
            bit = (byte >> (7 - bit_offset % 8)) & 1
            parsed = ((parsed << 1) | bit) & 0xFFFFFFFF
            bit_offset = (bit_offset + 1) % mod
        outputs.append(parsed)
    half = N // 2
    return {
        "N": N, "bits": bits, "input_len": input_len, "required": (req + 7) // 8,
        "lhs": lhs, "rhs": rhs, "max_idx": max_idx,
        "halves_identical": outputs[:half] == outputs[half:],
        "returned": len(outputs),
    }


if __name__ == "__main__":
    print("== Exact MIS-001145 witness on ILP32 release ==")
    print(ilp32_base_2b_summary(N=131072, bits=65536, input_len=536870912))
    print("\n== Same call on LP64 release (per MIS evidence) ==")
    print(ilp32_base_2b_summary(N=131072, bits=65536, input_len=536870912, usize_bits=64))
    print("\n== Same call on ILP32 with overflow checks on ==")
    print(ilp32_base_2b_summary(N=131072, bits=65536, input_len=536870912, overflow_checks=True))
    print("\n== Scaled 8-bit-usize iteration simulation ==")
    print(scaled_8bit_simulation())
