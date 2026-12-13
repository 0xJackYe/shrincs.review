# Insert run-time-selected mutants (env P2MR_MUT=<n>) into a copy of interpreter.cpp.
# With P2MR_MUT unset or 0 the code behaves exactly as the original.
import sys
path = sys.argv[1]
src = open(path).read()

def rep(old, new):
    global src
    assert src.count(old) == 1, old[:80]
    src = src.replace(old, new)

rep('static bool IsTapscriptLike(SigVersion sigversion)\n',
    '#include <cstdlib>\nstatic int P2MRMut() { static const int m{[] { const char* e{std::getenv("P2MR_MUT")}; return e ? std::atoi(e) : 0; }()}; return m; }\n\nstatic bool IsTapscriptLike(SigVersion sigversion)\n')

# M1: the validation weight budget is never enforced in P2MR leaf versions.
# M2: a check with an unknown public key type is not charged against the budget.
rep('''    success = !sig.empty();
    if (success) {
        // Implement the sigops/witnesssize ratio test.
        // Passing with an upgradable public key version is also counted.
        assert(execdata.m_validation_weight_left_init);
        execdata.m_validation_weight_left -= VALIDATION_WEIGHT_PER_SIGOP_PASSED;
        if (execdata.m_validation_weight_left < 0) {
            return set_error(serror, SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT);
        }
    }
    if (pubkey.empty()) {
        return set_error(serror, SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY);
    }
    switch (GetP2MRKeyType(sigversion, pubkey)) {''',
'''    success = !sig.empty();
    if (success && !(P2MRMut() == 2 && !pubkey.empty() && GetP2MRKeyType(sigversion, pubkey) == P2MRKeyType::UNKNOWN)) {
        // Implement the sigops/witnesssize ratio test.
        // Passing with an upgradable public key version is also counted.
        assert(execdata.m_validation_weight_left_init);
        execdata.m_validation_weight_left -= VALIDATION_WEIGHT_PER_SIGOP_PASSED;
        if (execdata.m_validation_weight_left < 0 && P2MRMut() != 1) {
            return set_error(serror, SCRIPT_ERR_TAPSCRIPT_VALIDATION_WEIGHT);
        }
    }
    if (pubkey.empty()) {
        return set_error(serror, SCRIPT_ERR_TAPSCRIPT_EMPTY_PUBKEY);
    }
    switch (GetP2MRKeyType(sigversion, pubkey)) {''')

# M3: OP_IF/OP_NOTIF arguments need not be minimal in P2MR leaf versions.
rep('''                        if (IsTapscriptLike(sigversion)) {
                            // The input argument to the OP_IF and OP_NOTIF opcodes must be either''',
'''                        if (IsTapscriptLike(sigversion) && !(P2MRMut() == 3 && sigversion != SigVersion::TAPSCRIPT)) {
                            // The input argument to the OP_IF and OP_NOTIF opcodes must be either''')

# M4: OP_CHECKMULTISIG is available in the ECC leaf version.
rep('''                    if (IsTapscriptLike(sigversion)) return set_error(serror, SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG);''',
'''                    if (IsTapscriptLike(sigversion) && !(P2MRMut() == 4 && sigversion == SigVersion::P2MR_ECC)) return set_error(serror, SCRIPT_ERR_TAPSCRIPT_CHECKMULTISIG);''')

# M5: OP_SUCCESSx does not end execution in the ECC leaf version.
# M6: the initial stack size limit is not enforced in P2MR leaf versions.
rep('''            if (IsOpSuccess(opcode)) {
                if (flags & SCRIPT_VERIFY_DISCOURAGE_OP_SUCCESS) {''',
'''            if (IsOpSuccess(opcode) && !(P2MRMut() == 5 && sigversion == SigVersion::P2MR_ECC)) {
                if (flags & SCRIPT_VERIFY_DISCOURAGE_OP_SUCCESS) {''')
rep('''        if (stack.size() > MAX_STACK_SIZE) return set_error(serror, SCRIPT_ERR_STACK_SIZE);
    }''',
'''        if (stack.size() > MAX_STACK_SIZE && !(P2MRMut() == 6 && sigversion != SigVersion::TAPSCRIPT)) return set_error(serror, SCRIPT_ERR_STACK_SIZE);
    }''')

# M0 (control mutant, which the existing tests should kill): the control block bit is not checked.
rep('''        if (!(control[0] & 1)) return set_error(serror, SCRIPT_ERR_P2MR_CONTROL_BIT);''',
'''        if (!(control[0] & 1) && P2MRMut() != 100) return set_error(serror, SCRIPT_ERR_P2MR_CONTROL_BIT);''')

open(path, "w").write(src)
print("ok")
