# Clean-room check of the witness-v2 Bech32 test string

This note records an independent calculation for FND-041854. It is a text vector check; no contributor code was executed.

## Input

`tb1zd8qd9ha9sult899pgpjqd7lqwfnsjkta98djs533e084rcpuhhpq39w2jj`

## Method (BIP 173 / BIP 350 bech32 polymod)

A self-written Python implementation of the BIP 173/BIP 350 decode:

- split at the last `1`: HRP `tb`, data part `zd8qd9ha9sult899pgpjqd7lqwfnsjkta98djs533e084rcpuhhpq39w2jj`;
- map characters through the Bech32 alphabet and compute the polymod over HRP expansion plus data words;
- accept residue `1` as Bech32 and element `0x2bc830a3` as Bech32m;
- strip the six checksum words, read the witness version from the first word, and convert the remaining 5-bit groups to bytes.

## Result

```
valid=True, hrp='tb', encoding='bech32', version=2, program_len=32,
program_hex=69c0d2dfa5873eb394a1406406fbe0726709597d29db285231cbcf51e03cbdc2,
pad_ok=True
```

The witness version is 2 (not 0), the program is 32 bytes with zero padding, and the checksum residue is 1 (Bech32, not Bech32m). BIP 350 requires Bech32m for witness versions 1 through 16, and the pinned node's `DecodeDestination` (`src/key_io.cpp` L143-151) rejects this case with the version-1-plus-Bech32m rule. The frontend `bech32ToSpk` (at `frontend/src/app/shared/transaction.utils.ts` L2133-2149) checks only HRP and builds `52 20` followed by the program, but at the pinned commit its only call path through `addressToScriptPubKey` is guarded by `!this.isP2mr` in `taproot-address-scripts.component.ts` L120-125.

## Source hashes checked

`git hash-object` on files fetched at the pinned commits:

- shrincsnet/mempool `8423dac7a6d3fa7ab3f7f04fa17844443a944d8e`:
  - `frontend/src/app/shared/address-utils.ts` -> `92ff46aca908e058886f40126482a5e161a53022`
  - `frontend/src/app/shared/transaction.utils.ts` -> `7b862cda603c02f49e705944f7495a1b4d73db18`
  - `frontend/src/app/components/taproot-address-scripts/taproot-address-scripts.component.ts` -> `4abfa5837acb1db736c54f052db1c95b5febe10c`
  - `backend/src/api/bitcoin/electrum-api.ts` -> `bf9a28c5dbf8666748e6df6ee65c185039bbe130`
- shrincsnet/bitcoin-dev `d8b78453361927175ce9c3c4465bd9294659f26a`:
  - `src/key_io.cpp` -> `94964bdd8d5b1cfa55c7e47e555b0ea5d4fc734f`
