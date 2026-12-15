# Apply one of 20 planted changes to the P2MR/HashCover relay code of shrincsnet/bitcoin-dev 52785a92.
# usage: policy_mutate.py <id> <repo-root>   (prints the file it changed)
import sys
M, root = sys.argv[1], sys.argv[2]
POL, VAL = root + "/src/policy/policy.cpp", root + "/src/validation.cpp"
P2MRCPP = root + "/src/script/p2mr.cpp"

def edit(path, anchor, old, new):
    s = open(path).read()
    i = s.index(anchor)
    j = s.index(old, i)
    s = s[:j] + new + s[j + len(old):]
    open(path, "w").write(s)
    return path

P2MR = "if (witnessversion == 2 && witnessprogram.size() == WITNESS_V2_P2MR_SIZE && !p2sh) {"
TAP = "if (witnessversion == 1 && witnessprogram.size() == WITNESS_V1_TAPROOT_SIZE && !p2sh) {"
LIM = "static unsigned int TapscriptStackItemLimit("
POLFLAGS = "script_verify_flags scriptVerifyFlags{STANDARD_SCRIPT_VERIFY_FLAGS |"
muts = {
 # P2MR annexes are not refused by policy
 "PA": lambda: edit(POL, P2MR, "                // Annexes are nonstandard as long as no semantics are defined for them.\n                return false;",
                    "                // Annexes are nonstandard as long as no semantics are defined for them.\n"),
 # annex refused only when the spend has script arguments (off by one: >= 4)
 "PB": lambda: edit(POL, P2MR, "if (stack.size() >= 3 && !stack.back().empty() && stack.back()[0] == ANNEX_TAG)",
                    "if (stack.size() >= 4 && !stack.back().empty() && stack.back()[0] == ANNEX_TAG)"),
 # 0xc4 item limit off by one (197 refused)
 "PC": lambda: edit(POL, P2MR, "if (item.size() > MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE) return false;",
                    "if (item.size() >= MAX_STANDARD_P2MR_ECC_STACK_ITEM_SIZE) return false;"),
 # 0xc4 leaf version compared without the mask (control byte 0xc5 never matches)
 "PD": lambda: edit(POL, P2MR, "if ((control_block[0] & TAPROOT_LEAF_MASK) == P2MR_LEAF_ECC) {",
                    "if (control_block[0] == P2MR_LEAF_ECC) {"),
 # no item limit in P2MR 0xc0 leaves
 "PE": lambda: edit(POL, P2MR, "if ((control_block[0] & TAPROOT_LEAF_MASK) == TAPROOT_LEAF_TAPSCRIPT) {",
                    "if (false) {"),
 # P2MR 0xc0 leaves keep the 80-byte limit even with OP_CHECKSHRINCS*
 "PF": lambda: edit(POL, P2MR, "const unsigned int limit{TapscriptStackItemLimit(script)};",
                    "const unsigned int limit{MAX_STANDARD_TAPSCRIPT_STACK_ITEM_SIZE};"),
 # Taproot 0xc0 leaves keep the 80-byte limit even with OP_CHECKSHRINCS* (HashCover's policy change undone)
 "PG": lambda: edit(POL, TAP, "const unsigned int limit{TapscriptStackItemLimit(script)};",
                    "const unsigned int limit{MAX_STANDARD_TAPSCRIPT_STACK_ITEM_SIZE};"),
 # the scan misses OP_CHECKSHRINCSADD
 "PH": lambda: edit(POL, LIM, "opcode == OP_CHECKSHRINCS || opcode == OP_CHECKSHRINCSVERIFY || opcode == OP_CHECKSHRINCSADD",
                    "opcode == OP_CHECKSHRINCS || opcode == OP_CHECKSHRINCSVERIFY"),
 # the scan misses OP_CHECKSHRINCSVERIFY
 "PI": lambda: edit(POL, LIM, "opcode == OP_CHECKSHRINCS || opcode == OP_CHECKSHRINCSVERIFY || opcode == OP_CHECKSHRINCSADD",
                    "opcode == OP_CHECKSHRINCS || opcode == OP_CHECKSHRINCSADD"),
 # the scan reads bytes, not opcodes: a 0xd2-0xd4 byte inside a push lifts the limit
 "PJ": lambda: edit(POL, LIM, "    const CScript script(script_bytes.begin(), script_bytes.end());",
                    "    for (const unsigned char b : script_bytes) {\n        if (b == OP_CHECKSHRINCS || b == OP_CHECKSHRINCSVERIFY || b == OP_CHECKSHRINCSADD) return MAX_STANDARD_CHECKSHRINCS_STACK_ITEM_SIZE;\n    }\n    const CScript script(script_bytes.begin(), script_bytes.end());"),
 # the scan stops at the first opcode
 "PK": lambda: edit(POL, LIM, "            return MAX_STANDARD_CHECKSHRINCS_STACK_ITEM_SIZE;\n        }\n",
                    "            return MAX_STANDARD_CHECKSHRINCS_STACK_ITEM_SIZE;\n        }\n        break;\n"),
 # empty P2MR control block not refused (then control_block[0] is read)
 "PL": lambda: edit(POL, P2MR, "                if (control_block.empty()) return false; // Empty control block is invalid\n", ""),
 # HashCover flags reach the mempool a block late (active at the tip, not the next block)
 "VA": lambda: edit(VAL, POLFLAGS, "if (DeploymentActiveAfter(m_active_chainstate.m_chain.Tip(), m_active_chainstate.m_chainman, Consensus::DEPLOYMENT_HASHCOVER)) {",
                    "if (DeploymentActiveAt(*m_active_chainstate.m_chain.Tip(), m_active_chainstate.m_chainman, Consensus::DEPLOYMENT_HASHCOVER)) {"),
 # the mempool adds only SCRIPT_VERIFY_CHECKSHRINCS (P2MR 0xc0 leaves stay an unknown version)
 "VB": lambda: edit(VAL, POLFLAGS, "scriptVerifyFlags |= HASHCOVER_SCRIPT_VERIFY_FLAGS;", "scriptVerifyFlags |= SCRIPT_VERIFY_CHECKSHRINCS;"),
 # the mempool does not disable the ECC leaf version after the Tripwire trips
 "VC": lambda: edit(VAL, POLFLAGS, "        scriptVerifyFlags |= SCRIPT_VERIFY_P2MR_ECC_DISABLED;\n", ""),
 # Tripwire eviction probe stops at an input with fewer than two witness items (e.g. a legacy input first)
 "TA": lambda: edit(P2MRCPP, "bool MaySpendP2MREccLeaf(", "        if (stack.size() < 2) continue;", "        if (stack.size() < 2) return false;"),
 # ... or at an input whose last witness item is not of a control block's length
 "TB": lambda: edit(P2MRCPP, "bool MaySpendP2MREccLeaf(", "!= P2MR_CONTROL_BASE_SIZE) continue;", "!= P2MR_CONTROL_BASE_SIZE) return false;"),
 # ... or looks at the first input only
 "TE": lambda: edit(P2MRCPP, "bool MaySpendP2MREccLeaf(", "for (const CTxIn& txin : tx.vin) {", "for (const CTxIn& txin : std::span{tx.vin}.first(1)) {"),
 # the 0xc4 item limit also counts the script and the control block
 "PM": lambda: edit(POL, P2MR, "                if ((control_block[0] & TAPROOT_LEAF_MASK) == P2MR_LEAF_ECC) {\n                    for (const auto& item : stack) {",
                    "                if ((control_block[0] & TAPROOT_LEAF_MASK) == P2MR_LEAF_ECC) {\n                    for (const auto& item : tx.vin[i].scriptWitness.stack) {"),
 # the P2MR 0xc0 item limit also counts the script and the control block
 "PN": lambda: edit(POL, P2MR, "                    const unsigned int limit{TapscriptStackItemLimit(script)};\n                    for (const auto& item : stack) {",
                    "                    const unsigned int limit{TapscriptStackItemLimit(script)};\n                    for (const auto& item : tx.vin[i].scriptWitness.stack) {"),
}
print(muts[M]())
