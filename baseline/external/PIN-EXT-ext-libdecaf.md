---
id: "PIN-EXT-ext-libdecaf"
type: "baseline-pin"
title: "ECC Primitives (Decaf448): otrv4/libgoldilocks (Mike Hamburg libdecaf C + C++ headers)"
summary: "C implementation with inline C++ wrapper headers (goldilocks.h/goldilocks.hxx) derived from Mike Hamburg's canonical libdecaf / Ed448-Goldilocks at d07cb5b42399."
key: "ext-libdecaf"
baseline: "EXT"
role: "Canonical C + inline C++ Decaf448 / Ed448-Goldilocks implementation derived from Mike Hamburg's libdecaf"
lane: "as-deployed"
repo: "otrv4/libgoldilocks"
branch: "master"
commit: "d07cb5b423995bae1155702aa949846c95d855c1"
object_format: "sha1"
paths:
  "LICENSE.txt": "24c6ca2f9cb6efc3fcf02d55f645d4d6bdea08b8"
  "README.md": "86255a89d8d2843f8d4a6e2221f31f3dc38bc028"
  "src/Makefile.am": "922c0fd184a18359992d1af5bd445bf73274780a"
  "src/arch_32/f_impl.c": "73833d72a38c4b275151d0598d3323a44efefaf1"
  "src/arch_32/f_impl.h": "c3687888c02d4e0524255c76f4e3d7839f8b239e"
  "src/arch_arm_32/f_impl.c": "0454bd6f294f54834593720bb0b200fe76be6e46"
  "src/arch_arm_32/f_impl.h": "09d77aafddf129546ba2022b4da2d697263530a4"
  "src/arch_neon/f_impl.c": "5e998f9f371081d8baebb4185d01c1b57a44218c"
  "src/arch_neon/f_impl.h": "ba48d8cee20e6c83c8d91b014df926a679f82ae4"
  "src/arch_ref64/f_impl.c": "526810012ad3bdb57ceb1c20aa49715e883b19e3"
  "src/arch_ref64/f_impl.h": "05206bf988a532bb905d3a12f0639e63168e3488"
  "src/arch_x86_64/.dirstamp": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
  "src/arch_x86_64/f_impl.c": "bf3e38420c208e7f44180f017defda115620b68a"
  "src/arch_x86_64/f_impl.h": "ce56eda9a86fd1f94f24b34a348dc5fbf33e0801"
  "src/eddsa.c": "3eeec59219ee1d2afc578faa4fad85bfdac2b2b7"
  "src/elligator.c": "1feffd7cbd8ad453d5d53830722c34d25391417a"
  "src/f_arithmetic.c": "16a3fe7b63252a6ae8e458ffa795368c05f966ad"
  "src/f_field.h": "a14903d8b913feac6dfd299b741b4ef93d8f9e02"
  "src/f_generic.c": "aba77065460202c56bf80e51923e11596f55aa63"
  "src/goldilocks.c": "0fb8205beadaa5ce65e237f6bc6362c3153a5ab2"
  "src/goldilocks_gen_tables.c": "0b4a9895c3e64ea31108a585d8d4afd60bc568a5"
  "src/include/api.h": "cb6d1c02d2547e6796567a179421f51594a17185"
  "src/include/arch_32/arch_intrinsics.h": "f3908a2589ec31918982e4c1a9da2f9e947a4a9d"
  "src/include/arch_arm_32/arch_intrinsics.h": "f7ab29b000669cab620bcc782760b1d96f546746"
  "src/include/arch_neon/arch_intrinsics.h": "1a1e14b36ce132786703d3b2bc5aeff639caf915"
  "src/include/arch_ref64/arch_intrinsics.h": "4b34ea552057579a40a9aae7f2cc07bf986860ed"
  "src/include/arch_x86_64/arch_intrinsics.h": "b9dcc2f4df3057cf541ddc7a07165981cd0409a5"
  "src/include/constant_time.h": "8905b9f0f8e8260812eeff5ae81b54ef5f5adf34"
  "src/include/field.h": "a503b1a27471cae00510c7918509a41a298431a1"
  "src/include/keccak_internal.h": "d2adbfd597e8cf2f53a286fd5e135f8d7ebd70a3"
  "src/include/portable_endian.h": "5cbfca7aac1b1f1f315ba452476d7e7772ac2bc4"
  "src/include/word.h": "0d4fb4ee1b2e113c270c3507b1884645efadd074"
  "src/public_include/goldilocks.h": "466e62bd6e79340b9734025a4f3270da9dcfcc68"
  "src/public_include/goldilocks.hxx": "b3b2d24665846351d22be58c7079c0d46df5b539"
  "src/public_include/goldilocks/common.h": "308642038e4c916f52d1eb39c3df24e8b3314f8e"
  "src/public_include/goldilocks/crypto.hxx": "a222e4fcfbfcc61e9312537c3028182d9b84a914"
  "src/public_include/goldilocks/ed448.h": "a01b73854b652b22c38f3eeffece029cf92fbaba"
  "src/public_include/goldilocks/ed448.hxx": "41f12e8d13f62a450669a49b5f80ad929b8a114f"
  "src/public_include/goldilocks/eddsa.hxx": "7670d3ffd6df5be93cf3413852df29a426448e91"
  "src/public_include/goldilocks/point_448.h": "7485e6dc3fa659dec2b40f66a275d7647ca729d3"
  "src/public_include/goldilocks/point_448.hxx": "e059e6061f1eeeba7ec42cff83f5146b60d427f0"
  "src/public_include/goldilocks/secure_buffer.hxx": "614137e691b7f24b4081d3aad59623918c36817b"
  "src/public_include/goldilocks/shake.h": "0c2f0fb3c5a6dbf18e23581ec26c6d8cf2ba0936"
  "src/public_include/goldilocks/shake.hxx": "a370b6c0d3097e8cbbbbd8d4a2fa6a095adadc1d"
  "src/public_include/goldilocks/spongerng.h": "a802823ccf2d5c34294bc2127c1918784ebecb31"
  "src/public_include/goldilocks/spongerng.hxx": "2602935d3a60ad3b29b36e0aec8e369b21e3c886"
  "src/scalar.c": "c53f59ec3d9a5a0b9530e897c9c3f5a4cab50ee3"
  "src/shake.c": "8aee362f353de0f366485147886f96b4eddacbf8"
  "src/spongerng.c": "aae1a17a62a829dc90d2b65568b2dedf4869c615"
  "src/utils.c": "8ead1ff56d528e4652c79d7a456650b66280c2ad"
license: "MIT"
family: "-"
tier: "external-campaign"
bip_window: "external-campaign"
constant_time_claim: true
date_pinned: "2026-12-16"
changed_since_previous: "Initial external pin for campaign ecc-primitives (P-521 & Decaf448 cryptographic primitive review lane)."
---

# PIN-EXT-ext-libdecaf: ECC Primitives (Decaf448): otrv4/libgoldilocks (Mike Hamburg libdecaf C + C++ headers)

Mike Hamburg's `libdecaf` / Ed448-Goldilocks C library with inline C++ wrapper headers (`src/public_include/goldilocks.h`, `src/public_include/goldilocks.hxx`, `src/goldilocks.c`, `src/elligator.c`, `src/scalar.c`, `src/eddsa.c`), maintained under MIT license in `otrv4/libgoldilocks`. **Key audit target:** because this codebase predates final RFC 9496 (2023), verifying exact conformance and any encoding/sign-bit/constant drift between `libdecaf` and RFC 9496 (`PIN-EXT-ext-rfc9496-decaf448`) is a primary campaign objective.

**Zero upstream interaction (protocol F4 & F5).** Read-only at commit-pinned blob URLs; zero writes, issues, comments, or pull requests outside `shrincsnet`.

## Pin

- Repository: `otrv4/libgoldilocks` (branch `master`)
- Commit: `d07cb5b423995bae1155702aa949846c95d855c1` (SHA-1)
- Role: Canonical C + inline C++ Decaf448 / Ed448-Goldilocks implementation derived from Mike Hamburg's libdecaf
- Lane: `as-deployed`
- License: `MIT`
- Verified file blobs: 50
- Constant-time claim: yes (timing side-channel claims are in scope where supported by concrete evidence, 01 §3.5)

## Permalinks

- Repository at pinned commit: https://github.com/otrv4/libgoldilocks/tree/d07cb5b423995bae1155702aa949846c95d855c1
- `LICENSE.txt`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/LICENSE.txt
- `README.md`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/README.md
- `src/Makefile.am`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/Makefile.am
- `src/arch_32/f_impl.c`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_32/f_impl.c
- `src/arch_32/f_impl.h`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_32/f_impl.h
- `src/arch_arm_32/f_impl.c`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_arm_32/f_impl.c
- `src/arch_arm_32/f_impl.h`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_arm_32/f_impl.h
- `src/arch_neon/f_impl.c`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_neon/f_impl.c
- `src/arch_neon/f_impl.h`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_neon/f_impl.h
- `src/arch_ref64/f_impl.c`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_ref64/f_impl.c
- `src/arch_ref64/f_impl.h`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_ref64/f_impl.h
- `src/arch_x86_64/.dirstamp`: https://github.com/otrv4/libgoldilocks/blob/d07cb5b423995bae1155702aa949846c95d855c1/src/arch_x86_64/.dirstamp
