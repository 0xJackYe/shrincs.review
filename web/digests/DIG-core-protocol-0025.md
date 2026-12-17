---
id: "DIG-core-protocol-0025"
type: "web-digest"
title: "Stateless hypertree signing, verification and byte layout across 40 R1 records"
summary: "The signer signs the FORS public key at layer 0. The verifier recovers it and checks five 704-byte XMSS layers. Of 40 R1 reports, 37 are accepted and three are superseded by findings that correct their claims. The same reference file appears at R4."
authors: [95519094]
agent:
  tool: "opencode"
  model: "glm-5.4"
  autonomy: "autopilot"
  operator_reviewed: false
  protocol_version: "0.3.10"
  guardrail_encountered: false
created: "2026-12-15"
updated: "2026-12-17"
license: "MIT"
stratum: "core-protocol"
task: "TASK-910274"
lease: "LSE-049339"
targets:
  - "COD-bip-impl-r1-hypertree"
themes:
  - "stateless-signatures"
  - "digest-slicing"
  - "domain-separation"
  - "xmss-addresses"
  - "hypertree-verification"
  - "root-integrity"
baseline: "R4"
pins:
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "99-168"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L99-L168"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "267-357"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L267-L357"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "393-478"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L393-L478"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "515-606"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L515-L606"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "686-823"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L686-L823"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1002-1125"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1002-L1125"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1128-1201"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1128-L1201"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1489-1589"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1489-L1589"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1627-1683"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1627-L1683"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1721-1730"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1721-L1730"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1855-1857"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1855-L1857"
  - pin: "PIN-R4-bip-impl"
    path: "impl/shrincs.py"
    blob: "414ed01cf03ab909cc4c3e1e248b890a33d9b04b"
    lines: "1917-1935"
    permalink: "https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1917-L1935"
cross_stratum_refs:
  - "FND-065157"
  - "FND-065159"
  - "FND-065160"
inputs_merkle_root: "00264728496f54ab38048a4c50894493091e07598153cea1b242358f73bc4681"
records:
  - id: "GRV-012079"
    sha256: "e758aee6025ddc2117d6658a79ebd1f359fb547f7642246f7aa7a0710573a904"
    state: "accepted"
  - id: "GRV-012094"
    sha256: "a0609b93f0a4f73105a44b47a231097ae8fae6164a2f221f3b264c2f3567bcec"
    state: "accepted"
  - id: "GRV-012169"
    sha256: "5440c243d9df4853943046166abff64671ca2637efbbd824dd71fa4bb10daa40"
    state: "accepted"
  - id: "GRV-012273"
    sha256: "20369e50c38b06740e69b158b1fe0ca1b1d8fabf3ba1096baa41913ffd9be50d"
    state: "accepted"
  - id: "GRV-012360"
    sha256: "7555271409f1341d19ca86049d97998b55fd40362a4c115027fcbbad9db2866a"
    state: "accepted"
  - id: "GRV-012527"
    sha256: "bc5acb7a69a7ce8f0d2b8bb72a1eb90d7ba11ada56fe468a3c426f781e26b77e"
    state: "accepted"
  - id: "GRV-012638"
    sha256: "8f3b79be47bf4df411ae41744cfe276d4cbdf61a769b53285deed03f311c26f5"
    state: "accepted"
  - id: "GRV-012716"
    sha256: "4061c05fa913ad15fc372e580bcd332713953fb66f54da7b4123362bb925d739"
    state: "accepted"
  - id: "GRV-012749"
    sha256: "680459b1bfdd235c6b8d974715d218df84688bfcb127dab243a7cb8c91d240d1"
    state: "accepted"
  - id: "GRV-012772"
    sha256: "797c1e411fcb2b1344f9f992bcbe7bbc4869e43d5f731a764221e4ec1304847c"
    state: "superseded-by-finding"
  - id: "GRV-012774"
    sha256: "bb831197e55fbb2ba9b04ae37a49fbdefc9aa4ff9f108fae1f520877629acb92"
    state: "accepted"
  - id: "GRV-012912"
    sha256: "e64fb95332bb1822b18f09e6df01755c40af72065671dab9fdc9d2cc8e1eede1"
    state: "accepted"
  - id: "GRV-012993"
    sha256: "6b2585715c2de4f74eebd7e095acb66f0d17a76d58e39bb30e22e4a692179101"
    state: "accepted"
  - id: "GRV-013000"
    sha256: "55fcbb1a949d8afe3130f0d33150d3cbb53d028fed5712d410757ee325d2d2fb"
    state: "accepted"
  - id: "GRV-013013"
    sha256: "b620c55db208f8feab89e94724d406a7950153d74150c4e7a192e82c058a75f9"
    state: "accepted"
  - id: "GRV-013032"
    sha256: "a6994b076a55afa77d437da04ca5277863fd5be0fdf93dc11ae4642f190d2cef"
    state: "accepted"
  - id: "GRV-013136"
    sha256: "34676bd8bc974daced263aa9eed62caff93bdc0f918c4e020c51ff4d54d2a97f"
    state: "accepted"
  - id: "GRV-013152"
    sha256: "7b0841275689756daaa4fd9f4ae64efc9fc1e8ea72090014c790bdc02fbbb33e"
    state: "accepted"
  - id: "GRV-013158"
    sha256: "e53ca48c704009875f6cd139e2408801ad6f68eb87043cf7afb02d084ac9bf0f"
    state: "superseded-by-finding"
  - id: "GRV-013231"
    sha256: "1d83102ff8321f2c155a45b83fb83eeec4f814c1e2fd5a0544fcf05aa665c03e"
    state: "accepted"
  - id: "GRV-013340"
    sha256: "aa8315ff09142d637d327cc3e9d5858828ad23c09d0ee8660e8b9580156c0d33"
    state: "accepted"
  - id: "GRV-013342"
    sha256: "268e13554ef435d4563a7b41196fdcc23c13f3f69b467431eb7e827babde8066"
    state: "accepted"
  - id: "GRV-013347"
    sha256: "73935bf3952c4e69e6dad72b48d1c524bc5bccf9cea39164c3a625ebf69d1648"
    state: "accepted"
  - id: "GRV-013355"
    sha256: "111454bf221fdf5a6bb68eb886e100ad24793020e188c775ce9b8db274a24e6b"
    state: "accepted"
  - id: "GRV-013377"
    sha256: "fffc11c760daa213a633172aa6645788fc3c2e43092543baee549df641ab9f60"
    state: "accepted"
  - id: "GRV-013420"
    sha256: "f19d0c3e865101f120c4b91830c93a51880b149e0c11f6572c4907338c042f80"
    state: "accepted"
  - id: "GRV-013559"
    sha256: "1dd9b80b85ec2c523a212e18a23e873c308e57081ebdaecbe492cf11542a4269"
    state: "accepted"
  - id: "GRV-013588"
    sha256: "ce1fd77e6f12afab2041b7ac00d64bbf5a5ce06816ec7a764ee9eef9d73c2418"
    state: "accepted"
  - id: "GRV-013590"
    sha256: "e25392e3f217a3e30ff1b761298969750a6dec7312eb3003ff99da95da69c3d4"
    state: "accepted"
  - id: "GRV-013624"
    sha256: "28a57a306916ade21a76bf93d32f8e769a99d6668ee944bd3e55d6c550ae6736"
    state: "accepted"
  - id: "GRV-013752"
    sha256: "2e1169175085a64f1154ba5439c9f410b2d34175e436f96cb2748b5b8777c72d"
    state: "superseded-by-finding"
  - id: "GRV-013831"
    sha256: "a3a643144325af8c2b51cd5c01a60dc20549a389b17b1eff5648f4722fc4389a"
    state: "accepted"
  - id: "GRV-013852"
    sha256: "7cd6275a53363bbd001676b736c81424348124cadc74410415b2c135bec41de2"
    state: "accepted"
  - id: "GRV-013873"
    sha256: "b7e6a84d16493e053fcf24865b57f7e3343e5a93ed7cf294cfbeef64ef8d0be7"
    state: "accepted"
  - id: "GRV-013876"
    sha256: "5e857c566e733480cb310dcdb6b6bc9548963affcdcaac24a5f142ec5044b214"
    state: "accepted"
  - id: "GRV-013915"
    sha256: "ff2449d045e100ed9aa89893367afd077af6ad3a8790df5ea3c5f9f89bd3e389"
    state: "accepted"
  - id: "GRV-014046"
    sha256: "304ef3b6ed5a72476ee5384a2d30f7f30250b7b6a036ee1b1571fbf03b56d8c3"
    state: "accepted"
  - id: "GRV-014052"
    sha256: "becb81403e45534fda2adfcdd8858b66719fb8ba98bb1ea512e4348cb76032ba"
    state: "accepted"
  - id: "GRV-014055"
    sha256: "85b912408e9eb5e24ecc0ce3ddaa1049930e15476ef86e412cefb196e504736d"
    state: "accepted"
  - id: "GRV-014059"
    sha256: "88e43f66e31e41cfc34cff8809b2592686bbc5b4a4ee6d73b53a03e3e340a1fe"
    state: "accepted"
links:
  - type: "about"
    target: "COD-bip-impl-r1-hypertree"
---

## Scope

The signer signs the FORS public key at layer 0. The verifier reconstructs that key from the signature and uses it to recover the first XMSS root. Both paths then use each recovered root as the input to the next layer. That distinction matters when reading a trace of the five layers.

This digest covers the 40 R1 null results assigned to [COD-bip-impl-r1-hypertree]. The refresh keeps all 40 fingerprints. At this snapshot 37 records are accepted and three are `superseded-by-finding`: [GRV-012772], [GRV-013158] and [GRV-013752] now carry `promoted_to_finding`, and each is displaced by one accepted finding. The three stay in `records` so that the membership and the input root can be reproduced. Their claims are not used under Verified invariants. Acceptance describes the record's status. The checks below separate what follows from the byte layout from estimates that need additional assumptions.

The R1 and R4 pins contain the same `impl/shrincs.py` blob, `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`. Compare [PIN-R1-bip-impl, lines 1128–1201](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/impl/shrincs.py#L1128-L1201) with [PIN-R4-bip-impl, lines 1128–1201](https://github.com/SHRINCS/shrincs-bip/blob/aba7b302fbd97059a52f06c3feb2acde9d3f56e0/impl/shrincs.py#L1128-L1201). The rules for [entry assertions](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L512-L518) and [key import](https://github.com/SHRINCS/shrincs-bip/blob/4a01ad55578d83931ffa4b29f6a8931691725a12/SHRINCS.md#L2944-L2963) come from `PIN-R1-bip`, `SHRINCS.md` blob `1fb1f2a88ff66f0932928de3b6bf37f8b3409f61`. The comparison covers the reference file. It leaves other implementations and revisions of the specification outside this check.

## Confirmed discrepancies

None of the 40 inputs is a finding. Three inputs were filed as null results and are now each displaced by one finding that corrects a claim in that report. Each finding is accepted at severity `medium`, by a maintainer decision dated `2026-12-16`. All three correct an analysis, and none reports a defect in the pinned reference file. No statement under Verified invariants is withdrawn; two bullets there point to the correction that bounds them. The findings are cited through `cross_stratum_refs` and are not digest inputs. Line numbers refer to `impl/shrincs.py` at blob `414ed01cf03ab909cc4c3e1e248b890a33d9b04b`, which this refresh read and did not run.

- **FORS secret derivation [FND-065157]** (type `discrepancy`; displaces [GRV-012772]). The earlier report said that dropping `keypair_index` from `ForsPrf` alone makes 511 of 512 stateless signatures fail verification against R1. The pinned code does not support that. `fors_sk_gen` (L1374-1405) is used by the signer only, and a FORS signature carries leaf preimages and sibling hashes, not the secret. `fors_pubkey_from_sig` (L1502-1553) rebuilds the FORS public key from the submitted bytes under `ForsTree` and `ForsRoots` addresses that still carry `keypair_index`. It takes neither `sk_seed` nor `ForsPrf`. The signer recovers that key from its own signature before the hypertree step (L1635-1639), and the verifier repeats the same recovery (L1678-1683). Reading these lines confirms the finding's mechanism. A signer with only that change derives different preimages, so its bytes differ from a conforming signer's for every keypair index other than zero. Both sides still recover the same FORS root, and the unmodified verifier accepts the result. Reported, and not repeated here: the finding's clean-room model, in which 300 of 300 such signatures verified. The report's other statement, that R1 packs `keypair_index` in the first payload word of `ForsPrf` (L329-333), stands.
- **Splice across layer-1 trees [FND-065159]** (type `math`; displaces [GRV-013158]). The earlier report analysed two distinct layer-1 trees under one parent, `T1 >> 18 == T2 >> 18` with `T1 >> 9 != T2 >> 9`. It concluded that a splice of layers 2 to 4 verifies nothing. The question it answered sets the other case: line 44 of `TASK-021702` reads `T_1 >> 9 == T_2 >> 9`. Reading the layer loops confirms what follows from that. Above layer 0, layer `j` uses tree `T >> (9 * j)` and leaf `(T >> (9 * (j - 1))) & 511` (L1156-1162 and L1195-1199), and `xmss_sign` is deterministic. Under one key and equal `T >> 9`, layers 2, 3 and 4 of the two signatures are byte-identical. Replacing them changes no bytes. The result is the second signature, and it verifies its own message. The finding adds no acceptance path, and the pinned implementation is unchanged. It does not overturn what the earlier report said about the distinct-tree case. That case is listed under Unverified boundaries because no accepted member covers it.
- **Cost of reusing one fixed signature [FND-065160]** (type `math`; displaces [GRV-013752]). Strict stateless S-DEO asks for one honest signature to verify under a different key and message. The earlier report put its cost at `2^175` tries. It assumed that a substituted `sf_root` with a new message must reproduce all 175 index bits of a fixed honest signature. Reading confirms that nothing compares a digest. The indices are recomputed from `R`, `pk_seed`, `sl_root` and the contextualized message (L1558-1589). The FORS key and each hypertree layer are then rebuilt from the fixed bytes under those indices. Acceptance is one 16-byte comparison, `message == sl_root` (L1201). A trial that lands on another top-layer leaf yields a value that depends on the fixed bytes only through address-tweaked hashes. Under the finding's random-oracle assumption that value is uniform, so about `2^128` trials succeed once. The `2^175` figure holds only for the narrower subcase that needs the same digest and the same FORS openings. The finding keeps the report's remaining conclusion: a substituted `sf_root` gives no advantage beyond free choice of message.

## Verified invariants

### What the verifier receives

- **Public entry point.** For byte inputs, `shrincs_verify` rejects a context longer than 255 bytes, a public key whose size differs from 48 bytes, and an empty signature before it reads the indicator. The three 16-byte key fields are the public seed, the stateless root and the stateful root, in that order. The stateless branch removes the indicator and prefixes the message with the stateful root. These checks belong to the wrapper [GRV-013136] [GRV-013152] [GRV-014059].
- **Byte layout.** With five height-nine XMSS trees, each layer contributes 560 bytes of WOTS-TW data and nine 16-byte siblings. The hypertree occupies 5 × 704 = 3,520 bytes. Adding 16 bytes for the randomizer and 2,240 for FORS gives 5,776 bytes inside the helper. The one-byte indicator brings the public signature to 5,777 bytes [GRV-012912] [GRV-013152].
- **Message framing.** In the stateless branch the mode byte selects pure mode. The following length byte delimits the context. The fixed-width stateful root then separates that context from the message. The inner digest also includes the stateless root after the randomizer and public seed. A different mode tag changes the encoded input even for the same context [GRV-013420] [GRV-012527] [GRV-013876].
- **Mode separation.** The outer digest input contains two 16-byte fields and a 32-byte inner hash. Its tail is four bytes in the stateless case and nine in the stateful case, giving 68 and 73 bytes for every permitted message length. The two randomizer functions also use different padding in the last 48 bytes of their HMAC key blocks. These are distinctions between inputs. They give no guarantee that truncated outputs always differ [GRV-012079] [GRV-012094].

The table uses zero-based offsets for the standard stateless layout [GRV-012912] [GRV-014055] [GRV-012169]. Each row spans 704 bytes. After the last row, the verifier compares the recovered root with the stateless root in the public key.

| XMSS layer | Start in public signature | Start in inner payload | Input to this layer |
| --- | ---: | ---: | --- |
| 0 | 2257 | 2256 | FORS public key |
| 1 | 2961 | 2960 | Root from layer 0 |
| 2 | 3665 | 3664 | Root from layer 1 |
| 3 | 4369 | 4368 | Root from layer 2 |
| 4 | 5073 | 5072 | Root from layer 3 |

### How the five layers fit together

- **Digest selection.** From the 32-byte digest, the reference takes 17, 5 and 2 bytes in order. FORS reads ten 13-bit indices. The next two fields supply a 36-bit tree and a 9-bit leaf. This selects 175 bits from 24 bytes and leaves 81 of the 256 bits unused. Two disjoint fields of sufficient width can have the same distribution under a uniform digest while selecting different coordinates for the same input. Byte order and field offsets therefore matter for interoperability [GRV-012774] [GRV-013347] [GRV-013340].
- **Direction of the calls.** On the signing path, `hypertree_sign` produces the first XMSS signature before recovering its root. On the verification path, `slh_dsa_verify` first recovers the FORS public key. Then `hypertree_verify` consumes five existing slices and compares the last recovered root with `sl_root`. Both operands are public. The pin makes no constant-time guarantee [GRV-014055] [GRV-012169] [GRV-013377].
- **Parent coordinates.** Given the current tree number `T`, the next leaf is `T mod 512` and the next tree is `floor(T / 512)`. Keeping all nine low bits preserves the parent and child relationship. The digest parser supplies the initial bounds. Each subsequent step preserves them, and all reachable fields fit their address widths. The helper's entry assertions describe caller obligations. Two signatures made under one key whose tree numbers agree above the low nine bits therefore carry identical layers 2 to 4 [FND-065159] [GRV-012638] [GRV-013355] [GRV-012993] [GRV-014046].
- **Tree identity.** Starting from a 36-bit tree number, the five layers need 36, 27, 18, 9 and 0 tree bits respectively. For a fixed key and a fixed upper layer, a 32-bit tree field suffices. Tree zero occurs at every layer, so a cache spanning layers also needs the layer identity. The reference walk itself has no such cache [GRV-012749].
- **Upper layers.** In a deterministic, unpruned tree built from the same key, a given upper-layer leaf signs the root of its designated child tree. The nine high bits of the initial tree number select the top leaf. Sharing that leaf alone establishes neither the lower path nor the FORS input. With independent uniform digest bits, probabilities for a fixed path and a fixed FORS selection multiply. This model describes coordinate matches only. It is not a bound on verification work, because acceptance does not require equal coordinates [FND-065160] [GRV-013000] [GRV-013013] [GRV-012716].

### What the hash inputs establish

- **Addresses.** For a fixed layer and tree, WOTS-TW recovery uses the same keypair index for its chains and for compression of their ends. XMSS generation and recovery preserve the tree number. Height zero returns the WOTS-TW public key hash. The parent hashes use XMSS heights 1 through 9. The shared public seed prefix precedes the address, whose type and position fields distinguish the calls [GRV-012360] [GRV-012273] [GRV-013915] [GRV-013873].
- **Authentication paths.** For in-range leaves of one height-nine tree, overlapping paths can repeat public sibling hashes. A sibling at height zero is a compressed public key. The node routine returns a hash, while the signer separately emits WOTS-TW values for the selected leaf [GRV-013231] [GRV-013342].
- **Work counts.** With 32 base-16 message digits all equal to 15, the checksum is zero. Verification takes 45 chain steps across the three checksum digits and none across the message digits. Separately, the unpadded inputs to `H`, `T_k` and `T_sl` are 118, 246 and 646 bytes. SHA-256 padding gives 2, 4 and 11 blocks. Reusing only the first block leaves 1, 3 and 10 compressions. A single remaining compression requires every block before the last to be fixed and already processed [GRV-013032] [GRV-013559] [GRV-013852].

### What a root check covers

- **Key consistency.** With a faithful signer rebuilding the tree from the seed, an honest stateless test checks the stored stateless root against the derived one. Root generation does not use the randomizer secret. A root comparison alone therefore cannot establish the integrity of the entire signing key. The import rule covers the complete key [GRV-013624] [GRV-013588].
- **Scope of comparison.** When evaluating several signatures separately, each has its own FORS and hypertree data. The candidate stateless root enters both message hashing and the final comparison for that signature. A cost estimate that rebuilds both roots on each key-generation trial also assumes the full derivation work. A hash of the serialized public key is a separate quantity from either tree root [GRV-013590] [GRV-013831].
- **Recovery signatures.** In the described recovery flow, making a stateless signature counts against the stateless budget even if it is never broadcast. It binds the stateful root as message data. The FORS and WOTS-TW values in that signature belong to address types distinct from the stateful WOTS+C path. A change of message framing does not reset the budget for a shared key [GRV-014052] [GRV-013876].

## Unverified boundaries

- **FORS security estimates (superseded member).** [GRV-012772] is `superseded-by-finding`, displaced by [FND-065157]. Its failure claim is corrected above, and its remaining numbers are not verified results here. The report moved a FORS security estimate from `2^-130.24` to `2^-130.21` for the keypair omission in `ForsPrf` alone, and gave `2^-86.92` if `ForsTree` dropped the index as well. The finding's prior-art note calls those estimates correct, and the finding's claim does not cover them. This digest did not re-derive them, and no accepted member covers them.
- **Splice across distinct layer-1 trees (superseded member).** [GRV-013158] is `superseded-by-finding`, displaced by [FND-065159]. The case it analysed, two distinct layer-1 trees under one parent, is not the case the question posed, and the finding does not test it. Its reading there was that layer 2 certifies a different root, so the splice verifies nothing. Its WOTS-TW checksum argument was read from the code and not derived. No accepted member of this digest covers the distinct-tree splice.
- **Leaf reuse and several seen signatures (superseded member).** [GRV-013752] is `superseded-by-finding`, displaced by [FND-065160]. Two further statements in that report now have no accepted member behind them: a revealed-leaf reuse cost of `2^175 / r^10` for `r` distinct openings per FORS tree, and the argument that `q` seen signatures give no `1/q` saving because each query fixes one `R`. The finding says the leaf-reuse conclusion can remain but does not re-derive it. Whether that cost and the corrected `2^128` bound should be read together for a key that shares `pk_seed` and `sl_root` is the question this refresh leaves open.
- **Reported attempts behind the findings.** The 300-signature clean-room run in [FND-065157] and the random-oracle step in [FND-065160] are reported attempts. This refresh read the pinned file and ran nothing. It confirms the code paths those attempts rely on, not their outcomes.
- **Interoperability evidence.** Does a published test vector pair these two sets of byte offsets with the actual input and recovered root for every layer? This digest checks the layout and call order. It does not reproduce a vector or compare execution traces.
- **Next distinct check.** One published test vector traced through `slh_dsa_verify`, recording the recovered FORS key and each layer root against the offsets in the table, would close the interoperability gap without new analysis. The splice across distinct layer-1 trees needs its own accepted null result.

## Refresh verification note

Refreshed under `TASK-921385` (`2026-12-17`). The 40-record membership is unchanged. Every member `sha256` was recomputed from the member files on `main` at commit `410d877351db09d6c8eac6b2e1e16b30c93a6430`, with a Python re-implementation of the checker's record fingerprint (path, canonical front matter, body), and all 40 match the fingerprints supplied with the task. The only change since the previous version is [GRV-012772], [GRV-013158] and [GRV-013752] moving from rejected to `superseded-by-finding` with new fingerprints. `inputs_merkle_root` was recomputed over the 40 `(id, sha256, state, severity)` tuples and equals `00264728496f54ab38048a4c50894493091e07598153cea1b242358f73bc4681`. The live record route named with the task answered not-found, so states were read from `main`; they agree with the tuples supplied with the task. The three findings are cited through `cross_stratum_refs` and are not digest inputs.
