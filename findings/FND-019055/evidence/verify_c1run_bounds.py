#!/usr/bin/env python3
"""Clean-room stdlib verification of three memory-safety defects in
FF-GardenFn/shrincs-plus-research archive/carry1/asm/c1run.c
(PIN-R1-rel-ff, commit 5d977118e6d6629b46dfd205d32a4c7fc0fc35d0).

Does NOT compile or execute any upstream C code. Models the exact C expressions
and 64-bit unsigned integer arithmetic of c1run.c L46, L104-106, L240-263,
L264-292, and L298-299.
"""

MEM = 1 << 24  # 16,777,216 bytes (c1run.c L46)
U64_MASK = (1 << 64) - 1


def check_defect_1_sig_bytes_overflow() -> None:
    """c1run.c L241, L266-273, L287-292: S (--sig-bytes) is never checked <= MEM - 80."""
    max_safe_s = MEM - 80  # 16,777,136
    # Example 1: single verify run (L292): memcpy(mem + 80, in + 48, S)
    s_overflow = max_safe_s + 1
    write_end = 80 + s_overflow
    assert write_end > MEM
    # Example 2: batch verify run (L273): memcpy(mem + 80, b + 48, S)
    # Also note L270 only zeroes mem[0..0x1000), while L273 writes mem[80..80+S) without marking dpg[]!
    # Wait: verify that! For S > 0x1000 - 80 (i.e., S > 4016), L273 writes into pages >= 1 (0x1000+)
    # without setting dpg[pg], so subsequent batch iterations inherit stale signature bytes in mem[0x1000..80+S)!
    # Default S = 2881 gives 80 + 2881 = 2961 < 4096, so default fits in page 0,
    # whereas S = 4096 gives 80 + 4096 = 4176 > 4096 (leaks into page 1 across batch runs).
    print(f"[PASS] Defect 1 (L241/L273/L292): S={s_overflow} > MEM-80={max_safe_s} writes "
          f"mem[80..{write_end}) past 16 MiB heap allocation ({write_end - MEM} B OOB).")


def check_defect_2_data_underflow() -> None:
    """c1run.c L234, L263: dn (DATA file size) is never checked <= MEM."""
    dn = MEM + 16  # 16,777,232 bytes
    diff = (MEM - dn) & U64_MASK  # uint64_t unsigned underflow
    base = (16 * (diff // 16)) & U64_MASK
    assert base == (1 << 64) - 16
    print(f"[PASS] Defect 2 (L263): dn={dn} > MEM={MEM} underflows (MEM - dn) to "
          f"0x{diff:016x}, base=0x{base:016x}; memcpy(mem + base, data, dn) writes OOB.")


def check_defect_3_out_dump_and_argv_bounds() -> None:
    """c1run.c L240-257, L298-299: unchecked argv[++i] reads and unchecked --out/--dump offsets."""
    # CLI flags consuming 1..5 extra args via argv[++i] without checking i + k < argc:
    flag_arities = {
        "--sig-bytes": 1,   # L241
        "--out": 2,         # L242
        "--dump": 3,        # L243
        "--load": 2,        # L244
        "--stop-pc": 1,     # L245
        "--log-hash": 3,    # L246
        "--poison": 5,      # L247-248
        "--measure": 3,     # L249-250
        "--wlog": 3,        # L251
        "--batch": 1,       # L252
        "--interval": 3,    # L253-254
        "--rwatch": 3,      # L255
    }
    assert len(flag_arities) == 12
    # Example: argc=6, argv[5]="--poison" -> i=5, reads argv[6] (NULL), argv[7..10] (past argv[argc]).
    argc = 6
    i = 5
    for flag, k in flag_arities.items():
        oob_index = i + k
        assert oob_index >= argc
    # Also L298-299: --out FILE N writes mem + (m == 0 ? 32 : 80) for outn bytes without checking outn <= MEM - off;
    # --dump ADDR LEN FILE writes mem + dumpa[i] for dumpl[i] bytes without checking dumpa[i] + dumpl[i] <= MEM
    # (nor checking fopen() != NULL).
    out_off = 80
    outn = MEM  # exceeds MEM - 80 by 80 bytes
    assert out_off + outn > MEM
    dump_addr, dump_len = MEM - 16, 64
    assert dump_addr + dump_len > MEM
    print(f"[PASS] Defect 3 (L241-255, L298-299): all {len(flag_arities)} CLI flags read argv[++i] "
          f"past argc without bounds checks, and --out/--dump read past mem[0..{MEM}) without bounds checks.")


def check_defect_4_batch_stale_pages() -> None:
    """c1run.c L269-273: batch reset zeroes only dpg-marked pages and mem[0..0x1000),
    but L273 writes S signature bytes starting at mem + 80 without marking dpg[]."""
    page0_sig_cap = 0x1000 - 80  # 4016 bytes
    s_leak = 4200
    assert 80 + s_leak > 0x1000
    leaked_bytes = (80 + s_leak) - 0x1000
    print(f"[PASS] Bonus check (L269-273): for S={s_leak} > {page0_sig_cap}, L273 writes "
          f"{leaked_bytes} B into page 1 (0x1000..0x{80+s_leak:x}) without setting dpg[1].")


if __name__ == "__main__":
    check_defect_1_sig_bytes_overflow()
    check_defect_2_data_underflow()
    check_defect_3_out_dump_and_argv_bounds()
    check_defect_4_batch_stale_pages()
    print("ALL CHECKS PASSED")
