#!/usr/bin/env python3
# Written for this finding (MIT licence). Runs the cases of feature_p2mr_gaps.py, but submits
# each one only in a block (generateblock), and records per case whether the block was accepted.
from feature_p2mr import ANYONE
from feature_p2mr_gaps import P2MRGapsTest
from test_framework.authproxy import JSONRPCException


class BlockOnly(P2MRGapsTest):
    def set_test_params(self):
        super().set_test_params()

    def run_test(self):
        super().run_test()

    def test_cases(self):
        node = self.nodes[0]
        cases = self.make_cases()
        funded = self.fund([self.tree.scriptPubKey] * len(cases))
        self.confirm()
        for case, (outpoint, spent) in zip(cases, funded):
            tx = self.spend(outpoint, spent, self.tree.leaves[case.leaf], case)
            try:
                self.generateblock(node, ANYONE, [tx.serialize().hex()], sync_fun=self.no_op)
                got = None
            except JSONRPCException as e:
                got = e.error["message"]
            ok = (got is None) if case.error is None else (got is not None and case.error in got)
            self.log.info(f"RESULT {'as-expected' if ok else 'DIFFERS'} | {case.name} | expected {case.error} | block: {got or 'accepted'}")


if __name__ == '__main__':
    BlockOnly(__file__).main()
