`CompressedQueryWeight.lean` is vendored byte-for-byte (unchanged) from
shrincsnet/shrincs.review, path proofs/lean/review/CompressedQueryWeight.lean,
blob 840fcb6ec1daf09aef91a2215261488d5875b260 (last changed in commit
b6b4577842b9e9e8f7ff3039bfb25d6e73378cbd; main head 0128816f212c42ae4a0030a8b67e6260e8790669
when fetched). Original work for TASK-030523, record PRF-000005, MIT license, by its authors.
Only its definitions are used (IsExchange, uAmp, unif, query, nsq, κ, ...); its proofs are not copied.

Toolchain note: the full upstream file targets Lean/Mathlib v4.36.0 and does not check on the
required v4.24.0 (errors at upstream L633 and L636 in `controlled_bound_sharp`, log
`../build_vendor.log`). The vendored copy is therefore the verbatim prefix, lines 1-561 (through
`end Bound`), with no edits: `head -n 561` of the pinned blob. The dropped tail (controlled blocks,
bit characters, axiom prints) is not used here. Lean closes the open namespace and the
`noncomputable section` at end of file.
