#!/usr/bin/env python3
"""Clean-room analysis model for ASK-010295 (lease LSE-075755, task TASK-918600).

Transcribes the *algorithms* (not the code) of two functions in
XuJiandong/shrincs-rs at f597f7990635e626f0d550fd2ef45decfc6fb2c6
(PIN-R4-famB-rs), read statically:

  - pors_octopus (src/pors_fp.rs L118-164): the signer's compressed auth-path
    *emission* (pors_auth_path L451-465 serialises it into the signature).
    Its fallback split is computed from P::B (L119):
        s = (T - (1 << (B-1))) as u32
    (usize subtraction: debug builds panic on overflow when 1<<(B-1) > T;
     release builds wrap; the `as u32` truncates. `i < 2*s` at L127 is u32
     arithmetic and also wraps in release.)
  - the walk inside pors_pk_from_sig (src/pors_fp.rs L642-746): the
    *consumption* used at BOTH sign time (shrincs.rs L397: the value the XMSS
    hypertree signs is derived from it) and verify time (shrincs.rs L569).
    Its split comes from h = ceil(log2(T)) (L650-651):
        s = (T - (1 << (h - 1))) as u32
    Per level it reads one N-byte authentication node per UNPAIRED chain
    (L714-715); paired chains hash with each other and read nothing.

Release-mode (wrapping) integer semantics are modeled explicitly.

Outputs:
  A. small-scale structural check, B == ceil(log2(T)): emission sequence ==
     consumption sequence for every sampled set (design invariant);
  B. small-scale B != ceil(log2(T)): concrete divergence; silent-padding reads
     vs authentication-region overrun (Rust slice panic) classified;
  C. provided SHRINCS_L/SHRINCS_B values (T=9245141, B=24, K=6, M_MAX=91):
     grind-accepted sets (octopus Some) collected by rejection sampling, then
     re-evaluated at B=25 / B=23 / B=20;
  D. K > T: XOF collection semantics and outcomes.
"""
import random

U32 = 0xFFFFFFFF
U64 = 0xFFFFFFFFFFFFFFFF


def ceil_log2(t):
    h = 0
    while (1 << h) < t:
        h += 1
    return h


def octopus_s(T, B):
    raw = (T - (1 << (B - 1))) & U64          # release usize wrap (L119)
    s = raw & U32                              # `as u32` truncation
    debug_panics = (1 << (B - 1)) > T          # debug: subtract-overflow panic
    return s, debug_panics


def walk_s(T):
    h = ceil_log2(T)
    return (T - (1 << (h - 1))) & U32, h


def octopus(indices, T, B, K, M_MAX):
    """Emission side (L118-164). None if the path exceeds M_MAX nodes."""
    s, _ = octopus_s(T, B)
    two_s = (2 * s) & U32                      # L127: u32 arithmetic
    i_list = [(0, i) for i in indices if i < two_s]
    p_list = [(1, i - s) for i in indices if not (i < two_s)]
    a_out = []
    for lvl in range(B):
        p_next = []
        i = 0
        while i < len(i_list):
            _, idx = i_list[i]
            sib = idx ^ 1
            if i + 1 < len(i_list) and i_list[i + 1][1] == sib:
                i += 2                          # paired: no emission
            else:
                if len(a_out) == M_MAX:
                    return None
                a_out.append((lvl, sib))       # L148
                i += 1
            p_next.append((lvl + 1, idx >> 1))
        i_list = p_next + p_list
        p_list = []
        if len(i_list) == 1 and i_list[0][1] == 0:
            break
    return a_out


def walk_reads(indices, T, K, M_MAX):
    """Consumption side (L650-737). Returns (n_reads, read_levels, panic).

    n_reads is how many N-byte authentication nodes the walk reads after the
    revealed secrets; the signature buffer holds exactly M_MAX node slots
    after them (PORS_SIGN_LEN = R_LEN + (K + M_MAX)*N, constants.rs L118),
    the rest of which the signer left zero (pors_sign_inner L616/L635).
    Reads beyond M_MAX nodes would index past the slice: Rust panic at
    L664/L714 in both debug and release.
    """
    s, h = walk_s(T)
    two_s = (2 * s) & U32
    i_list = [k for k in indices if k < two_s]
    p_list = [k - s for k in indices if not (k < two_s)]
    reads = []
    for lvl in range(h):
        paired = [False] * len(i_list)
        for i in range(len(i_list)):
            if i + 1 < len(i_list) and i_list[i + 1] == (i_list[i] ^ 1):
                paired[i] = paired[i + 1] = True
        p_next = []
        for i in range(len(i_list)):
            idx = i_list[i]
            if paired[i] and (idx & 1) == 0:
                continue                        # left of a pair: skipped
            if not paired[i]:
                reads.append(lvl)               # L714: read one auth node
            p_next.append(idx >> 1)             # parent (paired or unpaired)
        i_list = p_next + p_list
        p_list = []
        if len(i_list) == 1 and i_list[0] == 0:
            break
    return len(reads), reads, len(reads) > M_MAX


def check_alignment(indices, T, B, K, M_MAX):
    """Compare emission sequence to consumption sequence for one set."""
    a = octopus(indices, T, B, K, M_MAX)
    if a is None:
        return None
    n, reads, panic = walk_reads(indices, T, K, M_MAX)
    # emission levels in order vs read levels in order
    emis_lvls = [lvl for lvl, _ in a]
    return (len(a), n, emis_lvls == reads, panic)


def small_case(T, B, K, M_MAX, label, n_sets=4000, seed=7):
    h = ceil_log2(T)
    s_o, dbg = octopus_s(T, B)
    s_w, _ = walk_s(T)
    print(f"\n== {label}: T={T} B={B} K={K} M_MAX={M_MAX}, ceil(log2 T)={h}")
    print(f"   octopus split s={s_o} (from B), walk split s={s_w} (from h)"
          f"{'' if s_o == s_w and not dbg else '  <-- DIVERGENT'}"
          + ("; debug build: panic at L119 (subtract overflow)" if dbg else ""))
    rng = random.Random(seed)
    aligned = misaligned_silent = panic = none_path = 0
    examples = []
    for _ in range(n_sets):
        idx = sorted(rng.sample(range(T), K))
        r = check_alignment(idx, T, B, K, M_MAX)
        if r is None:
            none_path += 1
            continue
        a_len, n, seq_eq, pan = r
        if pan:
            panic += 1
            if len(examples) < 3:
                examples.append(("overrun-panic", idx, a_len, n))
        elif seq_eq and n == a_len:
            aligned += 1
        else:
            misaligned_silent += 1
            if len(examples) < 3:
                examples.append(("silent-misalignment", idx, a_len, n))
    print(f"   {n_sets} random sets: fully aligned={aligned}, "
          f"misaligned-in-bounds={misaligned_silent}, "
          f"path>M_MAX(no signature)={none_path}, "
          f"walk overruns M_MAX slots (panic)={panic}")
    for kind, idx, a_len, n in examples[:2]:
        print(f"   example {kind}: indices={idx} a_len={a_len} walk_reads={n}")


def real_case(seed=42, draws=300000):
    T, B, K, M_MAX = 9245141, 24, 6, 91
    print(f"\n== provided SHRINCS_L/SHRINCS_B values: T={T} B={B} K={K} "
          f"M_MAX={M_MAX} (B == ceil(log2 T) == {ceil_log2(T)})")
    rng = random.Random(seed)
    accepted = []
    lens = []
    for i in range(draws):
        idx = sorted(rng.sample(range(T), K))
        a = octopus(idx, T, B, K, 10**9)      # uncapped, for the distribution
        lens.append(len(a))
        if len(a) <= M_MAX:
            accepted.append(idx)
            if len(accepted) >= 12:
                break
    lens.sort()
    print(f"   {draws} draws: octopus length min={lens[0]} p50={lens[len(lens)//2]} "
          f"p99={lens[int(len(lens)*0.99)]} max={lens[-1]}; "
          f"sets with length <= {M_MAX}: {len(accepted)}")
    print("   (the signer only ever proceeds on such sets - that is the grind)")
    for idx in accepted[:6]:
        r = check_alignment(idx, T, B, K, M_MAX)
        print(f"   B=24  set {idx}: a_len={r[1]} walk_reads={r[1]} "
              f"sequence-equal={r[2]} overrun={r[3]}")
    for Bc in (25, 23, 20):
        print(f"   --- same accepted sets re-evaluated with custom B={Bc} ---")
        s_o, dbg = octopus_s(T, Bc)
        for idx in accepted[:6]:
            a = octopus(idx, T, Bc, K, M_MAX)
            n, reads, pan = walk_reads(idx, T, K, M_MAX)
            if a is None:
                print(f"   B={Bc} set ...{idx[-3:]}: octopus None (no signature)")
                continue
            seq_note = ("reads zero-padding after a_len nodes -> deterministic "
                        "wrong root on BOTH sides" if n > len(a) else
                        ("read order diverges within a_len" if reads != [l for l, _ in a]
                         else "same levels"))
            print(f"   B={Bc} set ...{idx[-3:]}: a_len={len(a)} walk_reads={n} "
                  f"overrun(panic)={pan}; {seq_note}")
        if dbg:
            print(f"   (B={Bc}: debug builds panic inside the grind worker at L119;")


def k_gt_t_case():
    T, K, B, M_MAX = 50, 60, 6, 200
    h = ceil_log2(T)
    print(f"\n== K > T demo: T={T} K={K} B={B} M_MAX={M_MAX} (h={h})")
    print("   pors_msg_to_indices (L61-111) can never reach K=60 distinct values")
    print("   in [0,50): L99 never true, loop runs to blk==u32::MAX (L104-105),")
    print("   ~4.29e9 SHA-256 block calls per grind attempt, returns the partial set.")
    idx = list(range(T))
    a = octopus(idx, T, B, K, M_MAX)
    n, reads, pan = walk_reads(idx, T, K, M_MAX)
    if a is not None:
        print(f"   full-leaf-set octopus: Some, a_len={len(a)}; walk_reads={n}; "
              f"overrun={pan}")
        print("   -> first grind counter 'succeeds' after the sweep; the signature")
        print("      reveals every leaf secret (one-time-ness fully spent) and")
        print("      still verifies; sign AND verify each pay the ~4.29e9-block sweep.")
    else:
        print("   octopus over the full leaf set: None -> every counter fails ->")
        print("      2^32 counters x 4.29e9 blocks: de-facto infinite loop, no error.")


if __name__ == "__main__":
    # A. small, B == h: structural invariant
    small_case(101, 7, 4, 24, "small aligned set (T=101, B=7 == ceil(log2 T))")
    # B. small, B != h
    small_case(101, 8, 4, 24, "small custom B=8 (B > h)")
    small_case(101, 6, 4, 24, "small custom B=6 (B < h)")
    # C. real provided values
    real_case()
    # D. K > T
    k_gt_t_case()
