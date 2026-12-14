#!/usr/bin/env python3
"""Own model of the signature selection in MrLeaf::satisfy (not upstream code).

The rule is re-typed from reading shrincsnet/rust-miniscript-dev at commit
5365f5e14b8cd98ed564e226441faf93ed03565c, src/descriptor/mr.rs lines 624-656:
collect one optional signature per key of the leaf, give up if fewer than k
are present, sort the present ones by (length, key position), blank every one
after the first k, and return the items in reverse key order.

Four one-line variants of lines 645-648 are modelled beside it. The script
feeds all five functions
  (A) every signature set that a test of rust-miniscript-dev or of bdk-dev
      (commit 88a2202a87c4cce92db474c5c0c4997ada2d4cab) hands to the function,
      as listed in the finding, and
  (B) signature sets with more signatures than the threshold,
and prints where the variants differ. No upstream code is imported or run.
A signature is modelled by its length in bytes only. When the leaf script is
evaluated, a non-empty item counts as one valid signature.

Usage: python3 -I selection_model.py
"""

# --- the rule as read, and four variants of mr.rs lines 645-648 --------------


def _present(sigs):
    return [(n, i) for i, n in enumerate(sigs) if n is not None]


def _finish(sigs):
    # mr.rs 649-655: reverse key order; a key without a signature gets an empty item.
    return [n if n is not None else 0 for n in reversed(sigs)]


def as_read(lengths, k):
    sigs = list(lengths)
    available = _present(sigs)
    if len(available) < k:                # lines 642-644
        return None
    available.sort()                      # line 645
    for _, i in available[k:]:            # line 646
        sigs[i] = None                    # line 647
    return _finish(sigs)


def keep_all(lengths, k):
    """Variant 1: the loop of lines 646-648 removed."""
    sigs = list(lengths)
    available = _present(sigs)
    if len(available) < k:
        return None
    return _finish(sigs)


def no_sort(lengths, k):
    """Variant 2: line 645 removed (the first k keys that have a signature win)."""
    sigs = list(lengths)
    available = _present(sigs)
    if len(available) < k:
        return None
    for _, i in available[k:]:
        sigs[i] = None
    return _finish(sigs)


def keep_largest(lengths, k):
    """Variant 3: line 645 sorts in descending order."""
    sigs = list(lengths)
    available = _present(sigs)
    if len(available) < k:
        return None
    available.sort(reverse=True)
    for _, i in available[k:]:
        sigs[i] = None
    return _finish(sigs)


def later_key_wins_ties(lengths, k):
    """Variant 4: among equal lengths the later key is kept first."""
    sigs = list(lengths)
    available = _present(sigs)
    if len(available) < k:
        return None
    available.sort(key=lambda t: (t[0], -t[1]))
    for _, i in available[k:]:
        sigs[i] = None
    return _finish(sigs)


VARIANTS = [
    ("rule as read", as_read),
    ("1 keep all", keep_all),
    ("2 no sort", no_sort),
    ("3 keep largest", keep_largest),
    ("4 later key wins ties", later_key_wins_ties),
]

# --- the leaf script: <K1> CHECKSIG <K2> CHECKSIGADD ... <k> NUMEQUAL --------


def script_accepts(witness, k):
    """An empty item adds nothing; a non-empty one (assumed valid) adds one."""
    return sum(1 for n in witness if n > 0) == k


def witness_bytes(witness):
    # Length prefix: one byte up to 252 bytes, three bytes above.
    return sum((1 if n < 253 else 3) + n for n in witness)


# --- (A) every signature set a test hands to MrLeaf::satisfy -----------------
# (repository, test, line of the call, leaf, k, signature length per key)

N = None
MS = "rust-miniscript-dev"
BDK = "bdk-dev"
T1 = "descriptor"
T2 = "psbt_update_and_finalize"
T3 = "secp256k1_hybrid_psbt_finalize"
T4 = "checksigadd_multisig_with_secp256k1_hybrid_keys"

TESTED = [
    (MS, T1, 1315, "pk_mr #0", 1, [N]),
    (MS, T1, 1315, "pk_mr #1", 1, [N]),
    (MS, T1, 1315, "pk_mr #2", 1, [N]),
    (MS, T1, 1317, "pk_mr #0", 1, [549]),
    (MS, T1, 1317, "pk_mr #1", 1, [N]),
    (MS, T1, 1317, "pk_mr #2", 1, [133]),
    (MS, T1, 1324, "pk_mr #0", 1, [549]),
    (MS, T1, 1324, "pk_mr #1", 1, [N]),
    (MS, T1, 1324, "pk_mr #2", 1, [N]),
    (MS, T2, 1394, "pk_mr #0", 1, [N]),
    (MS, T2, 1394, "pk_mr #1", 1, [N]),
    (MS, T2, 1401, "pk_mr #0", 1, [N]),
    (MS, T2, 1401, "pk_mr #1", 1, [132]),
    (MS, T3, 1738, "pk_mr", 1, [745]),
    (MS, T3, 1738, "multi_mr 2-of-2", 2, [N, N]),
    (MS, T3, 1760, "pk_mr", 1, [N]),
    (MS, T3, 1760, "multi_mr 2-of-2", 2, [196, N]),
    (MS, T3, 1764, "pk_mr", 1, [N]),
    (MS, T3, 1764, "multi_mr 2-of-2", 2, [196, 197]),
    (BDK, T4, 889, "multi_mr 2-of-3 PQC", 2, [745, N, N]),
    (BDK, T4, 889, "multi_mr 2-of-3 ECC", 2, [N, N, N]),
    (BDK, T4, 892, "multi_mr 2-of-3 PQC", 2, [745, N, 549]),
    (BDK, T4, 892, "multi_mr 2-of-3 ECC", 2, [N, N, N]),
    (BDK, T4, 939, "multi_mr 2-of-3 PQC", 2, [N, N, N]),
    (BDK, T4, 939, "multi_mr 2-of-3 ECC", 2, [N, 132, N]),
    (BDK, T4, 943, "multi_mr 2-of-3 PQC", 2, [N, N, N]),
    (BDK, T4, 943, "multi_mr 2-of-3 ECC", 2, [N, 132, 196]),
]

# --- (B) more signatures than the threshold ----------------------------------

OVERSIGNED = [
    ("bdk-dev tests/p2mr.rs 911-921: the PSBT with three signatures, built and never finalized",
     2, [761, 681, 565]),
    ("2-of-3, three SHRINCS keys at the same counter (equal lengths)",
     2, [565, 565, 565]),
    ("2-of-3, the lengths of the multi_mux test (mux.rs 786-792)",
     2, [64, 548, 64]),
    ("3-of-5, SHRINCS keys at counters 4, 0, 2, 1, 3",
     3, [613, 549, 581, 565, 597]),
]


def show(w):
    return "None" if w is None else "[" + ", ".join(str(n) if n else "<>" for n in w) + "]"


def main():
    print("A. Signature sets the tests hand to MrLeaf::satisfy")
    most, agree = None, 0
    for repo, test, line, leaf, k, lengths in TESTED:
        present = sum(1 for n in lengths if n is not None)
        most = present - k if most is None else max(most, present - k)
        outs = [fn(lengths, k) for _, fn in VARIANTS]
        same = all(o == outs[0] for o in outs)
        agree += same
        print("   %-19s %-47s L%-4d %-19s k=%d present=%d -> %-15s %s" % (
            repo, test, line, leaf, k, present, show(outs[0]),
            "all five agree" if same else "VARIANTS DIFFER"))
    print("   calls: %d | all five functions agree on: %d | largest (present - k): %d"
          % (len(TESTED), agree, most))
    assert agree == len(TESTED) and most == 0

    print()
    print("B. More signatures than the threshold (witness items, last key first)")
    differ = 0
    for name, k, lengths in OVERSIGNED:
        print("   %s" % name)
        print("     lengths by key: %s, k = %d" % (lengths, k))
        base = as_read(lengths, k)
        any_differs = False
        for label, fn in VARIANTS:
            w = fn(lengths, k)
            any_differs = any_differs or w != base
            line = "     %-22s %-26s %5d bytes  script %-8s%s" % (
                label, show(w), witness_bytes(w),
                "accepts" if script_accepts(w, k) else "REJECTS",
                "" if w == base else "<- differs from the rule as read")
            print(line.rstrip())
        differ += any_differs
    print("   sets on which at least one variant differs: %d of %d" % (differ, len(OVERSIGNED)))


if __name__ == "__main__":
    main()
