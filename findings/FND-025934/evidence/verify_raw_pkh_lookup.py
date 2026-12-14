#!/usr/bin/env python3
"""Clean-room model of the RawPkH lookup paths and the andor counterexample.

Models the data flow in rust-miniscript-dev src/miniscript/satisfy.rs at
5365f5e14b8cd98ed564e226441faf93ed03565c and the script semantics of
andor(c:expr_raw_pk_h(H_A), pk(B), pk(C)). No upstream code is executed.
"""

EMPTY = b""
PUB_A = b"\x02" + b"\x11" * 32
PUB_B = b"\x02" + b"\x22" * 32
PUB_C = b"\x02" + b"\x33" * 32
SIG_A = b"\x30" * 71
SIG_C = b"\x30" * 71
H_A = b"hash160:" + PUB_A


class Satisfier:
    """A valid Satisfier that only fills the documented ECDSA pkh map."""

    def __init__(self):
        self.ecdsa_pkh_map = {H_A: (PUB_A, SIG_A)}

    def lookup_raw_pkh_pk(self, pkh):
        return None

    def lookup_raw_pkh_ecdsa_sig(self, pkh):
        return self.ecdsa_pkh_map.get(pkh)


sat = Satisfier()


def provider_lookup_raw_pkh_pk(pkh):
    return sat.lookup_raw_pkh_pk(pkh)


def provider_lookup_raw_pkh_ecdsa_sig(pkh):
    item = sat.lookup_raw_pkh_ecdsa_sig(pkh)
    return None if item is None else item[0]


def pkh_public_key(pkh):
    # satisfy.rs L842-844: ECDSA arm uses only provider_lookup_raw_pkh_pk.
    pk = provider_lookup_raw_pkh_pk(pkh)
    return "Unavailable" if pk is None else ("Stack", [pk])


def pkh_signature(pkh):
    # satisfy.rs L860-865: ECDSA arm uses provider_lookup_raw_pkh_ecdsa_sig.
    pk = provider_lookup_raw_pkh_ecdsa_sig(pkh)
    return "Impossible" if pk is None else ("Stack", ["<sig for pkh>", pk])


def combine(left, right):
    if left == "Impossible" or right == "Impossible":
        return "Impossible"
    if left == "Unavailable" or right == "Unavailable":
        return "Unavailable"
    return ("Stack", left[1] + right[1])


a_sat = pkh_signature(H_A)
a_nsat = pkh_public_key(H_A)
b_sat = "Impossible"           # no signature for B
c_sat = ("Stack", [SIG_C])      # C signs
path_ab = combine(a_sat, b_sat) # satisfy.rs L1456, first argument
path_ac = combine(a_nsat, c_sat) # satisfy.rs L1456, second argument

print("RawPkH satisfaction available via lookup_raw_pkh_ecdsa_sig:", a_sat[0] == "Stack")
print("RawPkH dissatisfaction:", a_nsat)
print("andor path a & b:", path_ab)
print("andor path !a & c:", path_ac)

assert a_sat[0] == "Stack"
assert a_nsat == "Unavailable"
assert path_ab == "Impossible"
assert path_ac == "Unavailable"

# Minimal stack machine for the three concrete branches. Checks are dummy
# predicates: HASH160 matches our table and CHECKSIG accepts a non-empty
# signature for the key that precedes it.
def check_raw_pkh(stack):
    pub = stack.pop()
    sig = stack.pop()
    assert pub == PUB_A
    ok = (sig != EMPTY and sat.lookup_raw_pkh_ecdsa_sig(H_A) == (pub, sig))
    stack.append(ok)


def check_pk(stack, pub):
    sig = stack.pop()
    stack.append(sig != EMPTY and sig == {PUB_B: None, PUB_C: SIG_C}[pub])


def run_andor(witness):
    stack = list(witness)  # bottom first, top last
    # a = c:expr_raw_pk_h(H_A): DUP HASH160 <H_A> EQUALVERIFY CHECKSIG
    check_raw_pkh(stack)
    a_result = stack.pop()
    if a_result:
        check_pk(stack, PUB_B)
    else:
        check_pk(stack, PUB_C)
    assert len(stack) == 1
    return stack[0]


valid_witness = [SIG_C, EMPTY, PUB_A]
assert run_andor(valid_witness) is True
print("valid witness with the available key:", [x.hex() if x else "" for x in valid_witness])
print("BUG REPRODUCED: satisfaction is Unavailable although the C path witness is valid")
