#!/usr/bin/env python3
"""Clean-room control-flow model of the pinned finalizer's prevout dependency.

This is not the upstream Rust code and does not execute it. It models only the
ordering of the calls in src/psbt/finalizer.rs at commit 5365f5e14b8cd98ed564e226441faf93ed03565c:

  finalize_input_helper (L528-568):
      build the target witness (modeled as succeeding)
      utxos = prevouts(psbt)                 # L563, all inputs
      interpreter_inp_check(...)             # L565
  prevouts (L147-154) calls get_utxo for every input (L149-151)
  get_utxo (L133-144) returns MissingUtxo when both UTXO fields are absent
  interpreter_inp_check (L440-467) returns at the commitment-only check for
      P2MR and 0xc2 mux spends without reading its `utxos` argument
"""

class Input:
    def __init__(self, name, has_witness_utxo=False, has_non_witness_utxo=False):
        self.name = name
        self.has_witness_utxo = has_witness_utxo
        self.has_non_witness_utxo = has_non_witness_utxo


def get_utxo(inputs, index):
    inp = inputs[index]
    if inp.has_witness_utxo or inp.has_non_witness_utxo:
        return {"spent_script": inp.name}
    return ("MissingUtxo", index)


def prevouts(inputs):
    result = []
    for index in range(len(inputs)):
        utxo = get_utxo(inputs, index)
        if isinstance(utxo, tuple):
            return utxo
        result.append(utxo)
    return result


def interpreter_inp_check(kind):
    if kind == "p2mr":
        return ("Ok", "mr_spend_commitment_check")
    if kind == "mux":
        return ("Ok", "mux_spend_commitment_check")
    return ("Ok", "generic interpreter")


def finalize_input_helper(inputs, index, kind):
    # The target's own witness construction is assumed to succeed.
    all_prevouts = prevouts(inputs)
    if isinstance(all_prevouts, tuple):
        return all_prevouts
    return interpreter_inp_check(kind)


def finalize_inp_mut(inputs, index, kind):
    if index >= len(inputs):
        return ("InputIdxOutofBounds", index)
    return finalize_input_helper(inputs, index, kind)


CASES = [
    (
        "P2MR target, unrelated input has no UTXO",
        [Input("p2mr-target", has_witness_utxo=True), Input("other")],
        0,
        "p2mr",
    ),
    (
        "0xc2 mux target, unrelated input has no UTXO",
        [Input("mux-target", has_witness_utxo=True), Input("other")],
        0,
        "mux",
    ),
    (
        "P2MR target, every input has a UTXO",
        [
            Input("p2mr-target", has_witness_utxo=True),
            Input("other", has_non_witness_utxo=True),
        ],
        0,
        "p2mr",
    ),
]

for title, inputs, index, kind in CASES:
    print(title)
    print("  result:", finalize_inp_mut(inputs, index, kind))
