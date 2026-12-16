#!/usr/bin/env python3
# Copyright (c) 2026 The Bitcoin Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or https://www.opensource.org/licenses/mit-license.php.
"""Live check: Tripwire eviction reruns on reconsiderblock, with no switch
to another branch and no new proof of work.

Scenario: trip the Tripwire; invalidate the tripping block (the chain moves
back one block, the tip is untripped); accept an ECC-leaf spend into the
mempool during that window; reconsider the same block. The chain returns to
the identical tip with the identical chainwork (no new PoW, no competing
branch). If the eviction in ConnectTip reruns on that reconnection, the
mempool spend is removed again.
"""

from test_framework.p2mr import (
    p2mr_tripwire_script,
    sign_ecc,
)
from test_framework.util import (
    assert_equal,
    assert_raises_rpc_error,
)
from test_framework.wallet import MiniWallet

from feature_p2mr import (
    ACTIVATION_HEIGHT,
    ERR_ECC_DISABLED,
    Case,
    P2MRTest,
)

TRIP_LOG_LINE = "The P2MR Tripwire is tripped by block"


class TripwireEvictionRerunTest(P2MRTest):
    def set_test_params(self):
        super().set_test_params()

    def count_trip_log_lines(self, node):
        with open(node.debug_log_path, encoding="utf8") as f:
            return sum(1 for line in f if TRIP_LOG_LINE in line)

    def run_test(self):
        node = self.nodes[0]
        # Reuse the setup of feature_p2mr.py: wallet, keys, tree, activation.
        self.wallet = MiniWallet(node)
        self.make_keys()
        self.make_tree()
        self.generate(self.wallet, 10, sync_fun=self.sync_blocks)
        self.generate(node, 100, sync_fun=self.sync_blocks)

        self.log.info("Activate P2MR")
        self.generate(node, ACTIVATION_HEIGHT - 1 - node.getblockcount(), sync_fun=self.sync_blocks)
        assert_equal(node.getdeploymentinfo()["deployments"]["p2mr"]["active"], True)
        self.generate(node, 1, sync_fun=self.sync_blocks)

        script, leaf = p2mr_tripwire_script(self.tripwire_pubkey)
        ecc_case = Case("P-521", "ecc_p521", lambda s: [sign_ecc(self.p521_seckey1, s.sighash(0))])
        tripwire_case = Case("Tripwire", None, lambda s: [sign_ecc(self.tripwire_seckey, s.sighash(0))])
        funded = self.fund([script, script] + [self.tree.scriptPubKey] * 4)
        self.confirm()
        tripwires, coins = funded[:2], funded[2:]
        ecc_leaf = self.tree.leaves["ecc_p521"]

        self.log.info("Trip the Tripwire")
        trip = self.spend(*tripwires[0], leaf, tripwire_case)
        self.mine([trip])
        trip_height = node.getblockcount()
        trip_hash = node.getbestblockhash()
        work_before = node.getblockheader(trip_hash)["chainwork"]
        assert_equal(node.getp2mrtripwireinfo()["tripped"], True)
        assert_equal(self.count_trip_log_lines(node), 1)

        self.log.info("Invalidate the tripping block: the tip is untripped")
        node.invalidateblock(trip_hash)
        assert_equal(node.getblockcount(), trip_height - 1)
        assert_equal(node.getp2mrtripwireinfo()["tripped"], False)

        self.log.info("An ECC-leaf spend is accepted into the mempool while untripped")
        ecc_spend = self.spend(*coins[0], ecc_leaf, ecc_case)
        node.sendrawtransaction(ecc_spend.serialize().hex())
        assert ecc_spend.txid_hex in node.getrawmempool()

        self.log.info("Reconsider the same block: same tip, same chainwork, no new PoW")
        node.reconsiderblock(trip_hash)
        self.sync_all()
        assert_equal(node.getbestblockhash(), trip_hash)
        assert_equal(node.getblockheader(trip_hash)["chainwork"], work_before)
        assert_equal(node.getp2mrtripwireinfo()["tripped"], True)
        assert_equal(node.getp2mrtripwireinfo()["height"], trip_height)

        self.log.info("The mempool spend from the window was evicted again")
        remaining = node.getrawmempool()
        self.log.info(f"Mempool after reconnection: {remaining}")
        assert ecc_spend.txid_hex not in remaining

        self.log.info("ConnectBlock ran again: a second trip line in the debug log")
        assert_equal(self.count_trip_log_lines(node), 2)

        self.log.info("Later ECC-leaf spends are rejected again (state re-armed)")
        later = self.spend(*coins[1], ecc_leaf, ecc_case)
        assert_raises_rpc_error(-26, ERR_ECC_DISABLED, node.sendrawtransaction, later.serialize().hex())

        self.log.info("All checks passed: eviction reran without a reorg or new chainwork")


if __name__ == "__main__":
    TripwireEvictionRerunTest(__file__).main()
