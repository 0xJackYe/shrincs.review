# Worked RBF example for FND-046713. Stdlib only; prints the figures used in the finding.
# Two P2MR inputs (one local, one foreign), two P2MR outputs, single-key SHRINCS leaf (0xc2, type 0x01).
base = 4 + 1 + 2 * 41 + 1 + 2 * 43 + 4          # version, counts, 2 inputs, 2 outputs, locktime (bytes)
bw = base * 4 + 2                                # non-witness weight + segwit marker/flag
W0, W1, WSL = 639, 655, 5868                     # input witness weight: counter 0, counter 1, stateless
orig = bw + W0 + W0                              # original: both inputs at counter 0
est = bw + W1 + W0                               # replacement estimate: local at counter 1, foreign keeps old witness
fee_old = 5 * orig / 4                           # original at 5 sat/vB
fee_new = 6 * est / 4                            # bdk-hashcover requires old rate + 1 sat/vB
for name, wf in (("foreign re-signs at counter 1", W1), ("foreign re-signs statelessly", WSL)):
    act = bw + W1 + wf
    print(f"{name}: estimate {est/4} vB, actual {act/4} vB, fee {fee_new} sat, "
          f"actual rate {fee_new/(act/4):.3f} sat/vB (original 5), "
          f"BIP125 rule 4 needs {fee_old + act/4} at 1 sat/vB incremental")
