#!/usr/bin/env python3
# Written for this finding (MIT licence). It imports feature_p2mr.py and the
# test framework of shrincsnet/bitcoin-dev at d8b78453 and runs inside that tree.
"""P2MR consensus rules that feature_p2mr.py does not exercise.

Runs extra spends through the machinery of feature_p2mr.py (same Case format,
each checked against the mempool and in a block):

- the validation weight budget of 50 units per signature check, for a known
  and for an unknown public key type;
- minimal OP_IF arguments in both leaf versions;
- OP_CHECKMULTISIG and OP_SUCCESSx in the ECC leaf version;
- the initial stack size limit of 1000 elements in both leaf versions.
"""
from feature_p2mr import (
    ACTIVATION_HEIGHT,
    Case,
    ERR_CHECKMULTISIG,
    NONSTD_OP_SUCCESS,
    NONSTD_PUBKEY,
    P2MRTest,
)
from test_framework.p2mr import (
    KEY_TYPE_SHRINCS,
    LEAF_VERSION_ECC,
    LEAF_VERSION_PQC,
    ShrincsKey,
    p2mr_construct,
    pqc_shrincs_pubkey,
    sign_pqc_shrincs,
)
from test_framework.script import (
    CScript,
    OP_0,
    OP_2DROP,
    OP_2DUP,
    OP_CHECKMULTISIG,
    OP_CHECKSIG,
    OP_CHECKSIGVERIFY,
    OP_DROP,
    OP_ELSE,
    OP_ENDIF,
    OP_IF,
    OP_TRUE,
    SIGHASH_ALL,
)
from test_framework.util import assert_equal
from test_framework.wallet import MiniWallet

ERR_WEIGHT = "Too much signature validation relative to witness weight"
ERR_MINIMALIF = "OP_IF/NOTIF argument must be minimal in tapscript"
ERR_STACK_SIZE = "Stack size limit exceeded"


def repeat_checks(n):
    """A script that checks the signature and public key on the stack n times."""
    return CScript([OP_2DUP, OP_CHECKSIGVERIFY] * (n - 1) + [OP_CHECKSIG])


class P2MRGapsTest(P2MRTest):
    def set_test_params(self):
        super().set_test_params()

    def make_keys(self):
        self.log.info("Generate a SHRINCS key")
        self.shrincs1 = ShrincsKey(b"one", depth=60)

    def make_tree(self):
        pqc, ecc = LEAF_VERSION_PQC, LEAF_VERSION_ECC
        if_script = CScript([OP_IF, OP_TRUE, OP_ELSE, OP_TRUE, OP_ENDIF])
        self.tree = p2mr_construct([
            ("pqc_repeat5", repeat_checks(5), pqc),
            ("pqc_repeat200", repeat_checks(200), pqc),
            ("pqc_if", if_script, pqc),
            ("ecc_if", if_script, ecc),
            ("ecc_checkmultisig", CScript([OP_0, OP_0, OP_0, OP_CHECKMULTISIG, OP_DROP, OP_TRUE]), ecc),
            ("ecc_op_success", CScript(b"\x50"), ecc),
            ("pqc_2drop500", CScript([OP_2DROP] * 500), pqc),
            ("pqc_2drop499", CScript([OP_2DROP] * 499), pqc),
            ("ecc_2drop500", CScript([OP_2DROP] * 500), ecc),
        ])

    def make_cases(self):
        k1 = pqc_shrincs_pubkey(self.shrincs1)
        unknown_key = b"\x02" + bytes(32)

        def shrincs_and_key(s):
            return [sign_pqc_shrincs(self.shrincs1, s.sighash(SIGHASH_ALL, KEY_TYPE_SHRINCS), SIGHASH_ALL), k1]

        return [
            # The validation weight budget: the witness size plus 50, less 50 per check with a non-empty signature.
            Case("5 checks of one SHRINCS signature", "pqc_repeat5", shrincs_and_key),
            Case("200 checks of one SHRINCS signature", "pqc_repeat200", shrincs_and_key, ERR_WEIGHT),
            Case("200 checks with an unknown key type", "pqc_repeat200", lambda s: [b"\x01", unknown_key], ERR_WEIGHT, nonstandard=NONSTD_PUBKEY),
            # Minimal OP_IF arguments.
            Case("OP_IF argument 1, PQC leaf version", "pqc_if", lambda s: [b"\x01"]),
            Case("OP_IF argument 2, PQC leaf version", "pqc_if", lambda s: [b"\x02"], ERR_MINIMALIF),
            Case("OP_IF argument 1, ECC leaf version", "ecc_if", lambda s: [b"\x01"], ecc=True),
            Case("OP_IF argument 2, ECC leaf version", "ecc_if", lambda s: [b"\x02"], ERR_MINIMALIF, ecc=True),
            # Opcodes in the ECC leaf version.
            Case("OP_CHECKMULTISIG, ECC leaf version", "ecc_checkmultisig", lambda s: [], ERR_CHECKMULTISIG, ecc=True),
            Case("OP_SUCCESS, ECC leaf version", "ecc_op_success", lambda s: [], nonstandard=NONSTD_OP_SUCCESS, ecc=True),
            # The initial stack size limit.
            Case("999 stack elements, PQC leaf version", "pqc_2drop499", lambda s: [b"\x01"] * 999),
            Case("1001 stack elements, PQC leaf version", "pqc_2drop500", lambda s: [b"\x01"] * 1001, ERR_STACK_SIZE),
            Case("1001 stack elements, ECC leaf version", "ecc_2drop500", lambda s: [b"\x01"] * 1001, ERR_STACK_SIZE, ecc=True),
        ]

    def run_test(self):
        node = self.nodes[0]
        self.wallet = MiniWallet(node)
        self.make_keys()
        self.make_tree()
        self.generate(self.wallet, 10, sync_fun=self.sync_blocks)
        self.generate(node, ACTIVATION_HEIGHT - node.getblockcount(), sync_fun=self.sync_blocks)
        assert_equal(node.getdeploymentinfo()["deployments"]["p2mr"]["active"], True)
        self.test_cases()


if __name__ == '__main__':
    P2MRGapsTest(__file__).main()
