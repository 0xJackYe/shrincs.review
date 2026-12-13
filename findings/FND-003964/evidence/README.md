# A 17-byte streaming reader for SHRINCS draft 0.2.0

**17 bytes of retained state are sufficient and necessary** for the field reader defined below. A device can stop anywhere in a 5,777-byte signature and resume at the next byte without retaining the entire signature. The bound concerns framing only. Hashing, proof computation, input, the completed field, transient variables and the caller's stack are separate costs.

This is an offline research prototype. It does not verify signatures, create signatures, handle wallet state or change consensus. The examples use synthetic bytes. No key or Bitcoin connection is needed. The formal proofs concern the mathematical model. The C program has independent tests and has no machine-checked refinement proof.

## Contract

A record has an authentic boundary supplied by its enclosing format. Input arrives in order, possibly one byte at a time. A call may be the last call before an interruption. The reader can retain its own bytes only. It gets no external offset, length, previous output, rereadable input or shared storage. It must hand off each complete field, unchanged, at the instant the last byte arrives. It cannot hand off a partial field. A consumer cannot be used to store framing information and feed it back.

The reader checks the indicator, exact length and range of the encoded stateful index. All values of each 16-byte field are possible at this layer. A structurally complete record can still fail cryptographic verification. In particular the two-byte WOTS+C counter contributes to a separate, message-dependent check. A positive framing result by itself grants no authority.

### Field order

The first byte selects the branch. The output field number excludes that indicator. Each completed field is returned with its indicator, number and width. These three values are its label. The boundary is a separate call after all the bytes, never an input to the byte step. The fields below are in wire order.

| Branch | Field numbers | Contents | Bytes each |
|---|---|---|---:|
| Both | 0 | Randomizer | 16 |
| Stateful | 1 | Big-endian leaf index | 1 to 8 |
| Stateful | 2 | WOTS+C counter | 2 |
| Stateful | 3 through 34 | Chain values | 16 |
| Stateful | 35 through 34 + depth | Authentication path | 16 |
| Stateless | 1 through 140 | Ten FORS groups of one preimage and thirteen siblings | 16 |
| Stateless | 141 through 360 | Five XMSS groups of 35 chain values and nine siblings | 16 |

Indicator 255 is stateless. Its 361 fields account for 5,776 more bytes. For any other indicator let `d = 255 - indicator`. The index width is `ceil(min(d,64)/8)`. The entire length is `531 + index_width + 16*d`. If the leading byte has unused high bits they must be zero. This is checked without ever shifting a machine integer by 64. Every encoded index fits at depths of at least 64.

## Why the labelled reader needs 136 fixed bits

Take any field that is 16 bytes wide. There are 361 in the stateless layout and 33 + d at each positive depth, a total of 41,416. Fix every earlier field to zero. An earlier index of zero always fits. Pause after any 15 bytes of the chosen field. Appending one zero forces the reader to emit both the label of the chosen field and the entire 15-byte prefix followed by zero. A collision between two such saved states would require two different outputs on exactly the same call.

There must therefore be at least `41416 * 256^15` distinguishable states. Since 41,416 exceeds 32,768, 135 fixed bits are too few. The 17-byte construction attains 136 bits. This argument counts all state available on resumption, even a flag retained outside the byte buffer. It makes no claim of a 136-bit minimum for arbitrary variable-length bit strings with a separately supplied length.

## Why sixteen bytes cannot suffice even without the labels

Consider only the stateless branch. Pause after 15 bytes of any one field. Earlier fields can be fixed to zeros. There are 361 possible positions and each admits every 15-byte prefix. Feed one more zero byte.

1. Different prefixes must produce different completed fields. This holds even if they started with leading zeros.
2. The position also matters. At zero-based field j the reader needs exactly `1 + 16*(360-j)` more bytes to end at the correct length. Two positions with identical saved state would have identical responses to all continuations. Their required continuation lengths differ.

These distinguish `361 * 256^15` states. Even a variable-length representation of zero through sixteen bytes offers only `(256^17 - 1)/255` possibilities, which is smaller. The proof still works for a reader that omits field numbers. It does assume a deterministic reader and the full-field handoff contract. An individual consumer that processes fragments immediately, or a protocol that supplies the offset again, has different requirements.

## How seventeen bytes suffice

Reserve the first fourteen bytes for pending data. Byte 14 can hold either data or position information. Bytes 15 and 16 contain a big-endian control value. Values 0, 1 and 2 denote initial, exactly full and rejected. Number each remaining field position from a depth-specific base, adding the field number.

| Depth | Base | Reserved slots per depth |
|---|---|---:|
| Stateless | 3 | 361 |
| 1 to 128 | `364 + (d-1)*163` | 163 |
| 129 to 255 | `21228 + (d-129)*290` | 290 |

At most 35 + d fields are needed for each stateful depth. The largest position is 58,057, strictly below 61,440.

- With 15 pending bytes the control is the position. All of bytes 0 through 14 hold data.
- With 0 to 14 pending bytes, byte 14 holds the low position byte. The control is `61440 + 16*floor(position/256) + pending_count`.
- Completing a field writes the buffered data and the arriving byte to the caller's output and advances the position. Reaching the exact length leaves a pending success until the real end of the record. An extra byte poisons that state.

Only the reader state may be carried between reads. Output storage is caller-owned. Copying an unauthenticated packet from outside the process into this state is outside the interface.

## Running the small checks

Use Linux with Python 3.10 or later, an existing Clang supporting C99 and the undefined-behavior trap flags, and Lean 4.33.1 for the proofs. No package installation, third-party library, external source tree or service is used.

```sh
CC=clang python3 -I -B check.py
python3 -I -B proofs.py
```

`CC` may be an absolute compiler path. `CFLAGS` supplies optional toolchain settings. `LEAN` may point to the Lean executable. The test runner compiles only the included C sources. The proof runner writes its module files in a temporary directory.

- `frame.c` is the reader. Create a fresh zero-initialized `frame` for each record. Feed every byte to `take_byte` and read exactly `width` bytes of `data` only on `FIELD`. Keep the state and output disjoint. Discard the whole pending result on `INVALID`. At the enclosing boundary require `framing_complete` and all independent verifier checks. This model uses no persistent checkpoints or caller-controlled internal state.
- `probe.c` and `check.py` compare emitted fields, offsets and bytes with separate Python slices. Two synthetic records per indicator cover the endpoint indices and distinct payloads. The harness checks every earlier boundary, resumption from a by-value copy, every one-byte extension and every leading index byte. It also checks every field position paired with pending counts zero through fifteen, including pairs a shorter field cannot reach. A separate loop reaches every full-width position with earlier fields zero. It copies the state after 15 bytes and tries every last byte with three prefixes, all zero, all 255 and a varying pattern. It compares the entire labelled result. The all-zero case also checks that the two-byte control values at these pauses are distinct.
- `Position.lean` proves the position, packing, index and size arithmetic. `Stream.lean` proves the general arbitrary-chunking and length results. Its reversed log merely observes the sequence of emissions. `Layout.lean` connects both schedules to the model. `Necessity.lean` proves the state-count argument, including the case without field numbers, from the stated response properties.
- `Labelled.lean` counts the full-width positions and shows that each can be reached in the schedule. It then proves the 136-bit lower bound for any deterministic response that emits the specified label and bytes on these inputs. The abstract input schedule begins after the indicator. Earlier zero index bytes satisfy the separate range rule.

### Recorded results

On Linux with Clang 22.1.4, both the optimized and undefined-behavior-trapping builds returned the following counts per run.

| Quantity | Count |
|---|---:|
| Synthetic records | 512 |
| Complete fields checked | 83,852 |
| Proper prefixes checked | 1,330,476 |
| One-byte extensions | 131,072 |
| First index byte cases | 65,280 |
| Position and count pairs | 670,816 |
| Full-width positions | 41,416 |
| Labelled continuations | 31,807,488 |

The last count is 41,416 positions times three prefixes times 256 final bytes. Only the mathematical argument ranges over all possible prefixes.

## Source map

The [R1 draft](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L3244-L3340) suggests streaming verification at lines 3257 to 3259. I used the source at commit `4a01ad55578d83931ffa4b29f6a8931691725a12`, Git blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`.

- [Constants and lengths](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L404-L455)
- [WOTS+C order](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L1802-L1844) and [FXMSS path](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2453-L2510)
- [Stateless order](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2879-L2924), [FORS groups](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2699-L2756), [hypertree layers](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2127-L2168) and [XMSS fields](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2017-L2063)
