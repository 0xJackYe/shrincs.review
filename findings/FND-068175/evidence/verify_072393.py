#!/usr/bin/env python3
"""Clean-room stack model for the duplicate-key 0xc4 P2MR leaf analysis (LSE-072393).

Models interpreter.cpp OP_CHECKSIG / OP_CHECKSIGADD with EvalChecksigP2MR's
success = !sig.empty() rule and OP_NUMEQUAL, plus the wallet verify_p2mr_input
per-position empty-element handling. Uses symbolic signature validity; no
contributor code is executed.
"""

K = b"K" * 66  # 66-byte P-521 ECC key (98-byte hybrid keys take the same path)


def checksig_p2mr(sig, pub, stack):
    if pub == b"":
        raise RuntimeError("TAPSCRIPT_EMPTY_PUBKEY")
    if len(pub) not in (66, 98):
        raise RuntimeError("UNKNOWN_PUBKEY_TYPE")
    success = len(sig) > 0 and sig == b"valid-sig"
    return success


def run_multi(k, witness, nkeys=2):
    stack = list(witness)
    trace = [list(stack)]
    # <K> OP_CHECKSIG
    stack.append(K)
    if len(stack) < 2:
        return ("INVALID_STACK_OPERATION", trace)
    pub = stack.pop()
    sig = stack.pop()
    stack.append(checksig_p2mr(sig, pub, stack))
    trace.append(list(stack))
    # (nkeys-1) times: <K> OP_CHECKSIGADD, with num below the sig
    for _ in range(nkeys - 1):
        stack.append(K)
        if len(stack) < 3:
            return ("INVALID_STACK_OPERATION", trace)
        pub = stack.pop()
        num = stack.pop()
        sig = stack.pop()
        stack.append(int(num) + (1 if checksig_p2mr(sig, pub, stack) else 0))
        trace.append(list(stack))
    # <k> OP_NUMEQUAL
    stack.append(k)
    b = stack.pop()
    a = stack.pop()
    stack.append(a == b)
    trace.append(list(stack))
    if len(stack) != 1:
        return ("CLEANSTACK", trace)
    return ("VALID" if stack[0] else "EVAL_FALSE", trace)


for label, k, witness in [
    ("1-of-2 [empty,sig]", 1, [b"", b"valid-sig"]),
    ("1-of-2 [sig,empty]", 1, [b"valid-sig", b""]),
    ("2-of-2 [empty,sig]", 2, [b"", b"valid-sig"]),
    ("1-of-2 [sig] literal one element", 1, [b"valid-sig"]),
]:
    result, trace = run_multi(k, witness)
    print(label, "->", result, "trace=", trace)

# Wallet verify_p2mr_input checks stack.len() == leaf.keys().len() (L729-734),
# then counts non-empty items from the top; empty elements are false (L749-754).
def wallet_verify(witness, nkeys, k):
    if len(witness) != nkeys:
        return "WrongStackSize(expected=%d, found=%d)" % (nkeys, len(witness))
    signed = []
    for i in range(nkeys):
        element = witness[nkeys - 1 - i]
        signed.append(bool(element))
    return "WrongSignatureCount(expected=%d, found=%d)" % (k, sum(signed)) if sum(signed) != k else "OK"

print("wallet 1-of-2 [empty,sig]:", wallet_verify([b"", b"valid-sig"], 2, 1))
print("wallet 1-of-2 [valid-sig] one element:", wallet_verify([b"valid-sig"], 2, 1))
