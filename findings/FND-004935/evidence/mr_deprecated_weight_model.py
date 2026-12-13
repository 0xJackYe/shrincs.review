#!/usr/bin/env python3
"""Arithmetic model for FND-004935. Run: python -I mr_deprecated_weight_model.py

Question: does the deprecated Descriptor::max_satisfaction_weight return, for an mr()
descriptor, the quantity its own doc comment describes?

Source read (not built, not run): shrincsnet/rust-miniscript-dev at commit
5365f5e14b8cd98ed564e226441faf93ed03565c. Every formula below is my own transcription
of the arithmetic at the cited lines; no code of the crate is copied or executed.

  src/descriptor/mod.rs      L378-404  doc comment and the seven arms; Mr arm at L401
  src/descriptor/mr.rs       L336-347  MrKey::encoded_len
  src/descriptor/mr.rs       L432-442  MrKey::max_sig_size
  src/descriptor/mr.rs       L561-597  MrLeaf::script_size, witness elements, satisfaction size
  src/descriptor/mr.rs       L1029-1040 Mr::leaf_witness_size
  src/descriptor/mr.rs       L1327-1330, L1668-1670  the crate's own expected weights
  src/descriptor/segwitv0.rs L76-130   Wsh, new and deprecated
  src/descriptor/segwitv0.rs L354-372  Wpkh, new and deprecated
  src/descriptor/tr.rs       L381-472  Tr, new and deprecated

The quantity the doc comment describes ("documented" below), for an input whose
scriptSig is empty: 4 weight units for the one-byte scriptSig length (a non-witness
byte weighs 4), plus the whole witness field of the input: the varint of the number of
stack items, then every item with its length prefix (witness bytes weigh 1 each).
"""

def varint_len(n):
    return 1 if n < 0xfd else 3 if n <= 0xffff else 5

def item(n):
    """A witness item of n bytes with its length prefix."""
    return varint_len(n) + n

SHRINCS_PK, P521_PK, SECP_PK = 48, 66, 32
SHRINCS_SIG_MAX, P521_SIG, SECP_SIG = 5777, 132, 64

# name -> (encoded_len, max_sig_size with the stateless SHRINCS signature)
KEYS = {
    "shrincs":        (1 + SHRINCS_PK,                     SHRINCS_SIG_MAX + 1),
    "hybrid":         (1 + SHRINCS_PK + P521_PK,           P521_SIG + SHRINCS_SIG_MAX + 1),
    "hybrid_secp":    (1 + SHRINCS_PK + P521_PK + SECP_PK, SECP_SIG + P521_SIG + SHRINCS_SIG_MAX + 1),
    "p521":           (P521_PK,                            P521_SIG + 1),
    "p521_secp":      (P521_PK + SECP_PK,                  SECP_SIG + P521_SIG + 1),
}

def mr_leaf(keys, k, depth, multi):
    """Returns (stack items, total bytes of all items with prefixes) for one mr() leaf."""
    script = sum((1 if KEYS[x][0] < 76 else 2) + KEYS[x][0] + 1 for x in keys)
    if multi:
        script += 1 + 1                      # <k> (k <= 16 here) and OP_NUMEQUAL
    sizes = sorted((item(KEYS[x][1]) for x in keys), reverse=True)
    sat = sum(sizes[:k]) + (len(keys) - k)   # non-signing keys take an empty item: 1 byte
    control_block = 1 + 32 * depth
    n_items = len(keys) + 2                  # one per key, the leaf script, the control block
    return n_items, sat + item(script) + item(control_block)

def mr_row(name, keys, k, depth, multi):
    n_items, items = mr_leaf(keys, k, depth, multi)
    new = (varint_len(n_items) - varint_len(0)) + items       # mr.rs L1034-1039
    returned = new + 4                                        # mod.rs L401
    documented = 4 + varint_len(n_items) + items
    print(f"  {name:<46} items={n_items:<4} max_weight_to_satisfy={new:<7} "
          f"returned={returned:<7} documented={documented:<7} returned-documented={returned - documented:+d}")
    return new, returned - documented

print("A. mr() descriptors: value returned by the Mr arm against the documented quantity")
rows = [
    ("pk_mr(shrincs), single leaf, depth 0",        ["shrincs"], 1, 0, False),
    ("pk_mr(shrincs), depth 1",                     ["shrincs"], 1, 1, False),
    ("pk_mr(p521), depth 1",                        ["p521"], 1, 1, False),
    ("pk_mr(hybrid), depth 2  [crate test L1330]",  ["hybrid"], 1, 2, False),
    ("pk_mr(hybrid_secp), depth 1 [crate test L1670]", ["hybrid_secp"], 1, 1, False),
    ("multi_mr(2, 3 x p521_secp), depth 3",         ["p521_secp"] * 3, 2, 3, True),
    ("multi_mr(1, 250 x p521), depth 0",            ["p521"] * 250, 1, 0, True),
    ("multi_mr(1, 251 x p521), depth 0",            ["p521"] * 251, 1, 0, True),
    ("multi_mr(1, 252 x p521), depth 0",            ["p521"] * 252, 1, 0, True),
    ("multi_mr(1, 999 x p521), depth 128",          ["p521"] * 999, 1, 128, True),
]
gaps = set()
got = {}
for r in rows:
    new, gap = mr_row(*r)
    got[r[0]] = new
    gaps.add(gap)

# Cross-check of the transcription against the two weights the crate's own tests expect.
assert got["pk_mr(hybrid), depth 2  [crate test L1330]"] == (3 + 132 + 5777 + 1) + (1 + 118) + (1 + 65)
assert got["pk_mr(hybrid_secp), depth 1 [crate test L1670]"] == (3 + 64 + 132 + 5777 + 1) + (1 + 150) + (1 + 33)
print("  cross-check: the model reproduces the crate's expected 6098 and 6162 for max_weight_to_satisfy")
print(f"  set of differences over all mr() rows: {sorted(gaps)}")
assert gaps == {-1}

print()
print("B. The other arms of the same function whose scriptSig is empty: returned against documented")
other = set()

pk = 34                                                       # push opcode and 33-byte key
wpkh_returned = 4 + 1 + 73 + pk                               # segwitv0.rs L372
wpkh_documented = 4 + varint_len(2) + 73 + pk
print(f"  wpkh: returned={wpkh_returned} documented={wpkh_documented} "
      f"returned-documented={wpkh_returned - wpkh_documented:+d}")
other.add(wpkh_returned - wpkh_documented)

# wsh: max_sat_elems already counts the witness script (miniscript/mod.rs L197-202).
for stack_items, sat_size, script in ((1, 73, 35), (251, 251 * 73, 251 * 35), (252, 252 * 73, 252 * 35)):
    elems = stack_items + 1
    returned = 4 + item(script) + varint_len(elems) + sat_size     # segwitv0.rs L125-129
    documented = 4 + varint_len(stack_items + 1) + sat_size + item(script)
    print(f"  wsh, {stack_items} stack items: returned-documented={returned - documented:+d}")
    other.add(returned - documented)

tr_key_returned = 4 + 1 + 1 + 65                              # tr.rs L444
tr_key_documented = 4 + varint_len(1) + item(65)
print(f"  tr key path: returned={tr_key_returned} documented={tr_key_documented} "
      f"returned-documented={tr_key_returned - tr_key_documented:+d}")
other.add(tr_key_returned - tr_key_documented)

def tr_script(label, stack_items, counts_script, sat_size, script, depth):
    # max_sat_elems counts the leaf script for a miniscript leaf, not for a multi_mux leaf
    max_sat_elems = stack_items + (1 if counts_script else 0)
    cb = 33 + 32 * depth
    returned = 4 + varint_len(max_sat_elems + 2) + sat_size + item(script) + item(cb)   # tr.rs L455-467
    documented = 4 + varint_len(stack_items + 2) + sat_size + item(script) + item(cb)
    new = (varint_len(max_sat_elems + 1) - varint_len(0)) + sat_size + item(script) + item(cb)  # tr.rs L407-418
    print(f"  tr script path, {label}: returned-documented={returned - documented:+d} "
          f"(returned - max_weight_to_satisfy = {returned - new})")
    other.add(returned - documented)

tr_script("miniscript leaf, 1 stack item", 1, True, 66, 34, 0)
tr_script("miniscript leaf, 250 stack items", 250, True, 250 * 66, 250 * 34, 0)
tr_script("miniscript leaf, 251 stack items", 251, True, 251 * 66, 251 * 34, 0)
tr_script("multi_mux leaf, 1 key", 1, False, 66, 36, 0)
tr_script("multi_mux leaf, 251 keys", 251, False, 316, 8787, 0)

print(f"  set of differences over the other arms: {sorted(other)}")
assert min(other) == 0

print()
print("RESULT: for every mr() row the returned value is 1 weight unit below the documented")
print("quantity; no other modelled arm returns less than the documented quantity.")
