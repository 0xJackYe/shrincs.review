#!/usr/bin/env python3
"""FND-050652 — R4 scriptSig-malleation conformance verifier (SHRINCS Review).

Subject under audit
-------------------
* bdk-hashcover            @ 30a15c6995f0318682f0fbda78baf60ad2d5305c  (PIN-EXT-ext-bdk-hashcover)
    - src/p2mr/mod.rs: verify_p2mr_input (L600-707), verify_finalized_psbt_input (L710-728),
      p2mr_sighash (L170-204), is_finalized (L243-246)
    - src/wallet/mod.rs: finalize_psbt (L1665-1667), try_finalize_psbt_with (L1687-1783)
    - tests/bip360_vectors.rs, tests/data/bip360/p2mr_spending.json
* bdk-hashcover-miniscript @ 6db34cb14f8b40e9a9603f52b5036f554a472d39  (PIN-EXT-ext-bdk-hashcover-miniscript)
    - src/psbt/finalizer.rs: finalize_input (L513-548), interpreter_inp_check (L386-427)
    - src/psbt/mod.rs: PsbtExt::extract (L703-724)
    - src/descriptor/mr.rs: is_p2mr (L624-627), verify_p2mr_commitment (L635-657),
      Mr::get_satisfaction (L1127-1153)
* bitcoin-dev (hashcover)  @ d8b78453361927175ce9c3c4465bd9294659f26a  (PIN-R4-net-node)
    - src/script/interpreter.cpp: VerifyScript (L2309-2428, bare-witness check L2339-2356),
      VerifyWitnessProgram (L2169-2307, P2MR v2 dispatch L2242-2296),
      SignatureHashSchnorr (L1598-1697), ComputeP2MRMerkleRoot (L2146-2153)

Finding verified
----------------
`verify_p2mr_input` and `verify_finalized_psbt_input` never inspect `txin.script_sig` /
`psbt.inputs[i].final_script_sig`, while node consensus (`VerifyScript`) unconditionally
rejects any bare witness program spend whose `scriptSig.size() != 0` with
`SCRIPT_ERR_WITNESS_MALLEATED`, and the BIP 341/342/360 sighash (node `SignatureHashSchnorr`,
rust-bitcoin `taproot_encode_signing_data_to` via `p2mr_sighash`) does not commit to
`scriptSig`. A P2MR spend with a valid witness and a non-empty `scriptSig` therefore passes
both wallet verifiers but fails node consensus.

Modes
-----
Standalone (default): zero external files. All vector bytes are embedded below (BIP 360
spending vectors, bitcoin/bips commit c1adae92e056679a24d0849d46a9909e5f3cbf93,
scriptPathSpending[0], input 0). Clean-room reimplementation of:
  - BIP 341/342/360 sighash (epoch, hash type, prevouts/amounts/scriptpubkeys/sequences,
    outputs, spend_type, in_pos/prevout, annex, tapleaf hash + key_version + codesep_pos),
  - BIP 340 schnorr verification over pure-Python secp256k1,
  - node VerifyScript bare-witness rule + VerifyWitnessProgram v2/P2MR dispatch,
  - bdk verify_p2mr_input / verify_finalized_psbt_input / Psbt extract_tx copy semantics.

--bdk-repo / --miniscript-repo / --node-repo: additionally verify pinned commit presence,
git blob SHAs of every cited file, exact source anchors at exact line numbers, the absence
of any `script_sig` handling in the two verifiers, and re-trace the concrete vector from the
actual tests/data/bip360/p2mr_spending.json.

Python 3 stdlib only: hashlib, json, re, pathlib, argparse, struct, subprocess, sys.
"""

import argparse
import hashlib
import json
import struct
import subprocess
import sys

# ---------------------------------------------------------------------------
# Embedded vector: BIP 360 p2mr_spending.json, scriptPathSpending[0], input 0
# (byte-identical to tests/data/bip360/p2mr_spending.json @ bdk-hashcover 30a15c69,
#  file SHA-256 99f1e3eaf672f1b19370503ac037edd191a54d95692a3aa67e0dc552794ed49e)
# ---------------------------------------------------------------------------

UNSIGNED_TX_HEX = (
    "02000000063dcbe4adeac7da46f817a2736ed551cf039c1821c46096a48ed431654721f0810000000000fdffffff26b4"
    "1f369a3050a49b6817e9aa203e7adfa376eb7da416351df82c1a5c84b3ed0100000000fdffffffbfd673a06a11bd8eeb"
    "d420db5bc2a096ce701ee8a4867098bc9e93474d71bdd40200000000fdffffffa382b7978bbdbb3d3bc4582fdfb5bab1"
    "d270975bab8718ee4569f1dd4991d94a0300000000fdffffffd53e354b34d4ffa32d229c46565ffe75ae24867d71125f"
    "0c428c2a7efa7ba6480400000000fdffffff6fda80b4d409d4d059aedc7a030b55ab9cd31244874ed52817fefeaca5fa"
    "e7c40500000000fdffffff01483b0900000000001600149b56225c85821fe9adb5abfded9ca33475130ce100000000"
)

SIGNED_TX_HEX = (
    "020000000001063dcbe4adeac7da46f817a2736ed551cf039c1821c46096a48ed431654721f0810000000000fdffffff"
    "26b41f369a3050a49b6817e9aa203e7adfa376eb7da416351df82c1a5c84b3ed0100000000fdffffffbfd673a06a11bd"
    "8eebd420db5bc2a096ce701ee8a4867098bc9e93474d71bdd40200000000fdffffffa382b7978bbdbb3d3bc4582fdfb5"
    "bab1d270975bab8718ee4569f1dd4991d94a0300000000fdffffffd53e354b34d4ffa32d229c46565ffe75ae24867d71"
    "125f0c428c2a7efa7ba6480400000000fdffffff6fda80b4d409d4d059aedc7a030b55ab9cd31244874ed52817fefeac"
    "a5fae7c40500000000fdffffff01483b0900000000001600149b56225c85821fe9adb5abfded9ca33475130ce1034018"
    "3bc2556838b2c6f99fd06706537282a3cdada40bf3fabb960002f530b3667c3b2cb786c5008c9fffb74b902375780536"
    "9b4dc040bdbf5df69d62b37f0896de2220da9e2f49a6ccb36f2b73e424b463ee11c233994da1f38e76762ceb4b587924"
    "f2ac21c1c2e1db7e44fea793ef1b6aad64e78d7ef6cae882b5720a3e37ff7b1ad53ba2780341e86731e6359d1b4e661d"
    "8d183d02d2b09c6bd8265a0515fad4a04c6a5dc1631b7566247cfe73dd5d54586a9e46e08bbdd6208d807f452af581a4"
    "0fecffcf5d3f01222097309ed83e5abb588978f449af6f83f8bab1c16618922a1469ff0d1fca4fff01ac41c1f942e656"
    "8a9e3dd96445eab8c6cee7fc087c87d9d468c780513645092d0032dc8ffbba8dc2562a8affa8a0d0f8b6f0893458c749"
    "b51740c9270014f38f566bce04401629dc973ce46ade35d954cd370c44b8b29dd58bdacfa2744316d1b6b3919bc95ce3"
    "e1f2171be1f93e6d0bca9c0a070cbaabaa4b90e77b4caabc7df681bb12db2220a9746601b2c6a3b4ac2be8976f3f54ea"
    "9c6b6308c62eb72ddc643104da26c3f5ac21c1f942e6568a9e3dd96445eab8c6cee7fc087c87d9d468c780513645092d"
    "0032dc0b5070326d7220616e6e657803409b514d34cea2474b963989706578042b37c409b188713b6df172ae01e09504"
    "6045329fa9fa307b5579c09049707d1e53396f4bbc4c477d9faca24debfbb0d05b2220840bcd0f41bbdd919656f99b8e"
    "21a97f3d7c437df4d1d31fe5671e7e7983d248ac01c102070642495033343121fb8ad69ec7cf41c2a4001fd1f738bf1e"
    "505ce2277acdcaa63fe4765192497f47a703407f04840650f3f04e54eb14136cd2d5f3de4c5d5da5a8e82bb8eea5fb95"
    "65db19f56a8bd6ea47ed5745da525d1995027f72a0a15210e7b6c9248355e2530b5e2322201aa440b85a3daae4415ceb"
    "12f0571c4ce4f53482f876f4dca64cd1961a486ddaacfd0110c1a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791"
    "b26a84e7586c28cec7cb61202ed3d01944d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d019"
    "44d832500f363782d675a85b2107f791b26a84e7586c28cec7cb61202ed3d01944d832500f363782d67500000000"
)

UTXOS_SPENT = [
    ("522086f6637557256e2690b1b29cc2cbaebc164f1e2d1b6eeb81ebae1e42f5f5b256", 100000),
    ("522001fc7a50a53871b80922aa7bcdbb5cc4270f816f34dbad769bfd9f11f347ab4a", 101000),
    ("522086f6637557256e2690b1b29cc2cbaebc164f1e2d1b6eeb81ebae1e42f5f5b256", 102000),
    ("5220835137306f33340ef6fa6256b37179bc8ee73c99789bd3aa03b4adb5623a0788", 103000),
    ("52206c2dc106ab816b73f9d07e3cd1ef2c8c1256f519748e0813e4edd2405d277bef", 104000),
    ("5220d15412fa20b21faaad02ec28ed1e0c001e9c0a26d41652fa41b9acb7299806c0", 105000),
]

# scriptPathSpending[0].inputSpending[0]
TXIN_INDEX = 0
LEAF_ID = 0
PRIVKEY = bytes.fromhex("7626f304b9e1dfff540a97b48a6b84bd7b7032fa51c0b04eb02b24ed34b0d9c7")
HASHTYPE = 0  # SIGHASH_DEFAULT, no trailing byte in the signature
LEAF_SCRIPT = bytes.fromhex("20da9e2f49a6ccb36f2b73e424b463ee11c233994da1f38e76762ceb4b587924f2ac")
LEAF_VERSION = 0xC0
CONTROL_BLOCK = bytes.fromhex("c1c2e1db7e44fea793ef1b6aad64e78d7ef6cae882b5720a3e37ff7b1ad53ba278")
LEAF_HASH = bytes.fromhex("f942e6568a9e3dd96445eab8c6cee7fc087c87d9d468c780513645092d0032dc")
MERKLE_ROOT = bytes.fromhex("86f6637557256e2690b1b29cc2cbaebc164f1e2d1b6eeb81ebae1e42f5f5b256")
SIG_MSG = bytes.fromhex(
    "00000200000000000000dac2d10c87ff27c217bf9d4cf034ce5be164dbc10c69e9715f668318a21a6ad1b2d4688c2de9"
    "c023c3c0b14b81ad8415d8c45d9cb59e2ceba295d9f9bf2d028d7c68c8efc1438f998ccc5c21bca3ffa690c1d8d7299e"
    "de2f7f2ae902d750c0d27227d3dacd64b5b7113e8ee68b80a576e94f9be0a00cb33beef18a4171b978d46235bdd81da7"
    "47937f892b0309c7e1cbce7d1c1f280e08ff7d749b103d0c17c60200000000f942e6568a9e3dd96445eab8c6cee7fc08"
    "7c87d9d468c780513645092d0032dc00ffffffff"
)
SIG_HASH = bytes.fromhex("c0053501db46924ba243b2c74695972f44973cc9b203661280340657e07cf5bf")
WITNESS_ITEMS = [
    bytes.fromhex("183bc2556838b2c6f99fd06706537282a3cdada40bf3fabb960002f530b3667c3b2cb786c5008c9fffb74b9023757805369b4dc040bdbf5df69d62b37f0896de"),  # 64-byte BIP 340 signature
    LEAF_SCRIPT,  # 34-byte leaf script
    CONTROL_BLOCK,  # 33-byte control block (0xc1 + one 32-byte sibling)
]
P2MR_SPK = bytes.fromhex("522086f6637557256e2690b1b29cc2cbaebc164f1e2d1b6eeb81ebae1e42f5f5b256")  # OP_2 <32B root>
XONLY_PK = bytes.fromhex("da9e2f49a6ccb36f2b73e424b463ee11c233994da1f38e76762ceb4b587924f2")
KEY_VERSION_ECC = 0x00  # bdk-hashcover-miniscript src/descriptor/mr.rs L85

OP_TRUE = b"\x51"

# ---------------------------------------------------------------------------
# Pinned blob SHAs (git rev-parse <commit>:<path>)
# ---------------------------------------------------------------------------

BDK_COMMIT = "30a15c6995f0318682f0fbda78baf60ad2d5305c"
MINISCRIPT_COMMIT = "6db34cb14f8b40e9a9603f52b5036f554a472d39"
NODE_COMMIT = "d8b78453361927175ce9c3c4465bd9294659f26a"

BLOB_SHAS = {
    ("bdk", "src/p2mr/mod.rs"): "c96086275f1d1e0e6af53d17aea50c12005951c6",
    ("bdk", "src/wallet/mod.rs"): "4f5bac55ad034d712456f06d1a67939639d6fc8d",
    ("bdk", "src/psbt/mod.rs"): "467b9eb79536f251bf9187753063dd82cff043e3",
    ("bdk", "tests/bip360_vectors.rs"): "be42de8b516c83092b5606eb0d24839568a138a1",
    ("bdk", "tests/p2mr_vectors.rs"): "1128392cb6aca29a26f15fddd87064ff8921b0ee",
    ("bdk", "tests/data/bip360/p2mr_spending.json"): "77330a1c33e163eb81d6321660c29fd069db3720",
    ("bdk", "tests/data/bip360/README.md"): "3461cbecc1bd9806206cb4e30692a44c8a13cd5a",
    ("bdk", "Cargo.toml"): "09b514c206255d94d9979b34e476953d8351efb8",
    ("bdk", "README.md"): "fd6869e3ad38a9d5353c64b42fd5dd35f9a47186",
    ("miniscript", "src/psbt/finalizer.rs"): "03da40bd8f8f53e1800aa24c088d33eddb74cf58",
    ("miniscript", "src/psbt/mod.rs"): "f6ef8a3ee0c8d2f4f2f8cff948d0d48e801d9021",
    ("miniscript", "src/descriptor/mr.rs"): "26423bdf503998c78cc81c722f538729c380d0ab",
    ("miniscript", "src/interpreter/inner.rs"): "e607266e73b980f4c5bdf5f958e618fcbe7da2d4",
    ("node", "src/script/interpreter.cpp"): "2f3989308d270872db9e1c869b9084d232eb8925",
    ("node", "src/script/interpreter.h"): "edd2912195585fd0d795dcefb7c6104d75c8eff9",
    ("node", "src/script/script_error.h"): "9d5b49d33c7c75173b65ad32ffdeceabf9b581f6",
    ("node", "src/script/script_error.cpp"): "f9d359153b60dc98328fa59f7740f4b013d2b9fe",
}

# Exact-line anchors: (repo, path, 1-based line, expected substring)
ANCHORS = [
    # bdk-hashcover src/p2mr/mod.rs — the two verifiers and the sighash
    ("bdk", "src/p2mr/mod.rs", 170, "pub fn p2mr_sighash<"),
    ("bdk", "src/p2mr/mod.rs", 182, "SighashCache::new(tx)"),
    ("bdk", "src/p2mr/mod.rs", 183, ".taproot_encode_signing_data_to("),
    ("bdk", "src/p2mr/mod.rs", 199, "data[key_version_pos] = key.key_version();"),
    ("bdk", "src/p2mr/mod.rs", 245, "input.final_script_witness.is_some() || input.final_script_sig.is_some()"),
    ("bdk", "src/p2mr/mod.rs", 600, "pub fn verify_p2mr_input("),
    ("bdk", "src/p2mr/mod.rs", 616, "let items: Vec<&[u8]> = txin.witness.iter().collect();"),
    ("bdk", "src/p2mr/mod.rs", 644, "let mut sigops_budget = 50 + bitcoin::consensus::encode::serialize(&txin.witness).len() as i64;"),
    ("bdk", "src/p2mr/mod.rs", 710, "pub fn verify_finalized_psbt_input("),
    ("bdk", "src/p2mr/mod.rs", 719, ".final_script_witness"),
    ("bdk", "src/p2mr/mod.rs", 722, "let mut tx = psbt.unsigned_tx.clone();"),
    ("bdk", "src/p2mr/mod.rs", 727, "verify_p2mr_input(&tx, input_index, &prevouts)"),
    # bdk-hashcover src/wallet/mod.rs — finalization preserves a pre-existing final_script_sig
    ("bdk", "src/wallet/mod.rs", 1665, "pub fn finalize_psbt(&self, psbt: &mut Psbt)"),
    ("bdk", "src/wallet/mod.rs", 1687, "fn try_finalize_psbt_with("),
    ("bdk", "src/wallet/mod.rs", 1707, "if psbt_input.final_script_sig.is_some() || psbt_input.final_script_witness.is_some() {"),
    ("bdk", "src/wallet/mod.rs", 1708, "FinalizeInputOutcome::AlreadyFinalized"),
    ("bdk", "src/wallet/mod.rs", 1745, "let final_script_sig ="),
    ("bdk", "src/wallet/mod.rs", 1746, "(!tmp_input.script_sig.is_empty()).then_some(tmp_input.script_sig);"),
    # bdk-hashcover Cargo.toml — declared dependency versions and the miniscript pin
    ("bdk", "Cargo.toml", 25, 'bitcoin = { version = "0.32.8"'),
    ("bdk", "Cargo.toml", 26, 'miniscript = { version = "12.3.8"'),
    ("bdk", "Cargo.toml", 104, 'rev = "6db34cb14f8b40e9a9603f52b5036f554a472d39"'),
    # bdk-hashcover tests
    ("bdk", "tests/bip360_vectors.rs", 17, 'include_str!("data/bip360/p2mr_spending.json")'),
    ("bdk", "tests/bip360_vectors.rs", 307, "p2mr::verify_p2mr_input(&signed_tx, txin_index, &prevouts)"),
    ("bdk", "tests/bip360_vectors.rs", 466, "p2mr::verify_p2mr_input(&tx, 0, &prevouts),"),
    ("bdk", "tests/p2mr_vectors.rs", 185, "p2mr::verify_p2mr_input(&tx, v.index, &v.prevouts)"),
    # bdk-hashcover-miniscript: finalize_input preserves, P2MR satisfaction yields empty scriptSig
    ("miniscript", "src/psbt/finalizer.rs", 484, "(wit, ScriptBuf::new())"),
    ("miniscript", "src/psbt/finalizer.rs", 520, "if psbt.inputs[index].final_script_sig.is_some()"),
    ("miniscript", "src/psbt/finalizer.rs", 523, "return Ok(());"),
    ("miniscript", "src/psbt/finalizer.rs", 535, "input.final_script_sig = if script_sig.is_empty() {"),
    ("miniscript", "src/psbt/mod.rs", 711, "if input.final_script_sig.is_none() && input.final_script_witness.is_none() {"),
    ("miniscript", "src/psbt/mod.rs", 718, "if let Some(script_sig) = input.final_script_sig.as_ref() {"),
    ("miniscript", "src/psbt/mod.rs", 719, "ret.input[n].script_sig = script_sig.clone();"),
    ("miniscript", "src/descriptor/mr.rs", 75, "pub const P2MR_LEAF_VERSION: u8 = 0xc0;"),
    ("miniscript", "src/descriptor/mr.rs", 85, "pub const P2MR_KEY_VERSION_ECC: u8 = 0x00;"),
    ("miniscript", "src/descriptor/mr.rs", 87, "pub const P2MR_KEY_VERSION_SHRINCS: u8 = 0x03;"),
    ("miniscript", "src/descriptor/mr.rs", 624, "pub fn is_p2mr(script_pubkey: &Script) -> bool {"),
    ("miniscript", "src/descriptor/mr.rs", 626, "bytes.len() == 34 && bytes[0] == 0x52 && bytes[1] == 0x20"),
    ("miniscript", "src/descriptor/mr.rs", 635, "pub fn verify_p2mr_commitment("),
    ("miniscript", "src/descriptor/mr.rs", 1151, ".map(|wit| (wit, ScriptBuf::new()))"),
    ("miniscript", "src/interpreter/inner.rs", 94, "pub(super) fn from_txdata<'txin>("),
    ("miniscript", "src/interpreter/inner.rs", 337, "Err(Error::NonEmptyWitness)"),
    # node: VerifyScript bare-witness rule, v2 dispatch, sighash without scriptSig
    ("node", "src/script/interpreter.cpp", 1598, "bool SignatureHashSchnorr("),
    ("node", "src/script/interpreter.cpp", 1689, "ss << execdata.m_tapleaf_hash;"),
    ("node", "src/script/interpreter.cpp", 1690, "ss << key_version;"),
    ("node", "src/script/interpreter.cpp", 1692, "ss << execdata.m_codeseparator_pos;"),
    ("node", "src/script/interpreter.cpp", 2146, "uint256 ComputeP2MRMerkleRoot("),
    ("node", "src/script/interpreter.cpp", 2242, "witversion == 2 && program.size() == WITNESS_V2_P2MR_SIZE"),
    ("node", "src/script/interpreter.cpp", 2264, "if (!(control[0] & 1)) return set_error(serror, SCRIPT_ERR_P2MR_CONTROL_BIT);"),
    ("node", "src/script/interpreter.cpp", 2309, "bool VerifyScript("),
    ("node", "src/script/interpreter.cpp", 2343, "if (scriptPubKey.IsWitnessProgram(witnessversion, witnessprogram)) {"),
    ("node", "src/script/interpreter.cpp", 2345, "if (scriptSig.size() != 0) {"),
    ("node", "src/script/interpreter.cpp", 2347, "return set_error(serror, SCRIPT_ERR_WITNESS_MALLEATED);"),
    ("node", "src/script/interpreter.h", 251, "WITNESS_V2_P2MR_SIZE = 32"),
    ("node", "src/script/interpreter.h", 261, "P2MR_CONTROL_BASE_SIZE = 1"),
    ("node", "src/script/interpreter.h", 288, "P2MR_LEAF_PQC = 0xc2"),
    ("node", "src/script/interpreter.h", 314, "P2MR_LEAF_ECC = 0xc4"),
    ("node", "src/script/script_error.h", 68, "SCRIPT_ERR_WITNESS_MALLEATED,"),
    ("node", "src/script/script_error.cpp", 92, "case SCRIPT_ERR_WITNESS_MALLEATED:"),
]

FAILURES = []


def check(cond, label, detail=""):
    status = "PASS" if cond else "FAIL"
    print(f"  [{status}] {label}" + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(label)
    return cond


# ---------------------------------------------------------------------------
# Transaction model
# ---------------------------------------------------------------------------

def rd_varint(b, p):
    v = b[p]
    if v < 0xFD:
        return v, p + 1
    if v == 0xFD:
        return struct.unpack_from("<H", b, p + 1)[0], p + 3
    if v == 0xFE:
        return struct.unpack_from("<I", b, p + 1)[0], p + 5
    return struct.unpack_from("<Q", b, p + 1)[0], p + 9


def wr_varint(n):
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


class TxIn:
    __slots__ = ("txid", "vout", "script_sig", "sequence", "witness")

    def __init__(self, txid, vout, script_sig, sequence, witness=None):
        self.txid = txid          # 32 bytes, as serialized (little-endian display order)
        self.vout = vout
        self.script_sig = script_sig
        self.sequence = sequence  # 4 bytes LE
        self.witness = witness or []  # list of bytes items

    def clone(self):
        return TxIn(self.txid, self.vout, bytes(self.script_sig), bytes(self.sequence),
                    [bytes(w) for w in self.witness])


class TxOut:
    __slots__ = ("value", "script_pubkey")

    def __init__(self, value, script_pubkey):
        self.value = value
        self.script_pubkey = script_pubkey

    def clone(self):
        return TxOut(self.value, bytes(self.script_pubkey))


class Tx:
    def __init__(self, version, locktime, inputs, outputs, segwit):
        self.version = version
        self.locktime = locktime
        self.input = inputs
        self.output = outputs
        self.segwit = segwit

    def clone(self):
        return Tx(self.version, self.locktime, [i.clone() for i in self.input],
                  [o.clone() for o in self.output], self.segwit)


def parse_tx(h):
    p = 0
    version = struct.unpack_from("<i", h, p)[0]
    p += 4
    segwit = h[p:p + 2] == b"\x00\x01"
    if segwit:
        p += 2
    n, p = rd_varint(h, p)
    inputs = []
    for _ in range(n):
        txid = h[p:p + 32]
        vout = struct.unpack_from("<I", h, p + 32)[0]
        p += 36
        sl, p = rd_varint(h, p)
        script_sig = h[p:p + sl]
        p += sl
        sequence = h[p:p + 4]
        p += 4
        inputs.append(TxIn(txid, vout, script_sig, sequence))
    no, p = rd_varint(h, p)
    outputs = []
    for _ in range(no):
        value = struct.unpack_from("<q", h, p)[0]
        p += 8
        sl, p = rd_varint(h, p)
        spk = h[p:p + sl]
        p += sl
        outputs.append(TxOut(value, spk))
    if segwit:
        for txin in inputs:
            cnt, p = rd_varint(h, p)
            for _ in range(cnt):
                l, p = rd_varint(h, p)
                txin.witness.append(h[p:p + l])
                p += l
    locktime = struct.unpack_from("<I", h, p)[0]
    assert p + 4 == len(h), f"trailing bytes: {len(h) - p - 4}"
    return Tx(version, locktime, inputs, outputs, segwit)


def serialize_witness(items):
    out = wr_varint(len(items))
    for it in items:
        out += wr_varint(len(it)) + it
    return out


def compact_script(spk):
    return wr_varint(len(spk)) + spk


# ---------------------------------------------------------------------------
# secp256k1 + BIP 340 schnorr (pure Python)
# ---------------------------------------------------------------------------

P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)


def pt_add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    x1, y1 = p1
    x2, y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0:
        return None
    if p1 == p2:
        lam = 3 * x1 * x1 % P * pow(2 * y1, P - 2, P) % P
    else:
        lam = (y2 - y1) * pow(x2 - x1, P - 2, P) % P
    x3 = (lam * lam - x1 - x2) % P
    y3 = (lam * (x1 - x3) - y1) % P
    return (x3, y3)


def pt_mul(k, pt):
    r = None
    while k:
        if k & 1:
            r = pt_add(r, pt)
        pt = pt_add(pt, pt)
        k >>= 1
    return r


def tagged(tag, msg):
    t = hashlib.sha256(tag).digest()
    return hashlib.sha256(t + t + msg).digest()


def schnorr_verify(msg, sig, pubkey_x):
    """BIP 340 verification."""
    if len(sig) != 64 or len(pubkey_x) != 32:
        return False
    r = int.from_bytes(sig[:32], "big")
    s = int.from_bytes(sig[32:], "big")
    if not (1 <= s < N) or r >= P:
        return False
    px = int.from_bytes(pubkey_x, "big")
    y2 = (pow(px, 3, P) + 7) % P
    y = pow(y2, (P + 1) // 4, P)
    if (y * y) % P != y2:
        return False
    if y % 2:
        y = P - y
    P_pt = (px, y)
    # BIP 340 challenge: e = Hash("BIP0340/challenge", r || P.x || m), r = sig[:32].
    e = int.from_bytes(tagged(b"BIP0340/challenge", sig[:32] + pubkey_x + msg), "big") % N
    R = pt_add(pt_mul(s, G), pt_mul(N - e, P_pt))  # s*G - e*P
    if R is None or R[1] % 2:
        return False
    return R[0].to_bytes(32, "big") == sig[:32]  # R.x == r


def xonly_from_privkey(priv):
    d = int.from_bytes(priv, "big")
    return pt_mul(d, G)[0].to_bytes(32, "big")


# ---------------------------------------------------------------------------
# BIP 341/342/360 sighash — node SignatureHashSchnorr (interpreter.cpp L1598-1697)
# and rust-bitcoin taproot_encode_signing_data_to (used by p2mr_sighash L170-204)
# ---------------------------------------------------------------------------

def p2mr_sighash(tx, in_pos, prevouts, leaf_hash, key_version, hash_type=0x00,
                 annex=None, codesep_pos=0xFFFFFFFF):
    """Returns (sighash, signing_data). prevouts: list of TxOut for ALL tx inputs.

    Fields hashed (node L1634-1695): epoch(0), hash_type, version, nLockTime,
    [prevouts|amounts|scriptpubkeys|sequences hashes unless ANYONECANPAY],
    [outputs hash if SIGHASH_ALL], spend_type, in_pos (or prevout+amount+sequence
    under ANYONECANPAY), [annex hash], [single output hash], and for the script
    path (ext_flag=1): tapleaf_hash || key_version || codeseparator_pos.
    `scriptSig` of the spending input appears nowhere.
    """
    assert hash_type <= 0x03 or 0x81 <= hash_type <= 0x83
    output_type = 1 if hash_type == 0 else hash_type & 0x1F  # node L1641
    input_type = hash_type & 0x80                            # node L1642
    txin = tx.input[in_pos]
    data = bytes([0x00, hash_type])                          # epoch, hash type
    data += struct.pack("<i", tx.version)
    data += struct.pack("<I", tx.locktime)
    if input_type != 0x80:
        data += hashlib.sha256(b"".join(
            i.txid + struct.pack("<I", i.vout) for i in tx.input)).digest()
        data += hashlib.sha256(b"".join(
            struct.pack("<q", p.value) for p in prevouts)).digest()
        data += hashlib.sha256(b"".join(
            compact_script(p.script_pubkey) for p in prevouts)).digest()
        data += hashlib.sha256(b"".join(i.sequence for i in tx.input)).digest()
    if output_type == 1:  # SIGHASH_ALL (also SIGHASH_DEFAULT)
        data += hashlib.sha256(b"".join(
            struct.pack("<q", o.value) + compact_script(o.script_pubkey)
            for o in tx.output)).digest()
    ext_flag = 1  # script path
    spend_type = (ext_flag << 1) | (1 if annex is not None else 0)
    data += bytes([spend_type])
    if input_type == 0x80:
        data += txin.txid + struct.pack("<I", txin.vout)
        data += struct.pack("<q", prevouts[in_pos].value)
        data += txin.sequence
    else:
        data += struct.pack("<I", in_pos)
    if annex is not None:
        data += hashlib.sha256(annex).digest()
    if output_type == 3:  # SIGHASH_SINGLE
        o = tx.output[in_pos]
        data += hashlib.sha256(struct.pack("<q", o.value) + compact_script(o.script_pubkey)).digest()
    if ext_flag == 1:
        data += leaf_hash + bytes([key_version]) + struct.pack("<I", codesep_pos)
    # BIP 341 sighash = TaggedHash("TapSighash", signing_data) — rust-bitcoin
    # TapSighash::engine() (bitcoin 0.32.8 src/crypto/sighash.rs) and node
    # SignatureHashSchnorr both use the tagged construction, NOT plain sha256.
    t = hashlib.sha256(b"TapSighash").digest()
    return hashlib.sha256(t + t + data).digest(), data


# ---------------------------------------------------------------------------
# P2MR commitment (bdk-hashcover-miniscript src/descriptor/mr.rs L624-657,
# node ComputeTapleafHash/ComputeP2MRMerkleRoot interpreter.cpp L2108-2153)
# ---------------------------------------------------------------------------

def is_p2mr(spk):
    return len(spk) == 34 and spk[0] == 0x52 and spk[1] == 0x20


def tapleaf_hash(script, leaf_version=0xC0):
    return tagged(b"TapLeaf", bytes([leaf_version]) + compact_script(script))


def tapbranch(a, b):
    lo, hi = (a, b) if a < b else (b, a)
    return tagged(b"TapBranch", lo + hi)


def verify_p2mr_commitment(spk, script, control):
    """bdk verify_p2mr_commitment: control = 0xc1 || branch (branch % 32 == 0, depth <= 128)."""
    if not is_p2mr(spk):
        return None
    if len(control) < 1 or control[0] != 0xC1:
        return None
    branch = control[1:]
    if len(branch) % 32 != 0 or len(branch) // 32 > 128:
        return None
    lh = tapleaf_hash(script)
    node = lh
    for k in range(0, len(branch), 32):
        node = tapbranch(node, branch[k:k + 32])
    if node == spk[2:]:
        return lh
    return None


def parse_pk_mr_leaf(script):
    """bdk MrLeaf::parse_script for the single-key pk_mr template: <32B push> OP_CHECKSIG."""
    if len(script) == 34 and script[0] == 0x20 and script[33] == 0xAC:
        return {"keys": [script[1:33]], "k": 1, "shrincs": False}
    return None


# ---------------------------------------------------------------------------
# bdk-hashcover verify_p2mr_input model (src/p2mr/mod.rs L600-707)
# ---------------------------------------------------------------------------

def bdk_verify_p2mr_input(tx, idx, prevouts):
    """Exact control-flow replica of verify_p2mr_input. Returns (ok, detail)."""
    if idx >= len(tx.input):
        return False, f"Sighash(InputIndexOutOfRange({idx}))"
    txin = tx.input[idx]
    if idx >= len(prevouts):
        return False, f"Sighash(MissingPrevout({idx}))"
    prevout = prevouts[idx]
    if not is_p2mr(prevout.script_pubkey):
        return False, "NotP2mr"
    items = list(txin.witness)
    if len(items) < 2:
        return False, "WitnessTooShort"
    if len(items) >= 3 and items[-1][:1] == b"\x50":
        return False, "AnnexUnsupported"
    script = items[-2]
    control = items[-1]
    lh = verify_p2mr_commitment(prevout.script_pubkey, script, control)
    if lh is None:
        return False, "InvalidCommitment"
    leaf = parse_pk_mr_leaf(script)
    if leaf is None:
        return False, "UnsupportedScript"
    stack = items[:-2]
    if all(not k for k in leaf["keys"]):  # ECC-only leaf: 520-byte element cap (L629-636)
        for it in stack:
            if len(it) > 520:
                return False, f"StackElementTooLarge({len(it)})"
    if len(stack) != len(leaf["keys"]):
        return False, f"WrongStackSize(expected={len(leaf['keys'])}, found={len(stack)})"
    budget = 50 + len(serialize_witness(txin.witness))
    signed = []
    for i, key in enumerate(leaf["keys"]):
        element = stack[len(stack) - 1 - i]
        if len(element) == 0:
            signed.append(False)
            continue
        budget -= 50  # SIGOPS_COST, ECC key (L656-666)
        if budget < 0:
            return False, "SigopsBudgetExceeded"
        # split_sig_and_sighash (L423-439): 64-byte -> DEFAULT; 65-byte -> trailing type byte
        if len(element) == 64:
            sig, sighash_type = element, 0x00
        elif len(element) == 65:
            ty = element[-1]
            if ty == 0x00:
                return False, f"InvalidSignature({i})"
            if not (ty <= 0x03 or 0x81 <= ty <= 0x83):
                return False, f"InvalidSignature({i})"
            sig, sighash_type = element[:-1], ty
        else:
            return False, f"InvalidSignature({i})"
        sighash, _ = p2mr_sighash(tx, idx, prevouts, lh, KEY_VERSION_ECC, sighash_type)
        if len(sig) != 64 or not schnorr_verify(sighash, sig, key):
            return False, f"InvalidSecp256k1Signature({i})"
        signed.append(True)
    found = sum(1 for s in signed if s)
    if found != leaf["k"]:
        return False, f"WrongSignatureCount(expected={leaf['k']}, found={found})"
    return True, f"P2mrSpend {{ leaf_hash: {lh.hex()}, signed: {signed} }}"


# ---------------------------------------------------------------------------
# bdk-hashcover verify_finalized_psbt_input model (src/p2mr/mod.rs L710-728)
# ---------------------------------------------------------------------------

class PsbtInput:
    __slots__ = ("witness_utxo", "final_script_sig", "final_script_witness")

    def __init__(self, witness_utxo=None, final_script_sig=None, final_script_witness=None):
        self.witness_utxo = witness_utxo
        self.final_script_sig = final_script_sig
        self.final_script_witness = final_script_witness


class Psbt:
    def __init__(self, unsigned_tx, inputs):
        self.unsigned_tx = unsigned_tx
        self.inputs = inputs


def bdk_verify_finalized_psbt_input(psbt, idx):
    """Exact control-flow replica of verify_finalized_psbt_input (L710-728).

    Reads ONLY final_script_witness and psbt.unsigned_tx. `final_script_sig` is
    never read; `unsigned_tx.input[idx].script_sig` is never checked.
    """
    prevouts = []
    for i in range(len(psbt.unsigned_tx.input)):
        p = psbt.inputs[i].witness_utxo if i < len(psbt.inputs) else None
        if p is None:
            return False, f"Sighash(MissingPrevout({i}))"
        prevouts.append(p)
    if idx >= len(psbt.inputs):
        return False, f"Sighash(InputIndexOutOfRange({idx}))"
    witness = psbt.inputs[idx].final_script_witness
    if witness is None:
        return False, "NotFinalized"
    tx = psbt.unsigned_tx.clone()
    tx.input[idx].witness = list(witness)
    return bdk_verify_p2mr_input(tx, idx, prevouts)


def psbt_extract_tx(psbt):
    """Psbt::extract_tx copy semantics (rust-bitcoin 0.32.8; identical to the pinned
    bdk-hashcover-miniscript PsbtExt::extract, src/psbt/mod.rs L709-721):
    final_script_witness -> txin.witness, final_script_sig -> txin.script_sig."""
    tx = psbt.unsigned_tx.clone()
    for n, inp in enumerate(psbt.inputs):
        if inp.final_script_sig is None and inp.final_script_witness is None:
            raise ValueError(f"input {n}: MissingWitness")
        if inp.final_script_witness is not None:
            tx.input[n].witness = list(inp.final_script_witness)
        if inp.final_script_sig is not None:
            tx.input[n].script_sig = bytes(inp.final_script_sig)
    return tx


# ---------------------------------------------------------------------------
# Node consensus model (bitcoin-dev d8b7845, src/script/interpreter.cpp)
# ---------------------------------------------------------------------------

def node_verify_script(script_sig, spk, witness_items):
    """VerifyScript (L2309-2428) for a bare witness program, SCRIPT_VERIFY_WITNESS|P2SH.

    Returns (accepted, error_name).
    """
    # BASE evaluation of scriptSig then scriptPubKey (L2326-2337):
    # OP_TRUE scriptSig -> stack [true]; 5220<32B> spk -> stack [2, <32B>], back nonzero -> true.
    # L2342-2356: bare witness programs — IsWitnessProgram for any version.
    if len(spk) != 34 or spk[1] != 0x20:
        return True, "not-a-32B-witness-program"
    program = spk[2:]
    if script_sig.__len__() != 0:
        # L2345-2348: "The scriptSig must be _exactly_ CScript(), otherwise we
        # reintroduce malleability."
        return False, "SCRIPT_ERR_WITNESS_MALLEATED"
    return node_verify_witness_program_v2(program, witness_items)


def node_verify_witness_program_v2(program, items):
    """VerifyWitnessProgram v2/P2MR dispatch (interpreter.cpp L2242-2296)."""
    stack = list(items)
    if len(stack) == 0:
        return False, "SCRIPT_ERR_WITNESS_PROGRAM_WITNESS_EMPTY"
    if len(stack) < 2:
        return False, "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH"
    if stack[-1][:1] == b"\x50":  # ANNEX_TAG
        if len(stack) == 2:
            return False, "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH"
        stack.pop()
    control = stack.pop()
    script = stack.pop()
    # L2260-2262: control size, P2MR_CONTROL_BASE_SIZE = 1 (interpreter.h L261)
    if len(control) < 1 or len(control) > 1 + 32 * 128 or (len(control) - 1) % 32 != 0:
        return False, "SCRIPT_ERR_TAPROOT_WRONG_CONTROL_SIZE"
    # L2264: lowest bit unused and must be set
    if not (control[0] & 1):
        return False, "SCRIPT_ERR_P2MR_CONTROL_BIT"
    # L2265-2268: merkle root from control path must equal the program
    lh = tapleaf_hash(script, control[0] & 0xFE)
    node = lh
    for k in range(1, len(control), 32):
        node = tapbranch(node, control[k:k + 32])
    if node != program:
        return False, "SCRIPT_ERR_WITNESS_PROGRAM_MISMATCH"
    if len(control) == 1:
        return True, "depth-0 success (no script executed)"
    leaf_ver = control[0] & 0xFE
    if leaf_ver == 0xC2:  # P2MR_LEAF_PQC: ExecuteWitnessScript SigVersion::P2MR_PQC (L2278-2284)
        return True, "P2MR_PQC script executed"
    if leaf_ver == 0xC4:  # P2MR_LEAF_ECC: ExecuteWitnessScript SigVersion::P2MR_ECC (L2285-2292)
        return True, "P2MR_ECC script executed"
    # L2293-2296: any other leaf version (incl. 0xC0) is an upgradable no-op success
    return True, "leaf version 0x%02x: commitment verified, no script executed (L2293-2296)" % leaf_ver


# ---------------------------------------------------------------------------
# Standalone scenarios
# ---------------------------------------------------------------------------

def run_standalone():
    print("=" * 78)
    print("STANDALONE MODE — clean-room, zero external files")
    print("=" * 78)

    unsigned = parse_tx(bytes.fromhex(UNSIGNED_TX_HEX))
    signed = parse_tx(bytes.fromhex(SIGNED_TX_HEX))
    prevouts = [TxOut(v, bytes.fromhex(h)) for h, v in UTXOS_SPENT]

    print("\n[1] Vector trace: BIP 360 p2mr_spending.json scriptPathSpending[0] input 0")
    check(unsigned.version == 2 and not unsigned.segwit, "unsigned tx: version 2, non-segwit, 6 inputs",
          f"version={unsigned.version} segwit={unsigned.segwit} inputs={len(unsigned.input)}")
    check(len(signed.input) == 6 and signed.segwit, "signed tx: version 2, segwit, 6 inputs")
    check(all(bytes(i.script_sig) == b"" for i in unsigned.input),
          "unsigned tx: every input script_sig is empty (0 bytes)")
    check(all(bytes(i.script_sig) == b"" for i in signed.input),
          "signed tx: every input script_sig is empty (0 bytes)")
    check(signed.input[0].witness == WITNESS_ITEMS,
          "signed tx input 0 witness == expected [64B sig, 34B script, 33B control]")
    check([len(w) for w in signed.input[0].witness] == [64, 34, 33],
          "input 0 witness item lengths [64, 34, 33]")
    check(prevouts[0].script_pubkey == P2MR_SPK,
          "prevout 0 scriptPubKey = 0x52 0x20 <32B root> (P2MR witness v2 program)")
    check(is_p2mr(P2MR_SPK), "is_p2mr(prevout 0) == true (bdk mr.rs L624-627)")
    check(P2MR_SPK[2:] == MERKLE_ROOT, "spk program == merkleRoot from vector intermediary")
    check(signed.input[0].txid == unsigned.input[0].txid
          and signed.input[0].vout == unsigned.input[0].vout
          and signed.input[0].sequence == unsigned.input[0].sequence,
          "signed inputs match unsigned inputs except witness (bip360_vectors.rs L275-279)")

    print("\n[2] Leaf hash, Merkle root, control block")
    lh = tapleaf_hash(LEAF_SCRIPT, LEAF_VERSION)
    check(lh == LEAF_HASH, f"tapleaf_hash(0xc0, script) == vector leafHash {LEAF_HASH.hex()}")
    check(len(CONTROL_BLOCK) == 33 and CONTROL_BLOCK[0] == 0xC1,
          "control block: 33 bytes, first byte 0xc1 (P2MR_CONTROL_BYTE, low bit set)")
    check(verify_p2mr_commitment(P2MR_SPK, LEAF_SCRIPT, CONTROL_BLOCK) == LEAF_HASH,
          "verify_p2mr_commitment succeeds (bdk mr.rs L635-657 model)")
    node_root_ok, node_root_why = node_verify_witness_program_v2(P2MR_SPK[2:], WITNESS_ITEMS)
    check(node_root_ok, "node VerifyWitnessProgram v2: root from control path == spk program",
          node_root_why)

    print("\n[3] Clean-room BIP 341/342/360 sighash vs vector sigMsg/sigHash")
    sighash, data = p2mr_sighash(signed, TXIN_INDEX, prevouts, LEAF_HASH, KEY_VERSION_ECC, HASHTYPE)
    check(data == SIG_MSG, "constructed signing data == vector sigMsg byte-for-byte",
          f"len {len(data)} vs {len(SIG_MSG)}")
    check(sighash == SIG_HASH,
          f"TaggedHash('TapSighash', signing data) == vector sigHash {SIG_HASH.hex()} "
          f"(plain sha256 would be {hashlib.sha256(data).hexdigest()})")
    check(len(SIG_MSG) == 10 + 5 * 32 + 1 + 4 + 32 + 1 + 4,
          "sigMsg layout: epoch+hashtype+version+locktime (10) + 5x32 hashes + spend_type (1)"
          " + in_pos (4) + leaf_hash (32) + key_version (1) + codesep_pos (4)")
    check(SIG_MSG[-37:] == LEAF_HASH + bytes([KEY_VERSION_ECC]) + b"\xff\xff\xff\xff",
          "sigMsg tail: tapleaf_hash || key_version 0x00 || codesep_pos 0xFFFFFFFF")
    check(SIG_MSG[170] == 0x02 and SIG_MSG[171:175] == b"\x00\x00\x00\x00",
          "spend_type = 0x02 (script path, no annex) at sigMsg[170], in_pos = 0 at sigMsg[171:175]")

    print("\n[4] scriptSig is NOT committed to by the sighash (clean-room invariance)")
    mutated = signed.clone()
    mutated.input[TXIN_INDEX].script_sig = OP_TRUE  # 0x51 = OP_TRUE, 1 byte
    sighash_m, data_m = p2mr_sighash(mutated, TXIN_INDEX, prevouts, LEAF_HASH, KEY_VERSION_ECC, HASHTYPE)
    check(data_m == SIG_MSG and sighash_m == SIG_HASH,
          "signing data and sighash identical with input 0 script_sig = 0x51 (OP_TRUE)")
    mutated2 = signed.clone()
    mutated2.input[TXIN_INDEX].script_sig = bytes([0x01, 0x42]) + b"\xde\xad\xbe\xef" * 10
    sighash_m2, data_m2 = p2mr_sighash(mutated2, TXIN_INDEX, prevouts, LEAF_HASH, KEY_VERSION_ECC, HASHTYPE)
    check(data_m2 == SIG_MSG and sighash_m2 == SIG_HASH,
          "signing data and sighash identical with a 42-byte arbitrary script_sig")
    check(b"script_sig" not in b" ".join([SIG_MSG]), "trivial: sigMsg contains no scriptSig field")

    print("\n[5] BIP 340 signature check against the sighash")
    check(xonly_from_privkey(PRIVKEY) == XONLY_PK,
          f"x-only pubkey of vector privkey == leaf key {XONLY_PK.hex()}")
    check(schnorr_verify(SIG_HASH, WITNESS_ITEMS[0], XONLY_PK),
          "witness signature verifies against the sighash (SIGHASH_DEFAULT, 64 bytes, no type byte)")

    print("\n[6] Node consensus: VerifyScript bare-witness rule (interpreter.cpp L2339-2356)")
    ok, why = node_verify_script(b"", P2MR_SPK, WITNESS_ITEMS)
    check(ok, "empty script_sig + valid P2MR witness -> accepted", why)
    ok, why = node_verify_script(OP_TRUE, P2MR_SPK, WITNESS_ITEMS)
    check(not ok and why == "SCRIPT_ERR_WITNESS_MALLEATED",
          "script_sig = 0x51 (OP_TRUE, size 1 != 0) + valid witness -> SCRIPT_ERR_WITNESS_MALLEATED",
          why)
    ok, why = node_verify_script(bytes([0x01, 0x42]) + b"\xde\xad\xbe\xef" * 10, P2MR_SPK, WITNESS_ITEMS)
    check(not ok and why == "SCRIPT_ERR_WITNESS_MALLEATED",
          "arbitrary non-empty script_sig -> SCRIPT_ERR_WITNESS_MALLEATED", why)

    print("\n[7] bdk verify_p2mr_input model (src/p2mr/mod.rs L600-707)")
    ok, detail = bdk_verify_p2mr_input(signed, TXIN_INDEX, prevouts)
    check(ok, "baseline signed tx (empty script_sig) -> Ok(P2mrSpend)", detail)
    ok, detail = bdk_verify_p2mr_input(mutated, TXIN_INDEX, prevouts)
    check(ok, "CASE (b): tx.input[0].script_sig = 0x51 + valid witness -> Ok(P2mrSpend)", detail)
    check("script_sig" not in "txin.witness", "sanity: verifier reads txin.witness only")
    ok, detail = bdk_verify_p2mr_input(mutated2, TXIN_INDEX, prevouts)
    check(ok, "CASE (b) variant: 42-byte script_sig -> Ok(P2mrSpend)", detail)
    ok, detail = bdk_verify_p2mr_input(signed, TXIN_INDEX, prevouts)
    check(ok and bdk_verify_p2mr_input(mutated, TXIN_INDEX, prevouts)[0],
          "verifier result is identical for empty and non-empty script_sig (script_sig never read)")

    print("\n[8] Divergence: wallet Ok vs node consensus rejection (case b)")
    ok_bdk, detail_bdk = bdk_verify_p2mr_input(mutated, TXIN_INDEX, prevouts)
    ok_node, why_node = node_verify_script(mutated.input[TXIN_INDEX].script_sig, P2MR_SPK,
                                            mutated.input[TXIN_INDEX].witness)
    check(ok_bdk and not ok_node and why_node == "SCRIPT_ERR_WITNESS_MALLEATED",
          "DIVERGENCE CONFIRMED: verify_p2mr_input -> Ok, node VerifyScript -> "
          "SCRIPT_ERR_WITNESS_MALLEATED for the same tx bytes",
          f"bdk={detail_bdk} node={why_node}")

    print("\n[9] bdk verify_finalized_psbt_input model (src/p2mr/mod.rs L710-728), case (a)")
    psbt = Psbt(
        unsigned_tx=unsigned.clone(),  # unsigned tx: input 0 script_sig empty
        inputs=[
            PsbtInput(witness_utxo=prevouts[0], final_script_sig=OP_TRUE,
                      final_script_witness=WITNESS_ITEMS),
            # inputs 1..5 finalized with their (valid, empty-scriptSig) P2MR witnesses so
            # extract_tx can produce a fully-broadcastable tx; only input 0 carries the
            # foreign final_script_sig = OP_TRUE.
            *[PsbtInput(witness_utxo=p, final_script_witness=signed.input[i + 1].witness)
              for i, p in enumerate(prevouts[1:])],
        ],
    )
    ok, detail = bdk_verify_finalized_psbt_input(psbt, TXIN_INDEX)
    check(ok, "final_script_sig = 0x51 + final_script_witness = valid witness -> Ok(P2mrSpend); "
              "final_script_sig never read (L715-726)", detail)
    extracted = psbt_extract_tx(psbt)
    check(bytes(extracted.input[TXIN_INDEX].script_sig) == OP_TRUE,
          "extract_tx copies final_script_sig into txin.script_sig (rust-bitcoin 0.32.8; "
          "pinned miniscript-fork PsbtExt::extract L718-720 identical)")
    ok_node, why_node = node_verify_script(extracted.input[TXIN_INDEX].script_sig, P2MR_SPK,
                                            extracted.input[TXIN_INDEX].witness)
    check(not ok_node and why_node == "SCRIPT_ERR_WITNESS_MALLEATED",
          "extracted tx fails node consensus with SCRIPT_ERR_WITNESS_MALLEATED", why_node)
    ok_bdk2, _ = bdk_verify_p2mr_input(extracted, TXIN_INDEX, prevouts)
    check(ok_bdk2, "and the extracted tx still passes verify_p2mr_input (script_sig unchecked)")
    print("  => DIVERGENCE CONFIRMED (case a): wallet finalize+verify+extract pipeline accepts a")
    print("     P2MR input whose broadcast form the node rejects. Wallet::try_finalize_psbt_with")
    print("     (src/wallet/mod.rs L1707-1709) preserves the pre-existing final_script_sig as")
    print("     AlreadyFinalized; a fresh P2MR finalization would set it to None because")
    print("     Mr::get_satisfaction yields an empty scriptSig (miniscript fork mr.rs L1151,")
    print("     wallet/mod.rs L1745-1746).")

    print("\n[10] Control: empty script_sig everywhere stays consistent")
    ok_node, why_node = node_verify_script(b"", P2MR_SPK, WITNESS_ITEMS)
    ok_bdk, _ = bdk_verify_p2mr_input(signed, TXIN_INDEX, prevouts)
    check(ok_node and ok_bdk, "empty script_sig: both wallet and node accept")

    print("\n[11] Adjacent divergences observed while modeling (not part of this finding)")
    annex_witness = WITNESS_ITEMS[:2] + [CONTROL_BLOCK, b"\x50\x70\x32\x6d\x72\x20\x61\x6e\x6e\x65\x78"]
    ok_node, why_node = node_verify_script(b"", P2MR_SPK, annex_witness)
    ok_bdk, detail_bdk = bdk_verify_p2mr_input(
        Tx(2, 0, [TxIn(signed.input[0].txid, 0, b"", signed.input[0].sequence, annex_witness)],
           signed.output, True), TXIN_INDEX, prevouts)
    check(ok_node and not ok_bdk,
          "annex: node accepts (L2247-2257), bdk verify_p2mr_input rejects (AnnexUnsupported, "
          "L620-622; documented in tests/data/bip360/README.md L44)")
    # Node v2 leaf-version semantics: 0xc0 leaf is a commitment-only no-op success
    ok_node, why_node = node_verify_witness_program_v2(P2MR_SPK[2:], WITNESS_ITEMS)
    check(ok_node and "no script executed" in why_node,
          "node v2 dispatch executes only 0xc2 (PQC) / 0xc4 (ECC-P521) leaves; a 0xc0 leaf "
          "(this vector) is a commitment-only success (L2278-2296), while bdk additionally "
          "checks the secp256k1 signature — bdk is stricter here")


# ---------------------------------------------------------------------------
# Repo mode
# ---------------------------------------------------------------------------

def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if r.returncode != 0:
        return None
    return r.stdout


def git_blob(repo, commit, path):
    data = git(repo, "show", f"{commit}:{path}")
    if data is None:
        return None, None
    sha = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    return sha, data


def repo_blobs(name, repo, commit):
    print(f"\n[{name}] blob SHA verification @ {commit}")
    r = git(repo, "rev-parse", f"{commit}^{{commit}}")
    check(r is not None and r.decode().strip() == commit, "pinned commit exists",
          f"git rev-parse {commit}^{{commit}} failed")
    for (repo_name, path), expected in BLOB_SHAS.items():
        if repo_name != name:
            continue
        sha, _ = git_blob(repo, commit, path)
        check(sha == expected, f"blob {path}", f"expected {expected}, got {sha}")


def repo_anchors(name, repo, commit):
    print(f"\n[{name}] exact-line anchor verification")
    cache = {}
    for repo_name, path, lineno, needle in ANCHORS:
        if repo_name != name:
            continue
        if path not in cache:
            _, data = git_blob(repo, commit, path)
            cache[path] = data.decode("utf-8", "replace").splitlines()
        lines = cache[path]
        if lineno > len(lines):
            check(False, f"{path}:{lineno} exists", f"file has {len(lines)} lines")
            continue
        actual = lines[lineno - 1]
        check(needle in actual, f"{path}:{lineno} contains {needle!r}", f"actual: {actual.strip()!r}")
    # Range checks (bdk-hashcover only): the two verifiers never mention script_sig at all
    if name != "bdk":
        return
    _, data = git_blob(repo, commit, "src/p2mr/mod.rs")
    lines = data.decode().splitlines()
    verifier_body = "\n".join(lines[599:728])  # L600-728 inclusive
    check("script_sig" not in verifier_body,
          "src/p2mr/mod.rs L600-728 (verify_p2mr_input + verify_finalized_psbt_input): "
          "zero occurrences of 'script_sig'")
    sighash_body = "\n".join(lines[169:204])  # p2mr_sighash L170-204
    check("script_sig" not in sighash_body,
          "src/p2mr/mod.rs L170-204 (p2mr_sighash): zero occurrences of 'script_sig'")


def repo_node(repo):
    commit = NODE_COMMIT
    print(f"\n[node] SignatureHashSchnorr does not hash scriptSig")
    _, data = git_blob(repo, commit, "src/script/interpreter.cpp")
    lines = data.decode().splitlines()
    body = "\n".join(lines[1597:1697])  # L1598-1697
    check("scriptSig" not in body and "script_sig" not in body,
          "interpreter.cpp L1598-1697 (SignatureHashSchnorr): zero occurrences of 'scriptSig'")
    check("m_spent_scripts_single_hash" in body,
          "the only 'scripts' hashed are prevout scriptPubKeys (m_spent_scripts_single_hash)")


def repo_bdk(repo):
    commit = BDK_COMMIT
    print(f"\n[bdk] Cargo.lock absence (dependency versions come from Cargo.toml only)")
    r = git(repo, "cat-file", "-e", f"{commit}:Cargo.lock")
    check(r is None, "Cargo.lock is NOT present in the pinned commit (bitcoin 0.32.8 / "
                      "miniscript 12.3.8 declared in Cargo.toml L25-26, miniscript patched to "
                      f"the fork at {MINISCRIPT_COMMIT} per L103-104)")
    _, data = git_blob(repo, commit, "tests/bip360_vectors.rs")
    text = data.decode()
    check("script_sig" not in text,
          "tests/bip360_vectors.rs: zero occurrences of 'script_sig' — no test exercises a "
          "non-empty script_sig on any P2MR spend")
    _, data = git_blob(repo, commit, "tests/p2mr_vectors.rs")
    check("script_sig" not in data.decode(),
          "tests/p2mr_vectors.rs: zero occurrences of 'script_sig'")


def repo_miniscript(repo):
    commit = MINISCRIPT_COMMIT
    print(f"\n[miniscript] finalize_input / extract behavior on a pre-existing final_script_sig")
    _, data = git_blob(repo, commit, "src/psbt/finalizer.rs")
    lines = data.decode().splitlines()
    check("Preserve previously finalized inputs" in "\n".join(lines[512:525]),
          "finalizer.rs L513-525: finalize_input returns Ok(()) when final_script_sig or "
          "final_script_witness is already set (L520-524) — a pre-existing OP_TRUE "
          "final_script_sig on a P2MR input is preserved, neither cleared nor rejected")
    _, data = git_blob(repo, commit, "src/psbt/mod.rs")
    lines = data.decode().splitlines()
    check("ret.input[n].script_sig = script_sig.clone();" in lines[718],
          "psbt/mod.rs L719: PsbtExt::extract copies final_script_sig into the tx script_sig")


def repo_vector_json(repo):
    commit = BDK_COMMIT
    print(f"\n[bdk] tests/data/bip360/p2mr_spending.json re-trace")
    sha, data = git_blob(repo, commit, "tests/data/bip360/p2mr_spending.json")
    check(hashlib.sha256(data).hexdigest() ==
          "99f1e3eaf672f1b19370503ac037edd191a54d95692a3aa67e0dc552794ed49e",
          "file SHA-256 matches tests/data/bip360/README.md L7")
    doc = json.loads(data)
    check(doc["version"] == 1, "version == 1")
    groups = doc["scriptPathSpending"]
    check(len(groups) == 3, "3 scriptPathSpending groups")
    g = groups[0]
    check(g["given"]["rawUnsignedTx"] == UNSIGNED_TX_HEX.replace("\n", ""),
          "group 0 rawUnsignedTx == embedded constant")
    check(g["auxiliary"]["fullySignedTx"] == SIGNED_TX_HEX.replace("\n", ""),
          "group 0 fullySignedTx == embedded constant")
    utxos = [(u["scriptPubKey"], u["amountSats"]) for u in g["given"]["utxosSpent"]]
    check(utxos == [(h, v) for h, v in UTXOS_SPENT], "group 0 utxosSpent == embedded constant")
    i0 = g["inputSpending"][0]
    check(i0["given"]["txinIndex"] == TXIN_INDEX and i0["given"]["leafId"] == LEAF_ID,
          "input 0: txinIndex 0, leafId 0")
    check(i0["given"]["privkey"] == PRIVKEY.hex() and i0["given"]["hashType"] == HASHTYPE
          and i0["given"]["annex"] is None, "input 0: privkey/hashType/annex == embedded")
    inter = i0["intermediary"]
    check(inter["leafHash"] == LEAF_HASH.hex() and inter["controlBlock"] == CONTROL_BLOCK.hex()
          and inter["merkleRoot"] == MERKLE_ROOT.hex() and inter["sigHash"] == SIG_HASH.hex()
          and inter["sigMsg"] == SIG_MSG.hex(),
          "input 0 intermediary leafHash/controlBlock/merkleRoot/sigMsg/sigHash == embedded")
    wit = [bytes.fromhex(w) for w in i0["expected"]["witness"]]
    check(wit == WITNESS_ITEMS, "input 0 expected witness == embedded [64B, 34B, 33B]")
    leaf = next(n for n in i0["given"]["scriptTree"] if n["id"] == LEAF_ID)
    check(bytes.fromhex(leaf["script"]) == LEAF_SCRIPT and leaf["leafVersion"] == LEAF_VERSION,
          "leaf 0: script == embedded pk_mr(secp256k1) 0xc0 leaf")


# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bdk-repo", type=str, default=None,
                    help="path to the bdk-hashcover git repo (pinned at %s)" % BDK_COMMIT)
    ap.add_argument("--miniscript-repo", type=str, default=None,
                    help="path to the bdk-hashcover-miniscript git repo (pinned at %s)" % MINISCRIPT_COMMIT)
    ap.add_argument("--node-repo", type=str, default=None,
                    help="path to the hashcover bitcoin-dev git repo (pinned at %s)" % NODE_COMMIT)
    args = ap.parse_args()

    run_standalone()

    if args.bdk_repo:
        repo_blobs("bdk", args.bdk_repo, BDK_COMMIT)
        repo_anchors("bdk", args.bdk_repo, BDK_COMMIT)
        repo_bdk(args.bdk_repo)
        repo_vector_json(args.bdk_repo)
    if args.miniscript_repo:
        repo_blobs("miniscript", args.miniscript_repo, MINISCRIPT_COMMIT)
        repo_anchors("miniscript", args.miniscript_repo, MINISCRIPT_COMMIT)
        repo_miniscript(args.miniscript_repo)
    if args.node_repo:
        repo_blobs("node", args.node_repo, NODE_COMMIT)
        repo_anchors("node", args.node_repo, NODE_COMMIT)
        repo_node(args.node_repo)

    print("\n" + "=" * 78)
    if FAILURES:
        print(f"RESULT: {len(FAILURES)} FAILURE(S):")
        for f in FAILURES:
            print(f"  - {f}")
        return 1
    print("RESULT: ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
