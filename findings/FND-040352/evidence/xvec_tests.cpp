// Evidence for FND-040352. The helpers above the xvec_run test are copied from src/test/hashcover_tests.cpp of
// shrincsnet/bitcoin-dev at commit 52785a92f5cbfa7af4be66354b151d7717b0b38f, licensed under the MIT License
// (first party, ADR 0023). xvec_run is new. Local use only: added to src/test/CMakeLists.txt and built with test_bitcoin.
// Copyright (c) 2026-present The Bitcoin Core developers
// Distributed under the MIT software license, see the accompanying
// file COPYING or http://www.opensource.org/licenses/mit-license.php.

#include <consensus/params.h>
#include <kernel/chainparams.h>
#include <primitives/transaction.h>
#include <script/interpreter.h>
#include <script/script.h>
#include <script/script_error.h>
#include <script/sigcache.h>
#include <streams.h>
#include <fstream>
#include <iostream>
#include <sstream>
#include <cstdlib>
#include <test/util/json.h>
#include <test/util/setup_common.h>
#include <util/strencodings.h>

#include <boost/test/unit_test.hpp>
#include <univalue.h>

#include <limits>
#include <string>
#include <vector>

script_verify_flags ParseScriptFlags(std::string strFlags);

namespace {

/** Flags whose presence changes these spends. The others are always as the entry lists them. */
constexpr script_verify_flags VARIED{SCRIPT_VERIFY_P2SH | SCRIPT_VERIFY_WITNESS | SCRIPT_VERIFY_TAPROOT |
                                     SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_CHECKSHRINCS | SCRIPT_VERIFY_P2MR_TAPSCRIPT};

/** The reference implementation's P2MR flag: here P2MR, and its leaves of version 0xc0 as tapscript. */
constexpr script_verify_flags REFERENCE_P2MR{SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_P2MR_TAPSCRIPT};

/** Parse flags of the reference implementation: its P2MR includes the leaves of version 0xc0. */
script_verify_flags ParseReferenceFlags(const std::string& names)
{
    script_verify_flags flags{ParseScriptFlags(names)};
    if (flags & SCRIPT_VERIFY_P2MR) flags |= SCRIPT_VERIFY_P2MR_TAPSCRIPT;
    return flags;
}

/** Every combination of the VARIED flags that a chain can have. */
std::vector<script_verify_flags> VariedCombinations()
{
    const script_verify_flags bits[]{SCRIPT_VERIFY_P2SH, SCRIPT_VERIFY_WITNESS, SCRIPT_VERIFY_TAPROOT,
                                     SCRIPT_VERIFY_P2MR, SCRIPT_VERIFY_CHECKSHRINCS, SCRIPT_VERIFY_P2MR_TAPSCRIPT};
    std::vector<script_verify_flags> ret;
    for (unsigned i = 0; i < (1u << std::size(bits)); ++i) {
        script_verify_flags f{SCRIPT_VERIFY_NONE};
        for (size_t b = 0; b < std::size(bits); ++b) {
            if (i & (1u << b)) f |= bits[b];
        }
        if ((f & SCRIPT_VERIFY_WITNESS) && !(f & SCRIPT_VERIFY_P2SH)) continue;
        if ((f & SCRIPT_VERIFY_TAPROOT) && !(f & SCRIPT_VERIFY_WITNESS)) continue;
        if ((f & SCRIPT_VERIFY_P2MR) && !(f & SCRIPT_VERIFY_WITNESS)) continue;
        if ((f & SCRIPT_VERIFY_P2MR_TAPSCRIPT) && !(f & SCRIPT_VERIFY_P2MR)) continue;
        ret.push_back(f);
    }
    return ret;
}

bool Verify(const UniValue& spend, CMutableTransaction mtx, const std::vector<CTxOut>& prevouts, size_t idx,
            script_verify_flags flags, SignatureCache& cache, ScriptError& err)
{
    const auto script_sig{ParseHex(spend["scriptSig"].get_str())};
    mtx.vin[idx].scriptSig = CScript(script_sig.begin(), script_sig.end());
    std::vector<std::vector<unsigned char>> stack;
    for (const UniValue& item : spend["witness"].getValues()) stack.push_back(ParseHex(item.get_str()));
    mtx.vin[idx].scriptWitness.stack = stack;
    const CTransaction tx{mtx};
    PrecomputedTransactionData txdata;
    txdata.Init(tx, std::vector<CTxOut>(prevouts));
    CachingTransactionSignatureChecker checker{&tx, static_cast<unsigned>(idx), prevouts[idx].nValue, /*storeIn=*/false, cache, txdata};
    return VerifyScript(tx.vin[idx].scriptSig, prevouts[idx].scriptPubKey, &tx.vin[idx].scriptWitness, flags, checker, &err);
}

} // namespace

BOOST_FIXTURE_TEST_SUITE(xvec_tests, BasicTestingSetup)

// Local, not for commit: run a vector file (path in XVEC_FILE) of the HashCover vector format
// through this node and print the entries whose result differs from the expected one.
BOOST_AUTO_TEST_CASE(xvec_run)
{
    const char* path{std::getenv("XVEC_FILE")};
    if (!path) return;
    std::ifstream f{path};
    std::stringstream ss; ss << f.rdbuf();
    const UniValue tests{read_json(ss.str())};
    SignatureCache cache{DEFAULT_SIGNATURE_CACHE_BYTES};
    unsigned n{0}, differ{0};
    for (const UniValue& test : tests.getValues()) {
        ++n;
        const std::string comment{test["comment"].get_str()};
        CMutableTransaction mtx;
        SpanReader{ParseHex(test["tx"].get_str())} >> TX_NO_WITNESS(mtx);
        std::vector<CTxOut> prevouts;
        for (const UniValue& p : test["prevouts"].getValues()) { CTxOut o; SpanReader{ParseHex(p.get_str())} >> o; prevouts.push_back(o); }
        const size_t idx{static_cast<size_t>(test["index"].getInt<int64_t>())};
        const script_verify_flags flags{ParseReferenceFlags(test["flags"].get_str())};
        const bool success{test.exists("success")};
        ScriptError err;
        const bool own{Verify(success ? test["success"] : test["failure"], mtx, prevouts, idx, flags, cache, err)};
        const std::string expect_err{success ? "" : test["error"].get_str()};
        const bool same{own == success};
        if (!same) ++differ;
        std::cout << (same ? "SAME " : "DIFF ") << "expected=" << (success ? "valid" : "invalid(" + expect_err + ")")
                  << " node=" << (own ? "valid" : "invalid(" + ScriptErrorString(err) + ")") << " | " << comment << "\n";
    }
    std::cout << "TOTAL " << n << " DIFFER " << differ << "\n";
}

BOOST_AUTO_TEST_SUITE_END()
